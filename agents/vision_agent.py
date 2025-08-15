from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
import cv2
import pytesseract
import numpy as np
import os
from typing import Optional

router = APIRouter(prefix="/vision", tags=["vision"])

class OCRResponse(BaseModel):
    success: bool
    text: Optional[str] = None
    error: Optional[str] = None

class VisionHealthResponse(BaseModel):
    status: str
    service: str
    dependencies: dict

@router.post("/ocr", response_model=OCRResponse)
async def image_ocr(file: UploadFile = File(...)):
    """
    Extract text from uploaded image using OCR (Optical Character Recognition)
    
    Args:
        file: Image file to process (supports common formats: PNG, JPG, JPEG, etc.)
    
    Returns:
        OCRResponse with extracted text or error message
    """
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read file contents
        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Empty file uploaded")
        
        # Convert bytes to numpy array
        npimg = np.frombuffer(contents, np.uint8)
        
        # Decode image
        img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image format or corrupted file")
        
        # Perform OCR using Tesseract
        # Configure Tesseract for better accuracy
        custom_config = r'--oem 3 --psm 6'
        text = pytesseract.image_to_string(img, config=custom_config)
        
        # Clean up extracted text
        text = text.strip()
        
        return OCRResponse(
            success=True,
            text=text if text else "No text detected in image"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return OCRResponse(
            success=False,
            error=f"OCR processing failed: {str(e)}"
        )

@router.post("/ocr/advanced", response_model=OCRResponse)
async def advanced_ocr(file: UploadFile = File(...), lang: str = "eng", psm: int = 6):
    """
    Advanced OCR with language and page segmentation mode options
    
    Args:
        file: Image file to process
        lang: Language code for OCR (default: 'eng')
        psm: Page segmentation mode (default: 6)
    
    Returns:
        OCRResponse with extracted text or error message
    """
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read and process image
        contents = await file.read()
        npimg = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image format")
        
        # Preprocess image for better OCR results
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply threshold to get better contrast
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Configure Tesseract with custom parameters
        custom_config = f'--oem 3 --psm {psm} -l {lang}'
        text = pytesseract.image_to_string(thresh, config=custom_config)
        
        text = text.strip()
        
        return OCRResponse(
            success=True,
            text=text if text else "No text detected in image"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return OCRResponse(
            success=False,
            error=f"Advanced OCR processing failed: {str(e)}"
        )

@router.get("/health", response_model=VisionHealthResponse)
def health_check():
    """
    Check the health status of the Vision Agent and its dependencies
    
    Returns:
        VisionHealthResponse with service status and dependency information
    """
    dependencies = {}
    
    # Check OpenCV
    try:
        dependencies["opencv"] = {
            "status": "available",
            "version": cv2.__version__
        }
    except Exception as e:
        dependencies["opencv"] = {
            "status": "error",
            "error": str(e)
        }
    
    # Check Tesseract
    try:
        version = pytesseract.get_tesseract_version()
        dependencies["tesseract"] = {
            "status": "available",
            "version": str(version)
        }
    except Exception as e:
        dependencies["tesseract"] = {
            "status": "error",
            "error": str(e)
        }
    
    # Check NumPy
    try:
        dependencies["numpy"] = {
            "status": "available",
            "version": np.__version__
        }
    except Exception as e:
        dependencies["numpy"] = {
            "status": "error",
            "error": str(e)
        }
    
    # Determine overall status
    all_healthy = all(
        dep.get("status") == "available" 
        for dep in dependencies.values()
    )
    
    return VisionHealthResponse(
        status="healthy" if all_healthy else "degraded",
        service="Vision Agent - OCR Service",
        dependencies=dependencies
    )

@router.get("/supported-languages")
def get_supported_languages():
    """
    Get list of supported languages for OCR
    
    Returns:
        Dictionary with supported language codes and names
    """
    try:
        # Get available languages from Tesseract
        langs = pytesseract.get_languages(config='')
        
        # Common language mappings
        lang_names = {
            'eng': 'English',
            'spa': 'Spanish',
            'fra': 'French',
            'deu': 'German',
            'ita': 'Italian',
            'por': 'Portuguese',
            'rus': 'Russian',
            'chi_sim': 'Chinese (Simplified)',
            'chi_tra': 'Chinese (Traditional)',
            'jpn': 'Japanese',
            'kor': 'Korean',
            'ara': 'Arabic',
            'hin': 'Hindi'
        }
        
        supported = {}
        for lang in langs:
            supported[lang] = lang_names.get(lang, lang.title())
        
        return {
            "success": True,
            "supported_languages": supported,
            "total_count": len(supported)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get supported languages: {str(e)}"
        }