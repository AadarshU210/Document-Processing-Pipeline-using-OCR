from pathlib import Path
from typing import List, Tuple

import fitz

def pdf_to_images(pdf_path:str, output_dir:str) -> List[Tuple[str, int, int]]:
    pdf_path_obj = Path(pdf_path)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(pdf_path_obj)
    results: List[Tuple[str,int,int]] = []

    for page_index in range(len(doc)):
        page = doc.load_page(page_index)

        # Render page to image
        pix = page.get_pixmap(dpi=300)
        width,height = pix.width, pix.height

        img_path = out_dir/f"page_{page_index + 1}.png"
        pix.save(str(img_path))

        results.append((str(img_path), width, height))
    
    doc.close()
    return results