"""Dark pattern detector service."""

from typing import List, Dict, Any
import logging
from ..models import VisionModel, NLPModel, MultiModalFusion
from .ocr import OCRService
import numpy as np

logger = logging.getLogger(__name__)


class DarkPatternDetector:
    """Main detector that orchestrates vision, NLP, and fusion."""
    
    def __init__(
        self,
        vision_model: VisionModel,
        nlp_model: NLPModel,
        ocr_service: OCRService,
        fusion: MultiModalFusion
    ):
        """
        Initialize detector with all required components.
        
        Args:
            vision_model: Vision model instance
            nlp_model: NLP model instance
            ocr_service: OCR service instance
            fusion: Multi-modal fusion instance
        """
        self.vision_model = vision_model
        self.nlp_model = nlp_model
        self.ocr_service = ocr_service
        self.fusion = fusion
        
        logger.info("Dark pattern detector initialized")
    
    def detect(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect dark patterns in an image.
        
        Args:
            image: Input image as numpy array
        
        Returns:
            List of detected dark patterns with details
        """
        logger.info("Starting dark pattern detection")
        
        # Step 1: Detect UI elements using vision model
        ui_elements = self.vision_model.detect_ui_elements(image)
        logger.info(f"Detected {len(ui_elements)} UI elements")
        
        if not ui_elements:
            logger.info("No UI elements detected")
            return []
        
        # Step 2: Extract text from each detected element
        extracted_texts = []
        for element in ui_elements:
            bbox = element["bbox"]
            text = self.ocr_service.extract_text_from_region(image, bbox)
            extracted_texts.append(text)
        
        logger.info(f"Extracted text from {len(extracted_texts)} elements")
        
        # Step 3: Analyze text using NLP model
        nlp_results = []
        for text in extracted_texts:
            if text.strip():
                nlp_result = self.nlp_model.analyze_text(text)
            else:
                nlp_result = {
                    "dark_pattern": "none",
                    "confidence": 0.0
                }
            nlp_results.append(nlp_result)
        
        # Step 4: Fuse vision and NLP results
        fused_detections = self.fusion.batch_fuse(
            ui_elements,
            nlp_results,
            extracted_texts
        )
        
        # Step 5: Filter low confidence detections
        final_detections = self.fusion.filter_low_confidence(
            fused_detections,
            threshold=0.4
        )
        
        logger.info(f"Final detection count: {len(final_detections)}")
        return final_detections
    
    def detect_with_full_text(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Detect dark patterns and also analyze full page text.
        
        Args:
            image: Input image
        
        Returns:
            Dictionary with element-level and page-level detections
        """
        # Element-level detection
        element_detections = self.detect(image)
        
        # Full page text analysis
        full_text = self.ocr_service.get_full_text(image)
        page_level_analysis = self.nlp_model.analyze_text(full_text)
        
        return {
            "element_detections": element_detections,
            "page_analysis": page_level_analysis,
            "full_text": full_text
        }
