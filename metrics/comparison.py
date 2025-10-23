from skimage.metrics import structural_similarity as ssim
from skimage.metrics import peak_signal_to_noise_ratio as psnr

def compare_images(image1, image2) -> dict[float, float]:
    """
    Compare two images using structural similarity index (SSIM) and peak signal-to-noise ratio (PSNR).
    """
    ssim_value = ssim(image1, image2)
    psnr_value = psnr(image1, image2)
    result = {
        "ssim": ssim_value,
        "psnr": psnr_value
    }
    return result