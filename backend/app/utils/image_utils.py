"""Image processing utilities."""

import cv2
import numpy as np
from typing import List, Dict, Any, Tuple
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def draw_bounding_boxes(
    image: np.ndarray,
    detections: List[Dict[str, Any]],
    thickness: int = 2
) -> np.ndarray:
    """
    Draw bounding boxes on image for detected dark patterns.
    
    Args:
        image: Input image
        detections: List of detections with bounding boxes
        thickness: Line thickness for boxes
    
    Returns:
        Image with drawn bounding boxes
    """
    annotated = image.copy()
    
    # Color mapping for different severity levels
    severity_colors = {
        "high": (0, 0, 255),      # Red
        "medium": (0, 165, 255),  # Orange
        "low": (0, 255, 255),     # Yellow
        "none": (128, 128, 128)   # Gray
    }
    
    for detection in detections:
        bbox = detection.get("location", {})
        severity = detection.get("severity", "low")
        dark_pattern = detection.get("dark_pattern", "unknown")
        confidence = detection.get("confidence", 0.0)
        
        x = bbox.get("x", 0)
        y = bbox.get("y", 0)
        w = bbox.get("width", 0)
        h = bbox.get("height", 0)
        
        # Get color based on severity
        color = severity_colors.get(severity, (255, 255, 255))
        
        # Draw rectangle
        cv2.rectangle(
            annotated,
            (x, y),
            (x + w, y + h),
            color,
            thickness
        )
        
        # Prepare label
        label = f"{dark_pattern}: {confidence:.2f}"
        
        # Calculate label size
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        font_thickness = 1
        (label_w, label_h), baseline = cv2.getTextSize(
            label, font, font_scale, font_thickness
        )
        
        # Draw label background
        cv2.rectangle(
            annotated,
            (x, y - label_h - 10),
            (x + label_w + 10, y),
            color,
            -1
        )
        
        # Draw label text
        cv2.putText(
            annotated,
            label,
            (x + 5, y - 5),
            font,
            font_scale,
            (255, 255, 255),
            font_thickness
        )
    
    return annotated


def save_image(image: np.ndarray, path: str) -> bool:
    """
    Save image to file.
    
    Args:
        image: Image to save
        path: Output path
    
    Returns:
        True if successful
    """
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(path, image)
        logger.info(f"Image saved to {path}")
        return True
    except Exception as e:
        logger.error(f"Error saving image: {e}")
        return False


def load_image(path: str) -> np.ndarray:
    """
    Load image from file.
    
    Args:
        path: Image path
    
    Returns:
        Image as numpy array
    """
    image = cv2.imread(path)
    if image is None:
        raise ValueError(f"Could not load image from {path}")
    return image


def resize_image(
    image: np.ndarray,
    max_width: int = 1920,
    max_height: int = 1080
) -> np.ndarray:
    """
    Resize image while maintaining aspect ratio.
    
    Args:
        image: Input image
        max_width: Maximum width
        max_height: Maximum height
    
    Returns:
        Resized image
    """
    h, w = image.shape[:2]
    
    # Calculate scaling factor
    scale = min(max_width / w, max_height / h, 1.0)
    
    if scale < 1.0:
        new_w = int(w * scale)
        new_h = int(h * scale)
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
        return resized
    
    return image


def validate_image(image_bytes: bytes, max_size: int = 10485760) -> bool:
    """
    Validate image size and format.
    
    Args:
        image_bytes: Image as bytes
        max_size: Maximum size in bytes
    
    Returns:
        True if valid
    """
    if len(image_bytes) > max_size:
        return False
    
    # Try to decode
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return img is not None
    except:
        return False
