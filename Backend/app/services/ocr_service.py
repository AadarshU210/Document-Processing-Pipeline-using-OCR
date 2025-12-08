from pathlib import Path
from typing import List, Dict, Any
from doctr.io import DocumentFile
from doctr.models import ocr_predictor

_ocr_model = None # lazy initialization

def get_ocr_model():
    # Loading OCR model once and reuse it later

    global _ocr_model
    if _ocr_model is None:
        _ocr_model = ocr_predictor(pretrained=True)

    return _ocr_model

def extract_ocr_items(image_path: str) -> List[Dict[str, Any]]:
    # it will Run OCR on single image and return a list of items

    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found for OCR: {image_path}")

    model = get_ocr_model()

    # DocTR expects a DocumentFile
    doc = DocumentFile.from_images(str(path))
    result = model(doc)
    exported = result.export()

    items: List[Dict[str, Any]] = []

    # We are considering each line as one OCR item

    for page in exported["pages"]:
        for block in page["blocks"]:
            for line in block["lines"]:
                words = line["words"]
                if not words:
                    continue

                text = " ".join(w["value"] for w in words)

                # line["geometry"] is ((xmin, ymin), (xmax, ymax)) in relative coordinates
                (xmin, ymin), (xmax, ymax) = line["geometry"]

                avg_confidence = sum(w["confidence"] for w in words)/len(words)

                items.append(
                    {
                        "text":text,
                        "bbox_xmin":float(xmin),
                        "bbox_ymin":float(ymin),
                        "bbox_xmax":float(xmax),
                        "bbox_ymax":float(ymax),
                        "confidence":float(avg_confidence)
                    }
                )

    return items