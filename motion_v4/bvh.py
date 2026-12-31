"""BVH reader and forward kinematics. Y up, +Z forward, anatomical left is +X."""

from dataclasses import dataclass, field

import numpy as np
from scipy.spatial.transform import Rotation as Rot


@dataclass
class Take:
    names: list
    parents: np.ndarray
    offsets: np.ndarray  # metres
    fps: float
    root: np.ndarray  # (frames, 3) metres
    local: np.ndarray  # (frames, joints, 3, 3)
    pos: np.ndarray = field(default=None)
    rot: np.ndarray = field(default=None)

    def __len__(self):
        return len(self.root)

    def index(self, name):
        return self.names.index(name)

    def solve(self):
        """Global joint positions and rotations for every frame."""
        n, k = self.local.shape[:2]
        self.pos = np.empty((n, k, 3))
        self.rot = np.empty((n, k, 3, 3))
        for j in range(k):
            p = self.parents[j]
            if p < 0:
                self.rot[:, j] = self.local[:, j]
                self.pos[:, j] = self.root
            else:
                self.rot[:, j] = self.rot[:, p] @ self.local[:, j]
                self.pos[:, j] = self.pos[:, p] + self.rot[:, p] @ self.offsets[j]
        return self

    def rest(self):
        """Joint positions with every rotation at zero."""
        out = np.zeros((len(self.names), 3))
        for j, p in enumerate(self.parents):
            if p >= 0:
                out[j] = out[p] + self.offsets[j]
        return out

    def cut(self, a, b):
        i, j = round(a * self.fps), round(b * self.fps) + 1
        return Take(
            self.names, self.parents, self.offsets, self.fps,
            self.root[i:j].copy(), self.local[i:j].copy(),
        ).solve()


def read(path, unit):
    names, parents, offsets, channels = [], [], [], []
    stack, ends = [], False
    lines = iter(open(path))
    for line in lines:
        w = line.split()
        if not w:
            continue
        if w[0] in ("ROOT", "JOINT"):
            parents.append(stack[-1] if stack else -1)
            names.append(w[1])
            offsets.append([0, 0, 0])
            channels.append([])
            current = len(names) - 1
        elif w[0] == "End":
            # Keep the tip of each chain: toes, fingers and crown give direction.
            parents.append(stack[-1])
            names.append(names[stack[-1]] + "End")
            offsets.append([0, 0, 0])
            channels.append([])
            current = len(names) - 1
        elif w[0] == "{":
            stack.append(current)
        elif w[0] == "}":
            stack.pop()
        elif w[0] == "OFFSET":
            offsets[stack[-1]] = [float(x) for x in w[1:4]]
        elif w[0] == "CHANNELS":
            channels[stack[-1]] = w[2:]
        elif w[0] == "Frames:":
            count = int(w[1])
        elif w[0] == "Frame":
            step = float(w[2])
            break
    data = np.array([line.split() for line in lines if line.strip()], float)[:count]
    k = len(names)
    local = np.tile(np.eye(3), (len(data), k, 1, 1))
    root = np.zeros((len(data), 3))
    c = 0
    for j, ch in enumerate(channels):
        order, cols = "", []
        for name in ch:
            if name.endswith("position"):
                root[:, "XYZ".index(name[0])] = data[:, c] * unit
            else:
                order += name[0]
                cols.append(c)
            c += 1
        if order:
            local[:, j] = Rot.from_euler(order, data[:, cols], degrees=True).as_matrix()
    if c != data.shape[1]:
        raise ValueError(f"{path}: {c} channels, {data.shape[1]} columns")
    return Take(
        names, np.array(parents), np.array(offsets, float) * unit, round(1 / step), root, local
    ).solve()
