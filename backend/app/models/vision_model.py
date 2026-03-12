"""YOLOv8-based Computer Vision model for UI element detection."""

import torch
from ultralytics import YOLO
from typing import List, Dict, Any, Tuple
import numpy as np
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class VisionModel:
    """YOLOv8 wrapper for detecting UI elements in screenshots."""
    
    # UI element classes that YOLOv8 can detect
    UI_ELEMENT_CLASSES = {
        0: "button",
        1: "checkbox",
        2: "popup",
        3: "banner",
        4: "modal",
        5: "form",
        6: "dialog",
        7: "notification",
        8: "cookie_banner",
        9: "subscription_box"
    }
    
    def __init__(self, model_path: str = "yolov8n.pt", confidence_threshold: float = 0.5):
        """
        Initialize the YOLOv8 vision model.
        
        Args:
            model_path: Path to YOLOv8 model weights
            confidence_threshold: Minimum confidence score for detections
        """
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        logger.info(f"Vision model initialized on device: {self.device}")
    
    def load_model(self) -> None:
        """Load the YOLOv8 model into memory."""
        try:
            resolved_path = Path(self.model_path).resolve()
            logger.info(f"Loading YOLO model from: {resolved_path}")
            
            # Check if custom model exists, otherwise use pretrained
            if resolved_path.exists():
                logger.info(f"  ✅ Found model file ({resolved_path.stat().st_size / 1024 / 1024:.1f} MB)")
                self.model = YOLO(str(resolved_path))
            else:
                logger.warning(f"  ⚠️ Model not found at {resolved_path}")
                logger.info("  Falling back to pretrained YOLOv8n (will auto-download if needed)")
                self.model = YOLO("yolov8n.pt")  # Nano model for faster inference
            
            # Warm up the model
            logger.info("  Warming up model with dummy input...")
            dummy_input = np.zeros((640, 640, 3), dtype=np.uint8)
            _ = self.model(dummy_input, verbose=False)
            
            logger.info(f"  ✅ Vision model loaded on device: {self.device}")
        except Exception as e:
            logger.error(f"❌ Error loading vision model: {e}", exc_info=True)
            raise
    
    def detect_ui_elements(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect UI elements in an image.
        
        Args:
            image: Input image as numpy array (BGR format)
        
        Returns:
            List of detected UI elements with bounding boxes and classes
        """
        if self.model is None:
            self.load_model()
        
        try:
            # Run inference
            results = self.model(image, conf=self.confidence_threshold, verbose=False)
            
            detections = []
            for result in results:
                boxes = result.boxes
                
                for i in range(len(boxes)):
                    # Extract bounding box coordinates
                    box = boxes.xyxy[i].cpu().numpy()
                    x1, y1, x2, y2 = map(int, box)
                    
                    # Extract confidence and class
                    confidence = float(boxes.conf[i].cpu().numpy())
                    class_id = int(boxes.cls[i].cpu().numpy())
                    
                    # Map class ID to UI element name
                    ui_element = self.UI_ELEMENT_CLASSES.get(class_id, "unknown")
                    
                    detection = {
                        "bbox": {
                            "x": x1,
                            "y": y1,
                            "width": x2 - x1,
                            "height": y2 - y1
                        },
                        "confidence": confidence,
                        "ui_element": ui_element,
                        "class_id": class_id
                    }
                    
                    detections.append(detection)
            
            logger.info(f"Detected {len(detections)} UI elements")
            return detections
            
        except Exception as e:
            logger.error(f"Error during UI element detection: {e}")
            return []
    
    def is_suspicious_element(self, ui_element: str, confidence: float) -> bool:
        """
        Determine if a UI element is potentially suspicious.
        
        Args:
            ui_element: Type of UI element
            confidence: Detection confidence
        
        Returns:
            True if element is potentially suspicious
        """
        # Elements commonly used in dark patterns
        suspicious_elements = {
            "popup", "modal", "banner", "cookie_banner", 
            "notification", "subscription_box"
        }
        
        return ui_element in suspicious_elements and confidence > 0.6
    
    def extract_element_region(self, image: np.ndarray, bbox: Dict[str, int]) -> np.ndarray:
        """
        Extract a region of interest from the image based on bounding box.
        
        Args:
            image: Input image
            bbox: Bounding box dictionary with x, y, width, height
        
        Returns:
            Cropped image region
        """
        x, y, w, h = bbox["x"], bbox["y"], bbox["width"], bbox["height"]
        
        # Ensure coordinates are within image bounds
        height, width = image.shape[:2]
        x = max(0, min(x, width))
        y = max(0, min(y, height))
        w = max(0, min(w, width - x))
        h = max(0, min(h, height - y))
        
        return image[y:y+h, x:x+w]
    
    def unload_model(self) -> None:
        """Unload model from memory to free resources."""
        if self.model is not None:
            del self.model
            self.model = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            logger.info("Vision model unloaded")
