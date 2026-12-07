"""Exact per-pixel NumPy Z-buffer triangle rasterizer for CAD renders.

Replaces triangle-centroid painter's algorithm so long faces (beams, plates)
never draw in front of smaller foreground parts (screws, clamps, blowers).
"""

from __future__ import annotations

import numpy as np


def _scatter_batch(
    idx: np.ndarray,
    ox: np.ndarray,
    oy: np.ndarray,
    min_x: np.ndarray,
    min_y: np.ndarray,
    max_x: np.ndarray,
    max_y: np.ndarray,
    cx: np.ndarray,
    cy: np.ndarray,
    a0: np.ndarray,
    b0: np.ndarray,
    a1: np.ndarray,
    b1: np.ndarray,
    az: np.ndarray,
    bz: np.ndarray,
    cz: np.ndarray,
    rgb: np.ndarray,
    pids: np.ndarray | None,
    zbuf: np.ndarray,
    img: np.ndarray,
    pid_buf: np.ndarray | None,
    eps: float,
) -> None:
    """Vectorized exact Z-buffer pass for a batch of small triangles."""

    # Process in chunks to keep peak memory small (< 40 MB)
    chunk = max(2_000, 600_000 // max(1, len(ox)))
    for start in range(0, len(idx), chunk):
        c = idx[start : start + chunk]
        ix = min_x[c, None] + ox[None, :]  # (M, K)
        iy = min_y[c, None] + oy[None, :]  # (M, K)
        in_box = (ix <= max_x[c, None]) & (iy <= max_y[c, None])
        dx = (ix + 0.5) - cx[c, None]
        dy = (iy + 0.5) - cy[c, None]
        w0 = a0[c, None] * dx + b0[c, None] * dy
        w1 = a1[c, None] * dx + b1[c, None] * dy
        w2 = 1.0 - w0 - w1
        inside = in_box & (w0 >= eps) & (w1 >= eps) & (w2 >= eps)
        ti, ki = np.nonzero(inside)
        if len(ti) == 0:
            continue
        px = ix[ti, ki]
        py = iy[ti, ki]
        tri = c[ti]
        depth = w0[ti, ki] * az[tri] + w1[ti, ki] * bz[tri] + w2[ti, ki] * cz[tri]
        beats = depth > zbuf[py, px]
        if not np.any(beats):
            continue
        px, py, depth, tri = px[beats], py[beats], depth[beats], tri[beats]
        # Ascending depth order: when multiple triangles hit the same pixel,
        # the nearest (largest depth) writes last and wins deterministically.
        order = np.argsort(depth, kind="mergesort")
        px, py, depth, tri = px[order], py[order], depth[order], tri[order]
        zbuf[py, px] = depth
        img[py, px] = rgb[tri]
        if pid_buf is not None and pids is not None:
            pid_buf[py, px] = pids[tri]


def rasterize_zbuffer(
    width: int,
    height: int,
    xy: np.ndarray,
    z: np.ndarray,
    rgb: np.ndarray,
    *,
    bg_rgb: tuple[int, int, int] = (255, 255, 255),
    part_ids: np.ndarray | None = None,
    edge_darken: float = 0.0,
) -> np.ndarray:
    """Rasterize 2D-projected triangles with per-pixel depth testing.

    Parameters
    ----------
    width, height:
        Output image dimensions in pixels.
    xy:
        ``(N, 3, 2)`` float64 array of triangle vertex screen coordinates ``(x, y)``
        in pixel units (origin top-left, ``+x`` right, ``+y`` down).
    z:
        ``(N, 3)`` float64 array of vertex depths; larger values are closer to the camera.
    rgb:
        ``(N, 3)`` uint8 array of flat RGB colours per triangle.
    bg_rgb:
        Background fill colour.
    part_ids:
        Optional ``(N,)`` int32 array of per-triangle part indices.  When provided
        with ``edge_darken > 0``, pixels adjacent to a different part or a sharp
        depth silhouette are subtly darkened for visual separation.
    edge_darken:
        Strength of silhouette/part-boundary darkening in ``[0, 1]`` (0 = disabled).

    Returns
    -------
    ``(height, width, 3)`` uint8 RGB image array.
    """

    img = np.empty((height, width, 3), dtype=np.uint8)
    img[:, :] = bg_rgb
    if len(xy) == 0:
        return img

    zbuf = np.full((height, width), -np.inf, dtype=np.float64)
    pid_buf = np.full((height, width), -1, dtype=np.int32) if part_ids is not None else None

    ax, ay = xy[:, 0, 0], xy[:, 0, 1]
    bx, by = xy[:, 1, 0], xy[:, 1, 1]
    cx, cy = xy[:, 2, 0], xy[:, 2, 1]

    # 2x signed screen area; drop degenerate edge-on triangles
    denom = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    valid = np.abs(denom) > 1e-7
    if not np.any(valid):
        return img

    ax, ay = ax[valid], ay[valid]
    bx, by = bx[valid], by[valid]
    cx, cy = cx[valid], cy[valid]
    denom = denom[valid]
    z = z[valid]
    rgb = rgb[valid]
    pids = part_ids[valid] if part_ids is not None else None

    inv_denom = 1.0 / denom
    a0 = (by - cy) * inv_denom
    b0 = (cx - bx) * inv_denom
    a1 = (cy - ay) * inv_denom
    b1 = (ax - cx) * inv_denom

    min_x = np.maximum(0, np.floor(np.minimum(np.minimum(ax, bx), cx) - 0.5).astype(np.int32))
    max_x = np.minimum(width - 1, np.ceil(np.maximum(np.maximum(ax, bx), cx) - 0.5).astype(np.int32))
    min_y = np.maximum(0, np.floor(np.minimum(np.minimum(ay, by), cy) - 0.5).astype(np.int32))
    max_y = np.minimum(height - 1, np.ceil(np.maximum(np.maximum(ay, by), cy) - 0.5).astype(np.int32))

    in_bounds = (min_x <= max_x) & (min_y <= max_y)
    if not np.any(in_bounds):
        return img

    eps = -1e-4
    az, bz, cz = z[:, 0], z[:, 1], z[:, 2]
    bw = max_x - min_x + 1
    bh = max_y - min_y + 1

    # Tier 1: large triangles (> 16x16 px) — few in count, handled with tight 2D bbox slices
    large_mask = in_bounds & ((bw > 16) | (bh > 16))
    large_idx = np.flatnonzero(large_mask)
    px_all = np.arange(width, dtype=np.float64) + 0.5
    py_all = np.arange(height, dtype=np.float64) + 0.5

    for i in large_idx:
        x0, x1 = int(min_x[i]), int(max_x[i])
        y0, y1 = int(min_y[i]), int(max_y[i])
        dx = px_all[x0 : x1 + 1] - cx[i]
        dy = py_all[y0 : y1 + 1] - cy[i]
        w0 = a0[i] * dx[None, :] + b0[i] * dy[:, None]
        w1 = a1[i] * dx[None, :] + b1[i] * dy[:, None]
        w2 = 1.0 - w0 - w1
        inside = (w0 >= eps) & (w1 >= eps) & (w2 >= eps)
        if not np.any(inside):
            continue
        depth = w0 * az[i] + w1 * bz[i] + w2 * cz[i]
        zb_slice = zbuf[y0 : y1 + 1, x0 : x1 + 1]
        hit = inside & (depth > zb_slice)
        if not np.any(hit):
            continue
        zb_slice[hit] = depth[hit]
        img[y0 : y1 + 1, x0 : x1 + 1][hit] = rgb[i]
        if pid_buf is not None and pids is not None:
            pid_buf[y0 : y1 + 1, x0 : x1 + 1][hit] = pids[i]

    # Tier 2: vectorized small-triangle buckets (<= 2x2, <= 4x4, <= 8x8, <= 16x16)
    rem = in_bounds & ~large_mask
    for cap in (2, 4, 8, 16):
        bucket = rem & (bw <= cap) & (bh <= cap)
        b_idx = np.flatnonzero(bucket)
        if len(b_idx):
            gx, gy = np.meshgrid(np.arange(cap, dtype=np.int32), np.arange(cap, dtype=np.int32))
            _scatter_batch(
                b_idx, gx.ravel(), gy.ravel(),
                min_x, min_y, max_x, max_y, cx, cy, a0, b0, a1, b1, az, bz, cz,
                rgb, pids, zbuf, img, pid_buf, eps,
            )
            rem = rem & ~bucket

    if edge_darken > 0.0 and pid_buf is not None:
        fg = pid_buf >= 0
        edge = np.zeros((height, width), dtype=bool)
        edge[:, 1:] |= fg[:, 1:] & (pid_buf[:, 1:] != pid_buf[:, :-1])
        edge[:, :-1] |= fg[:, :-1] & (pid_buf[:, :-1] != pid_buf[:, 1:])
        edge[1:, :] |= fg[1:, :] & (pid_buf[1:, :] != pid_buf[:-1, :])
        edge[:-1, :] |= fg[:-1, :] & (pid_buf[:-1, :] != pid_buf[1:, :])
        if np.any(fg):
            z_safe = np.where(fg, zbuf, 0.0)
            z_span = float(np.max(zbuf[fg]) - np.min(zbuf[fg]))
            if z_span > 1e-6:
                thresh = max(1.5, 0.025 * z_span)
                valid_lr = fg[:, 1:] & fg[:, :-1]
                dz_lr = valid_lr & (np.abs(z_safe[:, 1:] - z_safe[:, :-1]) > thresh)
                edge[:, 1:] |= dz_lr & (z_safe[:, 1:] > z_safe[:, :-1])
                edge[:, :-1] |= dz_lr & (z_safe[:, :-1] > z_safe[:, 1:])
                valid_ud = fg[1:, :] & fg[:-1, :]
                dz_ud = valid_ud & (np.abs(z_safe[1:, :] - z_safe[:-1, :]) > thresh)
                edge[1:, :] |= dz_ud & (z_safe[1:, :] > z_safe[:-1, :])
                edge[:-1, :] |= dz_ud & (z_safe[:-1, :] > z_safe[1:, :])
        scale = 1.0 - min(1.0, edge_darken)
        img[edge] = (img[edge].astype(np.float32) * scale).astype(np.uint8)

    return img
