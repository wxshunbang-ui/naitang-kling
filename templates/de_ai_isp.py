#!/usr/bin/env python3
"""Real-camera ISP optical post-processor to eliminate synthetic AI plastic sheen:
- Subtle optical lens micro-rolloff (removes razor-synthetic CGI edges)
- Highlight shoulder compression (prevents digital clipping / waxy speculars)
- Authentic monochromatic CMOS / Kodak Portra luminance grain (weighted toward midtones/shadows)
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


def apply_real_camera_isp(src: Path, dst: Path, grain_sigma: float = 2.6, lens_soft: float = 0.28, seed: int = 42) -> Path:
    im = Image.open(src).convert("RGB")
    soft = im.filter(ImageFilter.GaussianBlur(radius=lens_soft))

    arr = np.asarray(im, dtype=np.float32)
    arr_soft = np.asarray(soft, dtype=np.float32)
    # Blend 25% optical lens softness to break synthetic AI pixel sharpness
    img = arr * 0.75 + arr_soft * 0.25

    # Natural highlight roll-off + gentle filmic S-shoulder (removes plastic forehead/nose shine)
    norm = img / 255.0
    norm = norm - 0.025 * np.clip((norm - 0.72) / 0.28, 0.0, 1.0) ** 1.6

    # Midtone/shadow-weighted monochromatic luminance CMOS sensor grain
    rng = np.random.default_rng(seed)
    h, w, _ = norm.shape
    # Generate slightly spatially correlated organic grain (like real Bayer demosaiced sensor noise)
    raw_noise = rng.normal(0.0, 1.0, size=(h, w)).astype(np.float32)
    grain_im = Image.fromarray(np.clip((raw_noise * 32 + 128), 0, 255).astype(np.uint8), mode="L")
    grain_im = grain_im.filter(ImageFilter.GaussianBlur(radius=0.38))
    grain = (np.asarray(grain_im, dtype=np.float32) - 128.0) / 22.0  # std ~ 1.0

    luma = 0.299 * norm[:, :, 0] + 0.587 * norm[:, :, 1] + 0.114 * norm[:, :, 2]
    weight = (0.55 + 0.65 * (1.0 - np.abs(luma - 0.42)))[:, :, None]
    out = np.clip(norm * 255.0 + grain[:, :, None] * grain_sigma * weight, 0.0, 255.0).astype(np.uint8)

    Image.fromarray(out, mode="RGB").save(dst, format="JPEG", quality=94, subsampling=0)
    return dst
