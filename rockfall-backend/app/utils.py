
import numpy as np
from PIL import Image

def normalize_to_uint8(arr):
    # Normalize numeric array to 0-255
    if arr.size == 0:
        return np.zeros_like(arr, dtype=np.uint8)
    amin = np.min(arr)
    amax = np.max(arr)
    if amax - amin == 0:
        return np.zeros_like(arr, dtype=np.uint8)
    norm = (arr - amin) / (amax - amin)
    return (norm * 255).astype(np.uint8)

def save_heatmap_png(heatmap: np.ndarray, out_path: str):
    img = Image.fromarray(normalize_to_uint8(heatmap))
    img.save(out_path)
