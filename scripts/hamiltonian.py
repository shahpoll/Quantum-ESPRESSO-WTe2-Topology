"""Reconstruct the archived 2D Wannier90 Hamiltonian in fractional coordinates."""
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
N = 44


def read_blocks():
    """Unweighted matrices and the Wigner–Seitz multiplicity of each R."""
    with (DATA / "wte2_hr.dat").open() as stream:
        next(stream)
        n, nr = int(next(stream)), int(next(stream))
        weights = []
        while len(weights) < nr:
            weights.extend(map(int, next(stream).split()))
        rows = np.loadtxt(stream).reshape(nr, n*n, 7)
    if n != N or nr != 91 or len(weights) != nr or min(weights) < 1:
        raise ValueError("Unexpected archive dimensions or multiplicities")
    if not np.isfinite(rows).all() or np.any(rows[:, :, :5] % 1):
        raise ValueError("Invalid hopping records")
    blocks = {}
    for block, weight in zip(rows, weights):
        vector = tuple(block[0, :3].astype(int))
        i, j = block[:, 3:5].astype(int).T - 1
        if vector in blocks or vector[2] != 0 or not np.all(block[:, :3] == vector):
            raise ValueError("Invalid translation block")
        if min(i.min(), j.min()) < 0 or max(i.max(), j.max()) >= n or np.unique(i*n + j).size != n*n:
            raise ValueError("Invalid orbital pair indices")
        matrix = np.empty((n, n), complex)
        matrix[i, j] = block[:, 5] + 1j * block[:, 6]
        blocks[vector] = (matrix, weight)
    return blocks


def apply_images(blocks):
    """Divide H_ij(R) by d_R and share it among the m_ij(R) shortest images."""
    result = defaultdict(lambda: np.zeros((N, N), complex))
    seen = set()
    with (DATA / "wte2_wsvec.dat").open() as stream:
        if "use_ws_distance=.true." not in next(stream).lower().replace(" ", ""):
            raise ValueError("Missing Wannier90 pair-specific image convention")
        for line in stream:
            x, y, z, i, j = map(int, line.split())
            key = (x, y, z, i, j)
            count = int(next(stream))
            if key in seen or count < 1 or not (1 <= i <= N and 1 <= j <= N):
                raise ValueError(f"Invalid image record {key}")
            seen.add(key)
            matrix, weight = blocks[x, y, z]
            value = matrix[i-1, j-1] / (weight * count)
            for _ in range(count):
                dx, dy, dz = map(int, next(stream).split())
                if dx % 12 or dy % 6:
                    raise ValueError("Image outside the 12 × 6 superlattice")
                # kz = 0, so every out-of-plane image has phase one along z.
                result[x+dx, y+dy][i-1, j-1] += value
    if len(seen) != len(blocks)*N*N:
        raise ValueError("Missing orbital-pair translations")
    for (x, y), block in result.items():
        reverse = result.get((-x, -y))
        if reverse is None or not np.allclose(block, reverse.conj().T, rtol=0, atol=2e-6):
            raise ValueError(f"Unpaired hopping at {(x, y)}")
    return dict(result)


def spectrum(hops, points):
    """All energy ranks at each fractional k, with no Fermi shift."""
    vectors = np.array(list(hops))
    flat = np.stack(list(hops.values())).reshape(len(hops), -1)
    phases = np.exp(2j * np.pi * np.asarray(points) @ vectors.T)
    matrices = (phases @ flat).reshape(-1, N, N)
    if not np.allclose(matrices, matrices.conj().transpose(0, 2, 1), atol=2e-5, rtol=0):
        raise ValueError("Non-Hermitian Bloch matrices")
    return np.linalg.eigvalsh(matrices)


def reference_path():
    """Recover exact segment fractions. The .kpt file rounds to six decimals."""
    labels = (DATA / "wte2_band.labelinfo.dat").read_text().splitlines()
    if [line.split()[0] for line in labels] != ["G", "X", "M", "G", "Y"]:
        raise ValueError("Unexpected path labels")
    corners = np.array([line.split()[1:] for line in labels], float)
    anchors = corners[:, 0].astype(int) - 1
    samples = np.loadtxt(DATA / "wte2_band.dat").reshape(N, 325, 2)
    positions = np.loadtxt(DATA / "wte2_band.kpt", skiprows=1)
    if positions.shape != (325, 4) or tuple(anchors) != (0, 100, 155, 269, 324):
        raise ValueError("Unexpected path size or station numbers")
    path = np.empty((325, 4))
    for i, (start, end) in enumerate(zip(anchors, anchors[1:])):
        path[start:end+1] = np.linspace(corners[i, 1:], corners[i+1, 1:], end-start+1)
    if (not np.allclose(path[:, 1:], positions[:, :3], rtol=0, atol=5.1e-7)
            or not np.allclose(samples[:, :, 0], path[:, 0], rtol=0, atol=1e-7)
            or not np.isfinite(samples).all() or np.any(np.diff(samples[:, :, 1], axis=0) < 0)):
        raise ValueError("Inconsistent path, ordering or energies")
    return path[:, 1:3], samples[:, :, 1].T
