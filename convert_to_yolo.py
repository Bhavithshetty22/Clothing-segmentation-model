"""Convert DeepFashion2 dataset to YOLO format for detection training"""

import json
import cv2
import numpy as np
from pathlib import Path
import shutil
from typing import Dict, List, Tuple
import argparse

class DeepFashion2ToYOLO:
    """Convert DeepFashion2 annotations to YOLO format"""
    
    def __init__(self, deepfashion2_dir: str, output_dir: str = "yolo_dataset"):
        self.df2_dir = Path(deepfashion2_dir)
        self.output_dir = Path(output_dir)
        
        # Create YOLO directory structure
        self.output_dir.mkdir(exist_ok=True)
        (self.output_dir / "images" / "train").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "images" / "val").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "images" / "test").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "labels" / "train").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "labels" / "val").mkdir(parents=True, exist_ok=True)
        (self.output_dir / "labels" / "test").mkdir(parents=True, exist_ok=True)
        
        # Clothing category mapping to YOLO classes
        # YOLO format: class_id center_x center_y width height (all normalized 0-1)
        self.category_map = {
            "short_sleeved_shirt": 0,  # tshirt
            "long_sleeved_shirt": 0,   # tshirt
            "short_sleeved_outwear": 0, # tshirt
            "long_sleeved_outwear": 0,  # tshirt
            "vest": 0,                  # tshirt
            "sling": 0,                 # tshirt
            "short_sleeved_dress": 0,   # tshirt
            "long_sleeved_dress": 0,    # tshirt
            "vest_dress": 0,            # tshirt
            "sling_dress": 0,           # tshirt
            "trousers": 1,              # jeans
            "shorts": 1,                # jeans
            "skirt": 1,                 # jeans
        }
        
        # Class names for YOLO
        self.class_names = ["tshirt", "jeans"]
        self.num_classes = len(self.class_names)
        
        # Detect dataset structure
        self._detect_structure()
    
    def _detect_structure(self):
        """Detect DeepFashion2 dataset structure"""
        # Check for Kaggle structure
        kaggle_train = self.df2_dir / "deepfashion2_original_images" / "train"
        kaggle_val = self.df2_dir / "deepfashion2_original_images" / "validation"
        kaggle_test = self.df2_dir / "deepfashion2_original_images" / "test"
        
        if kaggle_train.exists():
            self.train_annos_dir = kaggle_train / "annos"
            self.train_images_dir = kaggle_train / "image"
            self.val_annos_dir = kaggle_val / "annos"
            self.val_images_dir = kaggle_val / "image"
            self.test_annos_dir = kaggle_test / "annos"
            self.test_images_dir = kaggle_test / "image"
            self.structure = "kaggle"
        else:
            # GitHub structure
            self.train_annos_dir = self.df2_dir / "annos" / "train"
            self.train_images_dir = self.df2_dir / "images" / "train"
            self.val_annos_dir = self.df2_dir / "annos" / "validation"
            self.val_images_dir = self.df2_dir / "images" / "validation"
            self.test_annos_dir = self.df2_dir / "annos" / "test"
            self.test_images_dir = self.df2_dir / "images" / "test"
            self.structure = "github"
    
    def _polygon_to_bbox(self, segmentation: List, img_w: int, img_h: int) -> Tuple[int, int, int, int]:
        """Convert polygon to bounding box"""
        if not segmentation or len(segmentation) < 4:
            return None
        
        # Flatten polygon points
        points = np.array(segmentation).reshape(-1, 2)
        
        x_min = int(np.min(points[:, 0]))
        y_min = int(np.min(points[:, 1]))
        x_max = int(np.max(points[:, 0]))
        y_max = int(np.max(points[:, 1]))
        
        # Clamp to image bounds
        x_min = max(0, min(x_min, img_w - 1))
        y_min = max(0, min(y_min, img_h - 1))
        x_max = max(0, min(x_max, img_w - 1))
        y_max = max(0, min(y_max, img_h - 1))
        
        return (x_min, y_min, x_max, y_max)
    
    def _bbox_to_yolo(self, bbox: Tuple[int, int, int, int], img_w: int, img_h: int) -> Tuple[float, float, float, float]:
        """Convert bounding box to YOLO format (normalized center_x, center_y, width, height)"""
        x_min, y_min, x_max, y_max = bbox
        
        # Calculate center and dimensions
        center_x = (x_min + x_max) / 2.0 / img_w
        center_y = (y_min + y_max) / 2.0 / img_h
        width = (x_max - x_min) / img_w
        height = (y_max - y_min) / img_h
        
        # Normalize and clamp
        center_x = max(0.0, min(1.0, center_x))
        center_y = max(0.0, min(1.0, center_y))
        width = max(0.0, min(1.0, width))
        height = max(0.0, min(1.0, height))
        
        return (center_x, center_y, width, height)
    
    def convert_split(self, split: str = "train", max_samples: int = None):
        """Convert a split (train/val/test) to YOLO format"""
        print(f"\n{'='*60}")
        print(f"Converting {split} split to YOLO format...")
        print(f"{'='*60}")
        
        # Get directories
        if split == "train":
            annos_dir = self.train_annos_dir
            images_dir = self.train_images_dir
        elif split == "val":
            annos_dir = self.val_annos_dir
            images_dir = self.val_images_dir
        else:
            annos_dir = self.test_annos_dir
            images_dir = self.test_images_dir
        
        if not annos_dir.exists():
            print(f"⚠ Annotations directory not found: {annos_dir}")
            return
        
        # Get all annotation files
        anno_files = list(annos_dir.glob("*.json"))
        if max_samples:
            anno_files = anno_files[:max_samples]
        
        print(f"Found {len(anno_files)} annotation files")
        
        processed = 0
        skipped = 0
        stats = {0: 0, 1: 0}  # Count per class
        
        for anno_file in anno_files:
            try:
                # Load annotation
                with open(anno_file, 'r', encoding='utf-8') as f:
                    ann_data = json.load(f)
                
                # Find image file
                img_stem = anno_file.stem
                img_path = None
                
                # Try different extensions and paths
                for ext in ['.jpg', '.JPG', '.jpeg', '.JPEG']:
                    if self.structure == "kaggle":
                        # Kaggle structure: image/ subdirectory
                        potential_path = images_dir / f"{img_stem}{ext}"
                    else:
                        potential_path = images_dir / f"{img_stem}{ext}"
                    
                    if potential_path.exists():
                        img_path = potential_path
                        break
                
                if not img_path or not img_path.exists():
                    skipped += 1
                    continue
                
                # Load image to get dimensions
                img = cv2.imread(str(img_path))
                if img is None:
                    skipped += 1
                    continue
                
                img_h, img_w = img.shape[:2]
                
                # Process items
                yolo_labels = []
                item_keys = [k for k in ann_data.keys() if k.startswith("item")]
                
                for item_key in item_keys:
                    item_data = ann_data.get(item_key, {})
                    if not item_data:
                        continue
                    
                    # Get category
                    category_name = item_data.get("category_name", "")
                    if not category_name:
                        continue
                    
                    # Map to YOLO class
                    class_id = self.category_map.get(category_name)
                    if class_id is None:
                        continue  # Skip unmapped categories
                    
                    # Get segmentation
                    segmentation = item_data.get("segmentation", [])
                    if not segmentation:
                        continue
                    
                    # Convert to bounding box
                    bbox = self._polygon_to_bbox(segmentation, img_w, img_h)
                    if not bbox:
                        continue
                    
                    # Convert to YOLO format
                    center_x, center_y, width, height = self._bbox_to_yolo(bbox, img_w, img_h)
                    
                    # Skip if too small
                    if width < 0.01 or height < 0.01:
                        continue
                    
                    yolo_labels.append(f"{class_id} {center_x:.6f} {center_y:.6f} {width:.6f} {height:.6f}")
                    stats[class_id] += 1
                
                # Skip if no valid labels
                if not yolo_labels:
                    skipped += 1
                    continue
                
                # Copy image
                output_img_path = self.output_dir / "images" / split / img_path.name
                shutil.copy2(img_path, output_img_path)
                
                # Save YOLO label file
                label_path = self.output_dir / "labels" / split / f"{img_stem}.txt"
                with open(label_path, 'w') as f:
                    f.write('\n'.join(yolo_labels))
                
                processed += 1
                
                if processed % 1000 == 0:
                    print(f"  Processed: {processed}, Skipped: {skipped}")
            
            except Exception as e:
                skipped += 1
                if skipped < 5:
                    print(f"  Error processing {anno_file.name}: {e}")
                continue
        
        print(f"\n✓ Conversion complete!")
        print(f"  Processed: {processed} images")
        print(f"  Skipped: {skipped} images")
        print(f"  Class distribution:")
        for class_id, count in stats.items():
            print(f"    {self.class_names[class_id]}: {count} detections")
    
    def create_dataset_yaml(self):
        """Create YOLO dataset.yaml file"""
        yaml_content = f"""# YOLO Dataset Configuration
# Generated from DeepFashion2

path: {self.output_dir.absolute()}  # dataset root dir
train: images/train  # train images (relative to 'path')
val: images/val  # val images (relative to 'path')
test: images/test  # test images (optional, relative to 'path')

# Classes
names:
  0: tshirt
  1: jeans

nc: {self.num_classes}  # number of classes
"""
        
        yaml_path = self.output_dir / "dataset.yaml"
        with open(yaml_path, 'w') as f:
            f.write(yaml_content)
        
        print(f"\n✓ Created dataset.yaml at {yaml_path}")
        return yaml_path


def main():
    parser = argparse.ArgumentParser(description="Convert DeepFashion2 to YOLO format")
    parser.add_argument("--deepfashion2_dir", type=str, required=True,
                       help="Path to DeepFashion2 dataset directory")
    parser.add_argument("--output_dir", type=str, default="yolo_dataset",
                       help="Output directory for YOLO dataset")
    parser.add_argument("--splits", type=str, nargs="+", default=["train", "val"],
                       choices=["train", "val", "test", "all"],
                       help="Which splits to convert")
    parser.add_argument("--max_samples", type=int, default=None,
                       help="Maximum samples per split (for testing)")
    
    args = parser.parse_args()
    
    # Handle "all" split
    if "all" in args.splits:
        splits = ["train", "val", "test"]
    else:
        splits = args.splits
    
    # Create converter
    converter = DeepFashion2ToYOLO(args.deepfashion2_dir, args.output_dir)
    
    # Convert splits
    for split in splits:
        converter.convert_split(split, max_samples=args.max_samples)
    
    # Create dataset.yaml
    converter.create_dataset_yaml()
    
    print(f"\n{'='*60}")
    print("✓ YOLO dataset conversion complete!")
    print(f"Dataset location: {args.output_dir}")
    print(f"Dataset config: {args.output_dir}/dataset.yaml")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
