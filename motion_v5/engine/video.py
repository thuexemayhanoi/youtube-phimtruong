"""Neural video on a CPU: FastWan2.2-TI2V-5B (Apache-2.0), three steps a shot.

The weights (10 GB) and the text encoder (11 GB) are larger than the memory of
a small machine, so both are mapped from disk and paged in block by block. All
heavy maths runs in bfloat16, which recent Xeons execute in a matrix unit.

Three ways in, same network:
  text   -> clip
  text + first frame -> clip
  text + guide clip  -> clip   the guide (for example a drawing of a V4 motion
                               capture) is noised part-way and painted again,
                               so timing and stance come from the recording.
"""

import json
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

STEPS = (1000, 757, 522)  # the schedule this distilled model was trained on


def _mapped(folder):
    """Every tensor of a folder of safetensors as a read-only, shared view of the
    file. The usual loader asks for a private map, which Linux refuses when the
    file is bigger than memory; pages of a shared map can simply be dropped."""
    import struct
    import warnings

    kinds = {"BF16": torch.bfloat16, "F16": torch.float16, "F32": torch.float32}
    out = {}
    for f in sorted(Path(folder).glob("*.safetensors")):
        with open(f, "rb") as h:
            n = struct.unpack("<Q", h.read(8))[0]
            head = json.loads(h.read(n))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            raw = torch.from_numpy(np.memmap(f, np.uint8, "r", 8 + n))
        for k, v in head.items():
            if k != "__metadata__":
                a, b = v["data_offsets"]
                out[k] = raw[a:b].view(kinds[v["dtype"]]).view(v["shape"])
    return out


def encode_text(models, prompts):
    """Prompt -> embedding. Slow part is reading 11 GB, so ask for all shots at once."""
    from transformers import AutoTokenizer, UMT5Config, UMT5EncoderModel

    root = Path(models) / "fw"
    cfg = UMT5Config.from_pretrained(root / "text_encoder")
    with torch.device("meta"):
        net = UMT5EncoderModel(cfg)
    sd = _mapped(root / "text_encoder")
    if "shared.weight" not in sd:
        sd["shared.weight"] = sd["encoder.embed_tokens.weight"]
    sd["encoder.embed_tokens.weight"] = sd["shared.weight"]
    net.load_state_dict(sd, strict=False, assign=True)
    left = [n for n, p in net.named_parameters() if p.is_meta]
    assert not left, left[:3]
    net.eval()
    tok = AutoTokenizer.from_pretrained(root / "tokenizer")
    out = []
    with torch.inference_mode():
        for p in prompts:
            b = tok(p, max_length=512, truncation=True, return_tensors="pt")
            e = net(b.input_ids, attention_mask=b.attention_mask).last_hidden_state[0].float()
            full = torch.zeros(512, e.shape[1])
            full[: len(e)] = e
            out.append(full.half().numpy())
    return out


class Painter:
    def __init__(self, models):
        from diffusers import WanTransformer3DModel

        root = Path(models) / "fw" / "transformer"
        cfg = json.loads((root / "config.json").read_text())
        with torch.device("meta"):
            net = WanTransformer3DModel.from_config(cfg)
        net.load_state_dict(_mapped(root), strict=False, assign=True)
        from diffusers.models.transformers.transformer_wan import WanRotaryPosEmbed

        net.rope = WanRotaryPosEmbed(cfg["attention_head_dim"], tuple(cfg["patch_size"]), cfg["rope_max_seq_len"])
        for name, p in list(net.named_parameters()):  # small, precision-critical parts
            if any(k in name for k in ("time_embedder", "scale_shift_table", "norm")):
                owner = net.get_submodule(name.rpartition(".")[0]) if "." in name else net
                setattr(owner, name.rpartition(".")[2], nn.Parameter(p.float(), requires_grad=False))
        assert not [n for n, p in net.named_parameters() if p.is_meta]
        self.net = net.eval()

    @torch.inference_mode()
    def sample(self, text, shape, seed=0, first=None, guide=None, strength=1.0, steps=STEPS, cap=None, log=print):
        """shape = latent (frames, h, w). `first`: latent of frame one, kept as is.
        `guide`: latent clip; strength 1 ignores it, 0.5 keeps most of it.
        `cap` (frames, h/2, w/2), 0..1: a lower strength for some places. There
        the network starts from the guide each time and may only touch it up."""
        f, h, w = shape
        g = torch.Generator().manual_seed(seed)
        noise = lambda: torch.randn(1, 48, f, h, w, generator=g)
        text = torch.as_tensor(np.asarray(text), dtype=torch.bfloat16)[None]
        ts = [s for s in steps if s <= strength * 1000 + 1]
        if guide is not None and strength < 1 and (not ts or ts[0] < strength * 1000 - 1):
            ts = [int(strength * 1000)] + ts
        s0 = ts[0] / 1000
        x = noise() if guide is None else (1 - s0) * guide + s0 * noise()
        fh, fw = h // 2, w // 2
        for i, t in enumerate(ts):
            tic = time.time()
            s = t / 1000
            token_t = torch.full((1, f * fh * fw), float(t))
            if cap is not None:
                c = torch.as_tensor(np.asarray(cap), dtype=torch.float32)
                token_t = torch.minimum(token_t, c.reshape(1, -1) * 1000)
                c = c[None, None].repeat_interleave(2, 3).repeat_interleave(2, 4)
                s = torch.minimum(torch.tensor(s), c)
                x = torch.where(c < t / 1000 + 1e-6, (1 - s) * guide + s * noise(), x)
            if first is not None:
                x[:, :, :1] = first
                token_t[:, : fh * fw] = 0
            v = self.net(x.to(torch.bfloat16), token_t, text, return_dict=False)[0].float()
            x0 = x - s * v
            if first is not None:
                x0[:, :, :1] = first
            x = x0 if i + 1 == len(ts) else (1 - ts[i + 1] / 1000) * x0 + ts[i + 1] / 1000 * noise()
            log(f"  step {t}: {time.time() - tic:.0f} s, {f * fh * fw} tokens")
        return x


# Light decoder (LightTAE for Wan2.2, Apache-2.0, on the TAEHV layout, MIT).
def _c(a, b, **k):
    return nn.Conv2d(a, b, 3, padding=1, **k)


class _Clamp(nn.Module):
    def forward(self, x):
        return torch.tanh(x / 3) * 3


class _Mem(nn.Module):
    def __init__(self, a, b):
        super().__init__()
        self.conv = nn.Sequential(_c(a * 2, b), nn.ReLU(True), _c(b, b), nn.ReLU(True), _c(b, b))

    def forward(self, x, past):
        return F.relu(self.conv(torch.cat([x, past], 1)) + x)


class _Grow(nn.Module):
    def __init__(self, n, k):
        super().__init__()
        self.conv = nn.Conv2d(n, n * k, 1, bias=False)

    def forward(self, x):
        n, c, h, w = x.shape
        return self.conv(x).reshape(-1, c, h, w)


class _Pool(nn.Module):
    def __init__(self, n, k):
        super().__init__()
        self.k, self.conv = k, nn.Conv2d(n * k, n, 1, bias=False)

    def forward(self, x):
        n, c, h, w = x.shape
        return self.conv(x.reshape(n // self.k, c * self.k, h, w))


def tokens(mask, over=0.06):
    """(frames 4k+1, H, W) uint8 -> which tokens of the network see any of it."""
    import cv2

    n, h, w = mask.shape
    m = np.stack([cv2.resize(q, (w // 32, h // 32), interpolation=cv2.INTER_AREA) for q in mask])
    return np.stack([m[0]] + [m[j - 3:j + 1].max(0) for j in range(4, n, 4)]) > over * 255


class Light:
    """Small encoder and decoder. Walks the clip piece by piece in little memory.
    These weights speak the raw latent scale, the painter the normalised one."""

    def __init__(self, models, name="lighttaew2_2_v2"):
        from safetensors.torch import load_file

        up = lambda: nn.Upsample(scale_factor=2)
        m = lambda n: [_Mem(n, n) for _ in range(3)]
        half = lambda: _c(64, 64, stride=2, bias=False)
        self.dec = nn.Sequential(_Clamp(), _c(48, 256), nn.ReLU(True), *m(256), up(), _Grow(256, 1), _c(256, 128, bias=False),
                                 *m(128), up(), _Grow(128, 2), _c(128, 64, bias=False), *m(64), up(), _Grow(64, 2),
                                 _c(64, 64, bias=False), nn.ReLU(True), _c(64, 12))
        self.enc = nn.Sequential(_c(12, 64), nn.ReLU(True), _Pool(64, 2), half(), *m(64), _Pool(64, 2), half(), *m(64),
                                 _Pool(64, 1), half(), *m(64), _c(64, 48))
        sd = load_file(str(Path(models) / "tae" / f"{name}.safetensors"))
        for net, key in ((self.dec, "decoder."), (self.enc, "encoder.")):
            net.load_state_dict({k[8:]: v.float() for k, v in sd.items() if k.startswith(key)})
            net.eval()
        cfg = json.loads((Path(models) / "fw" / "vae" / "config.json").read_text())
        self.mean = torch.tensor(cfg["latents_mean"]).view(1, -1, 1, 1, 1)
        self.std = torch.tensor(cfg["latents_std"]).view(1, -1, 1, 1, 1)

    @staticmethod
    def _walk(net, pieces):
        mem = {}  # each memory block remembers the last thing it saw
        for x in pieces:
            with torch.autocast("cpu", torch.bfloat16):
                for j, m in enumerate(net):
                    if isinstance(m, _Mem):
                        past = mem.get(j)
                        past = torch.zeros_like(x[:1]) if past is None else past
                        mem[j] = x[-1:].clone()
                        x = m(x, torch.cat([past, x[:-1]]))
                    else:
                        x = m(x)
            yield x.float()

    @torch.inference_mode()
    def decode(self, z):
        """(1,48,f,h,w) -> uint8 frames (4f-3, 16h, 16w, 3)."""
        out = [(F.pixel_shuffle(y.clamp(0, 1), 2).permute(0, 2, 3, 1) * 255).round().byte().numpy()
               for y in self._walk(self.dec, (z * self.std + self.mean)[0].transpose(0, 1).float().split(1))]
        return np.concatenate(out)[3:]

    @torch.inference_mode()
    def encode(self, frames):
        # Padded at the end: this encoder looks three frames ahead. Padding the
        # start instead made every painted step land three frames late.
        x = torch.from_numpy(np.concatenate([frames] + [frames[-1:]] * 3).astype(np.float32) / 255).permute(0, 3, 1, 2)
        assert len(x) % 4 == 0, "clip length must be 4k+1"
        out = [y for y in self._walk(self.enc, (F.pixel_unshuffle(p, 2) for p in x.split(4)))]
        return (torch.cat(out).transpose(0, 1)[None] - self.mean) / self.std


class Codec:
    """The full Wan2.2 autoencoder, one half of it at a time, in overlapping tiles."""

    def __init__(self, models, part):
        from diffusers import AutoencoderKLWan

        root = Path(models) / "fw" / "vae"
        cfg = json.loads((root / "config.json").read_text())
        with torch.device("meta"):
            net = AutoencoderKLWan.from_config(cfg)
        other = {"encoder": "decoder", "decoder": "encoder"}[part]
        setattr(net, other, nn.Identity())
        setattr(net, "post_quant_conv" if part == "encoder" else "quant_conv", nn.Identity())
        sd = {k: v.to(torch.bfloat16) for k, v in _mapped(root).items() if k.startswith((part, "quant" if part == "encoder" else "post_quant"))}
        net.load_state_dict(sd, strict=False, assign=True)
        assert not [n for n, p in net.named_parameters() if p.is_meta]
        net.enable_tiling(tile_sample_min_height=384, tile_sample_min_width=448, tile_sample_stride_height=320, tile_sample_stride_width=416)
        self.net = net.eval()
        self.mean = torch.tensor(cfg["latents_mean"]).view(1, -1, 1, 1, 1)
        self.std = torch.tensor(cfg["latents_std"]).view(1, -1, 1, 1, 1)

    @torch.inference_mode()
    def encode(self, frames):
        x = torch.from_numpy(np.asarray(frames, np.float32) / 127.5 - 1).permute(3, 0, 1, 2)[None]
        z = self.net.encode(x.to(torch.bfloat16)).latent_dist.mode().float()
        return (z - self.mean) / self.std

    @torch.inference_mode()
    def decode(self, z):
        y = self.net.decode((z * self.std + self.mean).to(torch.bfloat16), return_dict=False)[0].float()
        return ((y[0].clamp(-1, 1) + 1) * 127.5).round().byte().permute(1, 2, 3, 0).numpy()
