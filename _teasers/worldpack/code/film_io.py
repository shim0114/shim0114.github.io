"""Portable fallback for the few OpenCV operations used by film.py."""
from functools import lru_cache
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import csr_matrix

IMREAD_COLOR = 1
INTER_NEAREST, INTER_LINEAR, INTER_AREA = 0, 1, 3


def imread(path, flags=IMREAD_COLOR):
    try:
        with Image.open(path) as img:
            return np.asarray(img.convert("RGB"))[:, :, ::-1].copy()
    except FileNotFoundError:
        return None


def imwrite(path, data):
    Image.fromarray(data[:, :, ::-1] if data.ndim == 3 else data).save(path)
    return True


@lru_cache(maxsize=16)
def _weights(n, count, mode):
    # Integrate fractional pixel coverage when reducing. Use half-pixel
    # centres for bilinear expansion, with clamped borders.
    scale = n / count
    samples = np.arange(count) * scale
    if mode == INTER_AREA:
        ix = samples.astype(int)[:, None] + np.arange(int(np.ceil(scale)) + 1)
        weights = np.maximum(0, np.minimum(ix + 1, samples[:, None] + scale)
                             - np.maximum(ix, samples[:, None])) / scale
    else:
        x = samples + (scale - 1) * 0.5
        left = np.floor(x).astype(int)
        ix = left[:, None] + np.arange(2)
        weights = np.stack((1 - (x - left), x - left), axis=1)
    iy = np.broadcast_to(np.arange(count)[:, None], ix.shape)
    out = csr_matrix((weights.astype(np.float32).ravel(),
                      (iy.ravel(), np.clip(ix, 0, n - 1).ravel())), shape=(count, n))
    out.eliminate_zeros()
    return out


def resize(data, size, interpolation=INTER_LINEAR):
    w, h = size
    H, W, channels = data.shape
    dtype = data.dtype
    if interpolation == INTER_NEAREST:
        return data[(np.arange(h) * H // h)[:, None], np.arange(w) * W // w]
    x = _weights(W, w, interpolation)
    y = _weights(H, h, interpolation)
    # Perform the horizontal pass at the lower of the two heights.
    if h <= H:
        data = (y @ data.reshape(H, -1)).reshape(h, W, channels)
    tmp = (x @ data.transpose(1, 0, 2).reshape(W, -1)).reshape(w, -1, channels)
    out = tmp.transpose(1, 0, 2)
    if h > H:
        out = (y @ out.reshape(H, -1)).reshape(h, w, channels)
    if dtype == np.uint8:
        return np.rint(out).astype(np.uint8)
    return np.ascontiguousarray(out)


def GaussianBlur(data, size, sigma):
    return ndimage.gaussian_filter(data, (sigma, sigma, 0), mode="mirror")
