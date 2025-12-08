from pathlib import Path
from typing import List
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlmodel import Session, select
from db.session import get_session
from models import Document, OCRItem, Page, DocumentStatus
from schemas import DocumentRead, PageRead
from services.pdf_service import pdf_to_images
from services.image_service import enhance_image
from services.ocr_service import extract_ocr_items

router = APIRouter()

# where we'll store uploads and page images
BASE_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = BASE_DIR/"uploads"
RAW_PAGES_DIR = BASE_DIR/"pages_raw"
ENHANCED_PAGES_DIR = BASE_DIR/"pages_enhanced"

for d in (UPLOAD_DIR, RAW_PAGES_DIR, ENHANCED_PAGES_DIR):
    d.mkdir(parents=True, exist_ok=True)

@router.post("/upload", response_model=List[DocumentRead])
async def upload_documents(
    files: List[UploadFile] = File(...),
    session:Session = Depends(get_session)
):
    if not files:
        raise HTTPException(status_code = 400, detail = "No files uploaded")

    document_response: List[DocumentRead] = []

    for file in files:

        document: Document | None = None

        try:
            # Save original PDF
        
            contents = await file.read()
            pdf_path = UPLOAD_DIR/file.filename
            with open(pdf_path, "wb") as f:
                f.write(contents)
    
            # Creating document entry
            document = Document(filename=file.filename, status=DocumentStatus.PROCESSING)
            session.add(document)
            session.commit()
            session.refresh(document)
    
            # Split PDF into images
            doc_pages_dir = RAW_PAGES_DIR/f"doc_{document.id}"
            page_images = pdf_to_images(str(pdf_path), str(doc_pages_dir))
    
            page_objs: List[PageRead] = []
    
            for idx, (raw_img_path, width, height) in enumerate(page_images, start = 1):
                
                # preprocessing image using opencv service
                enhanced_dir = ENHANCED_PAGES_DIR/f"doc_{document.id}"
                enhanced_dir.mkdir(parents=True, exist_ok = True)
                enhanced_path = enhanced_dir/f"page_{idx}.png"
                enhanced_image_path = enhance_image(
                    raw_img_path, str(enhanced_path)
                )

                

                page = Page(
                    document_id = document.id,
                    page_number = idx,
                    raw_image_path = raw_img_path,
                    enhanced_image_path=enhanced_image_path,
                    width=width,
                    height=height,
                )
                 
                session.add(page)
                session.commit()
                session.refresh(page)

                # using OCR service for this particular page and storing OCR items

                ocr_items = extract_ocr_items(enhanced_image_path)
                for item in ocr_items:
                    ocr_row = OCRItem(
                        page_id=page.id,
                        text=item["text"],
                        bbox_xmin=item["bbox_xmin"],
                        bbox_ymin=item["bbox_ymin"],
                        bbox_xmax=item["bbox_xmax"],
                        bbox_ymax=item["bbox_ymax"],
                        confidence=item["confidence"],
                        bbox_type=None
                    )
                    session.add(ocr_row)
                
                session.commit()

                page_objs.append(
                    PageRead(
                        id = page.id,
                        page_number = page.page_number,
                        raw_image_path = page.raw_image_path,
                        enhanced_image_path=page.enhanced_image_path
                    )
                )

            # Changing status to completed 
            document.status = DocumentStatus.COMPLETED
            session.add(document)
            session.commit()

            # Building Response object
            document_response.append(
                DocumentRead(
                    id = document.id,
                    filename = document.filename,
                    uploaded_at = document.uploaded_at,
                    pages = page_objs,
                )
            )

        except Exception as e:
            # If we created a Document already, mark as FAILED
            if document is not None:
                document.status = DocumentStatus.FAILED
                session.add(document)
                session.commit()

            # For now, re-raise to return 500 (later we can customize error)
            raise HTTPException(
                status_code=500,
                detail=f"Error processing document {file.filename}: {e}",
            )
        
    return document_response

@router.get("/{document_id}", response_model=DocumentRead)
def get_document(document_id:int, session:Session = Depends(get_session)):
    document = session.get(Document, document_id)
    if not document:
         raise HTTPException(status_code=404, detail="Document not found")
    
    statement = (
        select(Page)
        .where(Page.document_id == document_id)
        .order_by(Page.page_number)
    )
    pages = session.exec(statement).all()

    return DocumentRead(
        id = document.id,
        filename = document.filename,
        uploaded_at = document.uploaded_at,
        pages = [
            PageRead(
                id=page.id,
                page_number=page.page_number,
                raw_image_path=page.raw_image_path,
                enhanced_image_path=page.enhanced_image_path
            )
            for page in pages
        ]
    )
    