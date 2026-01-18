"""Clothing Item Detection using YOLOv8 with pose estimation fallback"""

import cv2
import numpy as np
from ultralytics import YOLO
from pathlib import Path
from typing import Dict, List, Tuple
import config

# Try to import pose-based detector
try:
    from detection_pose import PoseBasedDetector, MEDIAPIPE_AVAILABLE
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    PoseBasedDetector = None

class ClothingDetector:
    """Detects clothing items in outfit images using YOLOv8 with pose estimation fallback"""
    
    def __init__(self, model_path: str = None, use_pose_fallback: bool = True):
        """
        Initialize YOLO model for clothing detection
        
        Args:
            model_path: Path to custom YOLO model. If None, uses default.
            use_pose_fallback: Use pose estimation for better detection (if available)
        """
        if model_path is None:
            model_path = config.YOLO_MODEL
        
        self.model = YOLO(model_path)
        self.clothing_classes = config.CLOTHING_CLASSES
        self.use_pose_fallback = use_pose_fallback and MEDIAPIPE_AVAILABLE
        
        if self.use_pose_fallback:
            try:
                self.pose_detector = PoseBasedDetector()
                print("✓ Pose-based detection available for better accuracy")
            except:
                self.use_pose_fallback = False
                print("⚠ Pose detection not available, using YOLO fallback")
        
    def detect(self, image_path: str) -> Dict[str, List[Tuple[int, int, int, int]]]:
        """
        Detect clothing items in an outfit image
        
        Args:
            image_path: Path to the outfit image
            
        Returns:
            Dictionary mapping clothing types to bounding boxes
            Example: {
                "tshirt": [(x1, y1, x2, y2), ...],
                "jeans": [(x1, y1, x2, y2)],
                ...
            }
        """
        # Run YOLO detection
        results = self.model(
            image_path,
            conf=config.YOLO_CONFIDENCE,
            iou=config.YOLO_IOU
        )
        
        detections = {}
        person_boxes = []
        detected_classes = set()
        
        # Process results
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    # Get class name
                    class_id = int(box.cls[0])
                    class_name = result.names[class_id].lower()
                    detected_classes.add(class_name)
                    
                    # Store person detections for fallback
                    if class_name == "person":
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        person_boxes.append((int(x1), int(y1), int(x2), int(y2)))
                    
                    # Map to our clothing categories
                    category = self._map_to_category(class_name)
                    if category:
                        # Get bounding box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        bbox = (int(x1), int(y1), int(x2), int(y2))
                        
                        if category not in detections:
                            detections[category] = []
                        detections[category].append(bbox)
        
        # Debug: Show what YOLO detected
        if detected_classes:
            print(f"  YOLO detected classes: {', '.join(sorted(detected_classes))}")
        
        # Fallback: Use pose estimation if available, otherwise use bounding box regions
        if not detections:
            if self.use_pose_fallback:
                print("  ⚠ No clothing items detected by YOLO, trying pose-based detection...")
                pose_detections = self.pose_detector.detect(image_path)
                if pose_detections:
                    print(f"  ✓ Pose detection found {sum(len(v) for v in pose_detections.values())} clothing regions")
                    return pose_detections
                else:
                    print("  ⚠ Pose detection also failed, using bounding box fallback")
            
            # Final fallback: Use person bounding box
            if person_boxes:
                print("  ⚠ No specific clothing items detected, using person bounding box as fallback")
                print("  💡 Creating approximate regions: upper body (tshirt), lower body (jeans), feet (shoes)")
                detections = self._create_fallback_regions(person_boxes, image_path)
        
        return detections
    
    def _create_fallback_regions(self, person_boxes: List[Tuple[int, int, int, int]], 
                                image_path: str = None) -> Dict[str, List[Tuple[int, int, int, int]]]:
        """
        Create approximate clothing regions from person bounding boxes
        Improved to exclude head/neck and focus on actual clothing areas
        
        Args:
            person_boxes: List of person bounding boxes
            image_path: Path to image for validation
            
        Returns:
            Dictionary with approximate clothing regions
        """
        detections = {}
        
        # Get image dimensions to check if shoes are visible
        img_h = None
        if image_path:
            import cv2
            img = cv2.imread(image_path)
            if img is not None:
                img_h = img.shape[0]
        
        for person_box in person_boxes:
            x1, y1, x2, y2 = person_box
            width = x2 - x1
            height = y2 - y1
            
            # Improved regions - exclude head/neck area
            # Head typically takes ~15-20% of person height
            head_height = int(height * 0.18)
            
            # T-shirt area: Skip head, focus on torso (neck to waist)
            # Start below head, end at ~50% of person height (waist level)
            tshirt_y1 = y1 + head_height  # Start below head
            tshirt_y2 = y1 + int(height * 0.5)  # End at waist
            tshirt_x1 = x1 + int(width * 0.05)  # Narrower margins
            tshirt_x2 = x2 - int(width * 0.05)
            
            # Jeans area: Waist to ankles (exclude feet)
            jeans_y1 = y1 + int(height * 0.5)  # Start at waist
            jeans_y2 = y1 + int(height * 0.85)  # End before feet
            jeans_x1 = x1 + int(width * 0.05)
            jeans_x2 = x2 - int(width * 0.05)
            
            # Add t-shirt and jeans always
            if "tshirt" not in detections:
                detections["tshirt"] = []
            detections["tshirt"].append((tshirt_x1, tshirt_y1, tshirt_x2, tshirt_y2))
            
            if "jeans" not in detections:
                detections["jeans"] = []
            detections["jeans"].append((jeans_x1, jeans_y1, jeans_x2, jeans_y2))
            
            # Only create shoes if person box extends near bottom of image
            shoes_visible = False
            if img_h is not None:
                # Person box should extend to at least 85% of image height for shoes to be visible
                person_bottom_ratio = y2 / img_h
                shoes_visible = person_bottom_ratio > 0.85
            else:
                # If we can't check, assume shoes might be visible if person box is tall enough
                # (at least 60% of typical person height)
                shoes_visible = height > 200  # Rough heuristic
            
            # Only add shoes if they're likely visible
            if shoes_visible:
                shoes_y1 = y1 + int(height * 0.85)  # Start at 85% (feet area)
                shoes_y2 = y2
                shoes_x1 = x1 + int(width * 0.15)  # Narrower, centered
                shoes_x2 = x2 - int(width * 0.15)
                
                shoes_width = shoes_x2 - shoes_x1
                shoes_height = shoes_y2 - shoes_y1
                
                # Only add if shoes box is reasonable size (at least 40x30 pixels)
                if shoes_width >= 40 and shoes_height >= 30:
                    if "shoes" not in detections:
                        detections["shoes"] = []
                    detections["shoes"].append((shoes_x1, shoes_y1, shoes_x2, shoes_y2))
                    print(f"  Created fallback regions: tshirt({tshirt_x2-tshirt_x1}x{tshirt_y2-tshirt_y1}), "
                          f"jeans({jeans_x2-jeans_x1}x{jeans_y2-jeans_y1}), "
                          f"shoes({shoes_x2-shoes_x1}x{shoes_y2-shoes_y1})")
                else:
                    print(f"  Created fallback regions: tshirt({tshirt_x2-tshirt_x1}x{tshirt_y2-tshirt_y1}), "
                          f"jeans({jeans_x2-jeans_x1}x{jeans_y2-jeans_y1}), "
                          f"shoes(skipped - box too small: {shoes_width}x{shoes_height})")
            else:
                print(f"  Created fallback regions: tshirt({tshirt_x2-tshirt_x1}x{tshirt_y2-tshirt_y1}), "
                      f"jeans({jeans_x2-jeans_x1}x{jeans_y2-jeans_y1}), "
                      f"shoes(skipped - person doesn't extend to bottom of image)")
        
        return detections
    
    def _map_to_category(self, class_name: str) -> str:
        """
        Map YOLO class name to our clothing category
        
        Args:
            class_name: Detected class name from YOLO
            
        Returns:
            Category name or None
        """
        class_name_lower = class_name.lower()
        
        for category, keywords in self.clothing_classes.items():
            if any(keyword in class_name_lower for keyword in keywords):
                return category
        
        return None
    
    def visualize_detections(self, image_path: str, detections: Dict, output_path: str):
        """
        Visualize detected bounding boxes on image
        
        Args:
            image_path: Path to original image
            detections: Detection results from detect()
            output_path: Path to save visualized image
        """
        img = cv2.imread(image_path)
        
        colors = {
            "tshirt": (0, 255, 0),
            "jeans": (255, 0, 0),
            "shoes": (0, 0, 255),
            "watch": (255, 255, 0),
            "cap": (255, 0, 255),
            "bag": (0, 255, 255)
        }
        
        for category, boxes in detections.items():
            color = colors.get(category, (128, 128, 128))
            for x1, y1, x2, y2 in boxes:
                cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
                cv2.putText(img, category, (x1, y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        cv2.imwrite(output_path, img)
