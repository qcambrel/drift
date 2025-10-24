import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim
from skimage.metrics import peak_signal_noise_ratio as psnr

def infer_channel_axis(img: np.ndarray):
    """
    Infer the channel axis of an image.
    """
    if img.ndim == 2:
        return None  # grayscale
    
    if img.ndim == 3:
        # Choose the axis sized 3 or 4
        for ax, size in enumerate(img.shape):
            if size in (3, 4):
                return ax
        return -1
    raise ValueError(f"Unexpected image ndim={img.ndim}; SSIM expects 2D or 3D (H,W[,C]).")

def compare_images(image1: Image, image2: Image) -> dict[float, float]:
    """
    Compare two images using structural similarity index (SSIM) and peak signal-to-noise ratio (PSNR).
    """
    image1 = np.array(image1)
    image2 = np.array(image2)

    channel_axis = infer_channel_axis(image1)

    H, W = image1.shape[:2]
    window = max(3, min(7, (min(H, W) if min(H, W) % 2 else min(H, W)-1)))

    image1 = image1.astype('float32')
    image2 = image2.astype('float32')

    ssim_data_range = float(image2.max() - image2.min()) or 1.0
    psnr_data_range = float(image1.max() - image1.min()) or 1.0

    ssim_value = ssim(image1, image2, channel_axis=channel_axis, win_size=window, data_range=ssim_data_range)
    psnr_value = psnr(image1, image2, data_range=psnr_data_range)
    
    result = {
        "ssim": ssim_value,
        "psnr": psnr_value
    }
    return result