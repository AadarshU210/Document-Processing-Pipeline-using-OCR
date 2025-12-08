from pathlib import Path
import cv2
import numpy as np

def enhance_image(input_path: str, output_path:str) -> str:
    in_path = Path(input_path)
    out_path = Path(output_path)

    if not in_path.exists():
        raise FileNotFoundError(f"Image not found: {input_path}")

    img = cv2.imread(str(in_path))
    if img is None:
        raise ValueError(f"Could not read image: {input_path}")

    # converting to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # denoise while preserving edges
    denoised = cv2.bilateralFilter(gray, d=9, sigmaColor=75,sigmaSpace=75)

    # adaptive threshold for better black/white contrast
    thr = cv2.adaptiveThreshold(denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY, 31, 2)

    # morphology to remove tiny noise
    kernel = np.ones((2, 2), np.uint8)
    cleaned = cv2.morphologyEx(thr, cv2.MORPH_CLOSE, kernel)


    # Verify image has content
    black_pixel_ratio = np.count_nonzero(cleaned == 0) / cleaned.size
    if black_pixel_ratio < 0.001:  # Less than 0.1% black pixels
        print(f"Warning: Image appears mostly blank: {input_path}")

    
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), cleaned)

    return str(out_path)