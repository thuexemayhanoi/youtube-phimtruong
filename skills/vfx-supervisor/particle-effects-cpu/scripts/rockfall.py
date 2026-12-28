"""Đá lăn, bụi và rung máy theo vật lý, phủ lên plate. Dùng: rockfall.py plate.jpg --slope 0.05,0.35,0.6,0.92 --out r.mp4 [--rocks 14]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_shared"))
from studio import *
import cv2, numpy as np, time
def rock(px, seed, frames, light, tex):
    """Đa diện lồi 70 mặt cắt, dò tia trực giao; vân đá lấy từ chính plate (chiếu ba mặt) nên khớp chất liệu cảnh."""
    r = np.random.default_rng(seed); n = r.normal(size=(70, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; st = np.array([1, r.uniform(.5, .85), r.uniform(.55, .9)]); d = r.choice([r.uniform(.44, .58), .68, .72, .76], 70, p=[.12, .3, .3, .28]) * r.uniform(.94, 1.04, 70) * np.linalg.norm(n * st, axis=1); y, x = np.mgrid[-1:1:px * 1j, -1:1:px * 1j]; O = np.stack([x, y, np.full_like(x, -3)], -1).reshape(-1, 3)
    ax = r.normal(size=3); ax[2] = 3; ax /= np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); out = []; L = np.array(light, float); L /= np.linalg.norm(L); th, tw = tex.shape[:2]; o3 = r.uniform(0, 1, (3, 2)); lum = tex.mean(2)
    for i in range(frames):
        t = 2 * np.pi * i / frames; M = np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K; N = n @ M.T; dn = N[:, 2]; num = d - O @ N.T; T = num / np.where(abs(dn) < 1e-6, 1e-6, dn); en = np.where(dn < 0, T, -1e9); ex = np.where(dn > 0, T, 1e9); te, tx = en.max(1), ex.min(1); hit = te < tx; k = en.argmax(1); P = (O + np.c_[np.zeros((len(O), 2)), te]) @ M; P = np.where(hit[:, None], P, 0)
        w3 = abs(n[k]) ** 4; w3 /= w3.sum(1)[:, None]; col = 0; hgt = 0
        for q, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))): X = ((P[:, u] * .45 + .5 + o3[q, 0]) % 1 * (tw - 1)).astype(int); Y = ((P[:, v] * .45 + .5 + o3[q, 1]) % 1 * (th - 1)).astype(int); col = col + tex[Y, X] * w3[:, q, None]; hgt = hgt + lum[Y, X] * w3[:, q]
        hg = cv2.GaussianBlur(hgt.reshape(px, px).astype(np.float32), (0, 0), .8); gx, gy = np.gradient(hg)[1].ravel(), np.gradient(hg)[0].ravel(); nn = N[k] - np.c_[gx, gy, np.zeros(len(gx))] * .005; nn /= np.linalg.norm(nn, axis=1)[:, None]; sh = .34 + .95 * np.clip(nn @ L, 0, 1) + .10 * np.clip(-nn[:, 1], 0, 1); rim = np.clip(-nn[:, 2], 0, 1) ** .35
        out.append(np.dstack([(col * (sh * (.55 + .45 * rim))[:, None]).reshape(px, px, 3), hit.reshape(px, px)]).astype(np.float32))
    return out
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("plate"); a.add_argument("--out", required=True); a.add_argument("--slope", default="0.05,0.35,0.6,0.92", help="x0,y0,x1,y1 của sườn dốc"); a.add_argument("--rocks", type=int, default=14); a.add_argument("--size", type=float, default=.05, help="đường kính đá lớn / chiều cao khung"); a.add_argument("--height-m", type=float, default=30, help="chiều cao khung tính bằng mét"); a.add_argument("--tex", help="x,y,w,h vùng đá trong plate để lấy vân, 0..1; mặc định dưới sườn dốc"); a.add_argument("--light", default="-0.5,-0.7,-0.5"); a.add_argument("--gain", type=float, default=1.15, help="độ sáng đá so với nền đất ngay dưới"); a.add_argument("--haze", type=float, default=.12, help="sương phủ lên đá theo chiều sâu, 0..0.6"); a.add_argument("--dust", type=float, default=1); a.add_argument("--shake", type=float, default=1); a.add_argument("--dur", type=float, default=4); a.add_argument("--seed", type=int, default=5); a.add_argument("--profile", default="LOW", choices=PROFILES); a = a.parse_args(); R = Report("rockfall"); w, h = PROFILES[a.profile]
    im = cover(imread(a.plate)[..., :3], round(w * 1.03), round(h * 1.03)); H, W0 = im.shape[:2]; x0, y0, x1, y1 = [float(v) for v in a.slope.split(",")]
    if not y1 > y0: R.err("sườn dốc phải đi xuống"); R.done()
    A = np.array([x0 * W0, y0 * H]); B = np.array([x1 * W0, y1 * H]); tg = (B - A) / np.linalg.norm(B - A); nm = np.array([tg[1], -tg[0]]); nm = -nm if nm[1] > 0 else nm; g = np.array([0, 9.81 * H / a.height_m]); r = np.random.default_rng(a.seed); tb = [float(v) for v in a.tex.split(",")] if a.tex else [max(0, x0), min(.8, (y0 + y1) / 2), .22, .18]; tx = im[int(tb[1] * H):int((tb[1] + tb[3]) * H), int(tb[0] * W0):int((tb[0] + tb[2]) * W0)].astype(np.float32)
    if min(tx.shape[:2]) < 24: R.err("vùng --tex quá nhỏ"); R.done()
    l_ = tx.mean(2); md = float(np.median(l_)); sai = float(((l_ > md * 2.2) | (l_ < md * .25)).mean()); sai > .12 and R.warn(f"vùng --tex lẫn {sai:.0%} trời hoặc bóng đen, chọn vùng toàn đá"); tx = tx * (np.clip(l_, md * .5, md * 1.55) / np.maximum(l_, 1))[..., None]
    tx = tx * (118 / max(40, tx.mean())) ** .6; tx = np.clip(tx, 0, 255); C = tx.reshape(-1, 3).mean(0); L = [float(v) for v in a.light.split(",")]
    px = int(np.clip(a.size * H * 1.6, 64, 200)); sp = [rock(px, a.seed + k, 48, L, tx) for k in range(8)]; sp = [[f * np.float32([1, 1, 1, 1]) for f in S] for S in sp]; mS = np.mean([S[0][..., :3][S[0][..., 3] > .5].mean() for S in sp]); far = cv2.GaussianBlur(im, (0, 0), H * .03).astype(np.float32); lm = cv2.GaussianBlur(im.astype(np.float32).mean(2), (0, 0), H * .025); Q = []
    for k in range(a.rocks): q = r.random(); Q.append(dict(t0=r.uniform(0, a.dur * .55), s=a.size * H * (.25 + .75 * q ** 2.2), p=A + tg * r.uniform(-.05, .12) * W0 + nm * r.uniform(2, H * .05), v=tg * r.uniform(.5, 2.5) * H / a.height_m, a=r.uniform(0, 6), k=k % 8, off=r.uniform(0, H * .05)))
    for k in range(a.rocks * 4): q = Q[k % a.rocks]; Q.append(dict(t0=q['t0'] + r.uniform(-.1, .5), s=max(2.2, a.size * H * r.uniform(.05, .18)), p=A + tg * r.uniform(-.06, .16) * W0 + nm * r.uniform(1, H * .06), v=tg * r.uniform(.5, 4) * H / a.height_m + nm * r.uniform(0, 3) * H / a.height_m, a=r.uniform(0, 6), k=int(r.integers(8)), off=r.uniform(0, H * .06), vun=1))
    puff = np.clip(1 - np.hypot(*np.mgrid[-1:1:96j, -1:1:96j]), 0, 1) ** 1.3; puff = [(puff * (.35 + .9 * noise(96, 96, 32, a.seed + 50 + j))).astype(np.float32) for j in range(4)]; puff0 = np.clip(1 - np.hypot(*np.mgrid[-1:1:64j, -1:1:64j]), 0, 1).astype(np.float32) ** 1.2; D = []; N = round(a.dur * FPS); W = Writer(a.out, w, h); t0 = time.time(); sub = 4; dt = 1 / FPS / sub; hits = 0; pen = 0; shake = 0; amb = im[int(y0 * H):int(min(1, y1) * H)].reshape(-1, 3).mean(0)
    def blit(o, x, y, s, al, col):
        s = max(3, int(s)); X, Y = int(x - s / 2), int(y - s / 2); a0, b0, a1, b1 = max(X, 0), max(Y, 0), min(X + s, W0), min(Y + s, H)
        if a1 <= a0 or b1 <= b0: return
        rs = lambda z: cv2.resize(z.astype(np.float32), (s, s), interpolation=cv2.INTER_AREA if s < z.shape[0] else cv2.INTER_LINEAR)[b0 - Y:b1 - Y, a0 - X:a1 - X]
        c = rs(col) if isinstance(col, np.ndarray) and col.ndim == 3 else col; o[b0:b1, a0:a1] += (c - o[b0:b1, a0:a1]) * rs(al)[..., None]
    for i in range(N):
        t = i / FPS; o = im.astype(np.float32); tr = []
        for q in Q:
            if t < q["t0"]: continue
            tr.append((q, []))
            for _ in range(sub):
                q["v"] = q["v"] + g * dt; q["p"] = q["p"] + q["v"] * dt; hgt = np.dot(q["p"] - A, nm) + q["off"] - q["s"] * .42
                if hgt < 0:
                    vn, vt = np.dot(q["v"], nm), np.dot(q["v"], tg); q["p"] = q["p"] - nm * hgt; pen = max(pen, abs(np.dot(q["p"] - A, nm) + q["off"] - q["s"] * .42)); e = r.uniform(.25, .5)
                    if -vn > .05 * H and not q.get('vun'):
                        hits += 1; m = q["s"] / (a.size * H); shake = max(shake, m ** 2 * min(1, -vn / (.5 * H)))
                        for _ in range(int(1 + 4 * m)): D.append([*(q["p"] - nm * q["s"] * .4), *(tg * vt * r.uniform(.05, .3) + nm * r.uniform(.01, .05) * H), t, q["s"] * r.uniform(.8, 1.6), r.integers(4)])
                    q["v"] = tg * vt * .93 - nm * vn * e; q["w"] = vt * .93 / (q["s"] * .42)
                q["a"] += q.get("w", 3) * dt; tr[-1][1].append((q["p"].copy(), q["a"]))
        D = [d for d in D if t - d[4] < 2.6]
        for x, y, vx, vy, b, s, j in D: u = t - b; k = (1 - np.exp(-2.2 * u)) / 2.2; blit(o, x + vx * k, y + vy * k - 3 * u * H / 480, s * (1 + 3.2 * (1 - np.exp(-1.6 * u))), puff[j] * float(.34 * a.dust * min(1, u * 8) * np.exp(-1.3 * u)), np.clip(far[int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W0 - 1))] * .55 + C * .45 + 18, 0, 235).astype(np.float32))
        for q, P in tr:
            pt, an = P[-1]; hgt = max(0, float(np.dot(pt - A, nm) + q["off"] - q["s"] * .42)); g0 = pt - nm * (hgt + q["s"] * .40)
            if hgt < q["s"] * 2 and not q.get("vun"): blit(o, *g0, q["s"] * 1.5, puff0 * float(.4 * (1 - hgt / (q["s"] * 2))), 8.)
            X, Y = int(np.clip(pt[0], 0, W0 - 1)), int(np.clip(pt[1], 0, H - 1)); gain = float(np.clip(lm[int(np.clip(g0[1], 0, H - 1)), int(np.clip(g0[0], 0, W0 - 1))] / mS * a.gain, .3, 1.35)); hz = float(a.haze * (1.3 if q.get("vun") else 1))
            S = sp[q["k"]][int(an / (2 * np.pi) * 48) % 48]; col = S[..., :3] * gain; tr_ = 1.75 * lm[Y, X] + 22; lu = col.mean(2, keepdims=True); col = col * (tr_ * np.tanh(lu / tr_) / np.maximum(lu, 1)) * (1 - hz) + far[Y, X] * hz;   # nén vùng sáng để đá không cháy trắng
            d = P[-1][0] - P[0][0]; d = d * sub / max(1, sub - 1) * .5; L_ = float(np.hypot(*d)); al = cv2.GaussianBlur(S[..., 3], (0, 0), .7)
            if L_ > 1.5: # nhoè theo hướng bay, màn trập 180 độ
                m = max(3, int(L_ * al.shape[0] / q["s"])); m = min(m, al.shape[0]); c_ = m / 2; K = np.zeros((m, m), np.float32); u = d / L_ * (c_ - .5); cv2.line(K, (int(round(c_ - u[0])), int(round(c_ - u[1]))), (int(round(c_ + u[0])), int(round(c_ + u[1]))), 1., 1); K /= K.sum(); pad = m; ap = cv2.copyMakeBorder(al, pad, pad, pad, pad, cv2.BORDER_CONSTANT); cp = cv2.copyMakeBorder(col * al[..., None], pad, pad, pad, pad, cv2.BORDER_CONSTANT); ab = cv2.filter2D(ap, -1, K); cb = cv2.filter2D(cp, -1, K); col = cb / np.maximum(ab, 1e-3)[..., None]; al = ab; blit(o, *pt, q["s"] * al.shape[0] / S.shape[0], al, col)
            else: blit(o, *pt, q["s"], al, col)
        shake *= .82; dx, dy = [shake * a.shake * H * .008 * np.sin(t * z + c) for z, c in ((71, 0), (83, 1))]; mx, my = (W0 - w) / 2, (H - h) / 2; W.write(cv2.warpAffine(np.clip(o, 0, 255).astype(np.uint8), np.float32([[1, 0, -mx + dx], [0, 1, -my + dy]]), (w, h), borderMode=cv2.BORDER_REPLICATE))
    W.close(); R.need(hits > a.rocks * .5, "đá gần như không chạm đất"); R.need(pen < 2, f"đá lún {pen:.1f}px"); R.data = {"frames": N, "s_per_frame": round((time.time() - t0) / N, 3), "impacts": hits, "max_penetration_px": round(float(pen), 2)}; R.done()
