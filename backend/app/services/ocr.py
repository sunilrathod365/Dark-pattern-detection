"""OCR service for extracting text from images using EasyOCR."""

import easyocr
import numpy as np
from typing import List, Dict, Any, Tuple
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class OCRService:
    """Service for extracting text from images."""
    
    def __init__(self, languages: List[str] = None, use_gpu: bool = False):
        """
        Initialize OCR service.
        
        Args:
            languages: List of language codes (default: ['en'])
            use_gpu: Whether to use GPU acceleration
        """
        self.languages = languages or ['en']
        self.use_gpu = use_gpu
        self.reader = None
        
        logger.info(f"OCR service initialized for languages: {self.languages}")
    
    def load_reader(self) -> None:
        """Load the EasyOCR reader."""
        try:
            logger.info("Loading EasyOCR reader...")
            self.reader = easyocr.Reader(
                self.languages,
                gpu=self.use_gpu,
                verbose=False
            )
            logger.info("EasyOCR reader loaded successfully")
        except Exception as e:
            logger.error(f"Error loading OCR reader: {e}")
            raise
    
    def extract_text_from_image(
        self, 
        image: np.ndarray,
        detail: int = 1
    ) -> List[Dict[str, Any]]:
        """
        Extract text from an image.
        
        Args:
            image: Input image as numpy array
            detail: Level of detail (0=simple, 1=detailed with bounding boxes)
        
        Returns:
            List of detected text with bounding boxes and confidence
        """
        if self.reader is None:
            self.load_reader()
        
        try:
            # Run OCR
            results = self.reader.readtext(image, detail=detail)
            
            extracted_texts = []
            for result in results:
                if detail == 1:
                    bbox, text, confidence = result
                    
                    # Convert bbox to standard format
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    
                    x_min, x_max = int(min(x_coords)), int(max(x_coords))
                    y_min, y_max = int(min(y_coords)), int(max(y_coords))
                    
                    extracted_texts.append({
                        "text": text,
                        "confidence": float(confidence),
                        "bbox": {
                            "x": x_min,
                            "y": y_min,
                            "width": x_max - x_min,
                            "height": y_max - y_min
                        }
                    })
                else:
                    # Simple mode, just text
                    extracted_texts.append({
                        "text": result,
                        "confidence": 1.0,
                        "bbox": None
                    })
            
            logger.info(f"Extracted {len(extracted_texts)} text regions")
            return extracted_texts
            
        except Exception as e:
            logger.error(f"Error during text extraction: {e}")
            return []
    
    def extract_text_from_region(
        self, 
        image: np.ndarray, 
        bbox: Dict[str, int]
    ) -> str:
        """
        Extract text from a specific region of an image.
        
        Args:
            image: Input image
            bbox: Bounding box dictionary with x, y, width, height
        
        Returns:
            Extracted text as string
        """
        # Crop the region
        x, y, w, h = bbox["x"], bbox["y"], bbox["width"], bbox["height"]
        
        # Ensure coordinates are within bounds
        height, width = image.shape[:2]
        x = max(0, min(x, width))
        y = max(0, min(y, height))
        w = max(0, min(w, width - x))
        h = max(0, min(h, height - y))
        
        region = image[y:y+h, x:x+w]
        
        # Extract text from region
        if self.reader is None:
            self.load_reader()
        
        try:
            results = self.reader.readtext(region, detail=0)
            text = " ".join(results) if results else ""
            return text
        except Exception as e:
            logger.error(f"Error extracting text from region: {e}")
            return ""
    
    def get_full_text(self, image: np.ndarray) -> str:
        """
        Get all text from image as a single string.
        
        Args:
            image: Input image
        
        Returns:
            All extracted text concatenated
        """
        results = self.extract_text_from_image(image, detail=1)
        texts = [r["text"] for r in results]
        return " ".join(texts)
    
    def unload_reader(self) -> None:
        """Unload the OCR reader to free memory."""
        if self.reader is not None:
            del self.reader
            self.reader = None
            logger.info("OCR reader unloaded")
