"""Multi-modal fusion for combining vision and NLP signals."""

from typing import Dict, List, Any
import logging
from ..schemas.responses import DarkPatternType

logger = logging.getLogger(__name__)


class MultiModalFusion:
    """Combines visual and textual signals for final dark pattern classification."""
    
    # Severity mapping for different pattern types
    SEVERITY_MAP = {
        DarkPatternType.CONFIRMSHAMING: "high",
        DarkPatternType.FORCED_ACTION: "high",
        DarkPatternType.HIDDEN_COSTS: "high",
        DarkPatternType.ROACH_MOTEL: "high",
        DarkPatternType.URGENCY: "medium",
        DarkPatternType.SCARCITY: "medium",
        DarkPatternType.MISDIRECTION: "medium",
        DarkPatternType.PRESELECTION: "low",
        DarkPatternType.NONE: "none"
    }
    
    # UI element to pattern likelihood mapping
    ELEMENT_PATTERN_AFFINITY = {
        "popup": ["urgency", "scarcity", "forced_action"],
        "modal": ["forced_action", "confirmshaming"],
        "banner": ["urgency", "scarcity"],
        "cookie_banner": ["forced_action", "preselection"],
        "notification": ["urgency", "scarcity"],
        "subscription_box": ["preselection", "confirmshaming"],
        "button": ["confirmshaming", "misdirection"],
        "checkbox": ["preselection"],
        "form": ["forced_action", "hidden_costs"]
    }
    
    def __init__(self, vision_weight: float = 0.4, nlp_weight: float = 0.6):
        """
        Initialize fusion module.
        
        Args:
            vision_weight: Weight for vision model signals (0-1)
            nlp_weight: Weight for NLP model signals (0-1)
        """
        self.vision_weight = vision_weight
        self.nlp_weight = nlp_weight
        
        # Normalize weights
        total = vision_weight + nlp_weight
        self.vision_weight /= total
        self.nlp_weight /= total
        
        logger.info(f"Fusion initialized with weights - Vision: {self.vision_weight}, NLP: {self.nlp_weight}")
    
    def fuse_detections(
        self,
        vision_detection: Dict[str, Any],
        nlp_result: Dict[str, Any],
        extracted_text: str
    ) -> Dict[str, Any]:
        """
        Fuse vision and NLP detections into final classification.
        
        Args:
            vision_detection: Detection from vision model
            nlp_result: Analysis from NLP model
            extracted_text: Text extracted from UI element
        
        Returns:
            Fused detection result
        """
        ui_element = vision_detection.get("ui_element", "unknown")
        vision_confidence = vision_detection.get("confidence", 0.0)
        
        nlp_pattern = nlp_result.get("dark_pattern", "none")
        nlp_confidence = nlp_result.get("confidence", 0.0)
        
        # Strategy 1: If NLP found a pattern with high confidence, use it
        if nlp_pattern != "none" and nlp_confidence >= 0.7:
            final_pattern = nlp_pattern
            final_confidence = self._calculate_weighted_confidence(
                vision_confidence, nlp_confidence
            )
        
        # Strategy 2: Check UI element affinity
        elif ui_element in self.ELEMENT_PATTERN_AFFINITY:
            affinity_patterns = self.ELEMENT_PATTERN_AFFINITY[ui_element]
            
            if nlp_pattern in affinity_patterns:
                # Strong match between element type and pattern
                final_pattern = nlp_pattern
                final_confidence = min(
                    self._calculate_weighted_confidence(vision_confidence, nlp_confidence) + 0.1,
                    1.0
                )
            else:
                # Use NLP result but with adjusted confidence
                final_pattern = nlp_pattern if nlp_pattern != "none" else "misdirection"
                final_confidence = self._calculate_weighted_confidence(
                    vision_confidence, nlp_confidence
                )
        
        # Strategy 3: Default fusion
        else:
            final_pattern = nlp_pattern if nlp_pattern != "none" else "none"
            final_confidence = self._calculate_weighted_confidence(
                vision_confidence, nlp_confidence
            )
        
        # Determine severity
        try:
            pattern_enum = DarkPatternType(final_pattern)
            severity = self.SEVERITY_MAP.get(pattern_enum, "low")
        except ValueError:
            severity = "low"
        
        # Generate description
        description = self._generate_description(
            final_pattern, ui_element, extracted_text
        )
        
        return {
            "dark_pattern": final_pattern,
            "confidence": round(final_confidence, 3),
            "ui_element": ui_element,
            "description": description,
            "severity": severity,
            "extracted_text": extracted_text,
            "location": vision_detection.get("bbox", {})
        }
    
    def _calculate_weighted_confidence(
        self, 
        vision_conf: float, 
        nlp_conf: float
    ) -> float:
        """
        Calculate weighted confidence score.
        
        Args:
            vision_conf: Vision model confidence
            nlp_conf: NLP model confidence
        
        Returns:
            Weighted confidence
        """
        return (vision_conf * self.vision_weight) + (nlp_conf * self.nlp_weight)
    
    def _generate_description(
        self, 
        pattern: str, 
        ui_element: str, 
        text: str
    ) -> str:
        """
        Generate human-readable description.
        
        Args:
            pattern: Dark pattern type
            ui_element: UI element type
            text: Extracted text
        
        Returns:
            Description string
        """
        descriptions = {
            "confirmshaming": f"This {ui_element} uses guilt-inducing language to manipulate user choice",
            "forced_action": f"This {ui_element} forces users to take an action they may not want",
            "misdirection": f"This {ui_element} uses misleading design to confuse users",
            "scarcity": f"This {ui_element} creates artificial scarcity to pressure users",
            "urgency": f"This {ui_element} creates false urgency to rush decision-making",
            "hidden_costs": f"This {ui_element} may hide additional costs or fees",
            "preselection": f"This {ui_element} has pre-selected options that benefit the company",
            "roach_motel": f"This {ui_element} makes it difficult to cancel or opt-out",
            "none": f"No dark pattern detected in this {ui_element}"
        }
        
        base_description = descriptions.get(pattern, f"Potential dark pattern in {ui_element}")
        
        # Add text snippet if available
        if text and len(text) > 0:
            text_snippet = text[:80] + "..." if len(text) > 80 else text
            base_description += f' - Text: "{text_snippet}"'
        
        return base_description
    
    def batch_fuse(
        self,
        vision_detections: List[Dict[str, Any]],
        nlp_results: List[Dict[str, Any]],
        texts: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Fuse multiple detections in batch.
        
        Args:
            vision_detections: List of vision detections
            nlp_results: List of NLP results
            texts: List of extracted texts
        
        Returns:
            List of fused results
        """
        if len(vision_detections) != len(nlp_results) or len(vision_detections) != len(texts):
            logger.warning("Mismatched lengths in batch fusion")
            min_len = min(len(vision_detections), len(nlp_results), len(texts))
            vision_detections = vision_detections[:min_len]
            nlp_results = nlp_results[:min_len]
            texts = texts[:min_len]
        
        fused_results = []
        for vision_det, nlp_res, text in zip(vision_detections, nlp_results, texts):
            fused = self.fuse_detections(vision_det, nlp_res, text)
            fused_results.append(fused)
        
        return fused_results
    
    def filter_low_confidence(
        self,
        detections: List[Dict[str, Any]],
        threshold: float = 0.5
    ) -> List[Dict[str, Any]]:
        """
        Filter out low confidence detections.
        
        Args:
            detections: List of detections
            threshold: Minimum confidence threshold
        
        Returns:
            Filtered detections
        """
        filtered = [
            det for det in detections 
            if det.get("confidence", 0.0) >= threshold
        ]
        
        logger.info(f"Filtered {len(detections) - len(filtered)} low confidence detections")
        return filtered
