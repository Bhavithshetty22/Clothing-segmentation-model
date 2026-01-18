"""Convert DeepFashion2 dataset to training format"""

import json
import cv2
import numpy as np
from pathlib import Path
from typing import Dict, List
import shutil
from tqdm import tqdm
from PIL import Image
import sys
import io

# Fix Windows console encoding issues
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

class DeepFashion2Converter:
    """Convert DeepFashion2 dataset to our training format"""
    
    def __init__(self, deepfashion2_dir: str, output_dir: str = "fashion_dataset"):
        """
        Initialize converter
        
        Args:
            deepfashion2_dir: Path to DeepFashion2 dataset root
            output_dir: Output directory for converted dataset
        """
        self.df2_dir = Path(deepfashion2_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Create directory structure
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "masks").mkdir(exist_ok=True)
        
        # DeepFashion2 structure (handles both GitHub and Kaggle formats)
        # Kaggle structure: deepfashion2_original_images/images and deepfashion2_original_images/annos
        # GitHub structure: images/ and annos/ at root
        
        # Check for Kaggle structure first
        kaggle_images = self.df2_dir / "deepfashion2_original_images" / "images"
        kaggle_annos = self.df2_dir / "deepfashion2_original_images" / "annos"
        
        if kaggle_images.exists() and kaggle_annos.exists():
            print("Detected Kaggle dataset structure")
            self.images_dir = kaggle_images
            self.annotations_dir = kaggle_annos
        else:
            # Try GitHub structure
            self.images_dir = self.df2_dir / "images"
            self.annotations_dir = self.df2_dir / "annos"
        
        # Debug: Print detected paths
        print(f"Images directory: {self.images_dir}")
        print(f"Annotations directory: {self.annotations_dir}")
        print(f"Images exists: {self.images_dir.exists()}")
        print(f"Annotations exists: {self.annotations_dir.exists()}")
        
        # Category mapping (DeepFashion2 has 13 categories)
        self.category_map = {
            "short_sleeved_shirt": "tshirt",
            "long_sleeved_shirt": "tshirt",
            "short_sleeved_outwear": "tshirt",
            "long_sleeved_outwear": "tshirt",
            "vest": "tshirt",
            "sling": "tshirt",
            "shorts": "jeans",
            "trousers": "jeans",
            "skirt": "jeans",
            "short_sleeved_dress": "tshirt",
            "long_sleeved_dress": "tshirt",
            "vest_dress": "tshirt",
            "sling_dress": "tshirt"
        }
    
    def convert_annotations(self, split: str = "train"):
        """
        Convert DeepFashion2 annotations to our format
        
        Args:
            split: 'train', 'val', or 'test'
        """
        print(f"\n{'='*60}")
        print(f"Converting DeepFashion2 {split} split...")
        print(f"{'='*60}\n")
        
        # Find annotation files for this split
        # DeepFashion2 uses naming like: train_001.json, val_001.json, etc.
        if split == "train":
            prefix = "train"
        elif split == "val":
            prefix = "validation"  # DeepFashion2 uses "validation"
        else:
            prefix = "test"
        
        # Find all annotation files
        # Check for Kaggle split-based structure first (train/annos/, validation/annos/, etc.)
        ann_files = []
        
        # Check for Kaggle split-based structure: deepfashion2_original_images/train/annos/
        kaggle_root = self.df2_dir / "deepfashion2_original_images"
        if kaggle_root.exists():
            split_annos = kaggle_root / prefix / "annos"
            split_images = kaggle_root / prefix / "image"  # Note: Kaggle uses "image" not "images"
            
            if split_annos.exists():
                ann_files = list(split_annos.glob("*.json"))
                if ann_files:
                    print(f"  Found {len(ann_files)} files in Kaggle split structure: {split_annos}")
                    # Update paths for this split
                    self.annotations_dir = split_annos
                    self.images_dir = split_images
        
        # If not found, try subdirectory structure (annos/train/, annos/validation/, etc.)
        if not ann_files and self.annotations_dir.exists():
            subdir = self.annotations_dir / prefix
            if subdir.exists():
                ann_files = list(subdir.glob("*.json"))
                if ann_files:
                    print(f"  Found {len(ann_files)} files in {subdir}")
            
            # If no subdirectory, try flat structure (GitHub)
            if not ann_files:
                ann_files = list(self.annotations_dir.glob(f"{prefix}_*.json"))
                if ann_files:
                    print(f"  Found {len(ann_files)} files in flat structure")
        
        # Last resort: search recursively
        if not ann_files:
            print(f"WARNING: Annotations directory not found: {self.annotations_dir}")
            print("Looking for alternative structure...")
            ann_files = list(self.df2_dir.glob(f"**/{prefix}_*.json"))
        
        if not ann_files:
            print(f"ERROR: No annotation files found for {split} split")
            print(f"Expected pattern: {prefix}_*.json in {self.annotations_dir}")
            return []
        
        print(f"Found {len(ann_files)} annotation files")
        
        annotations = []
        processed = 0
        skipped = 0
        
        for ann_file in tqdm(ann_files, desc=f"Processing {split}"):
            try:
                # Load annotation
                with open(ann_file, 'r') as f:
                    ann_data = json.load(f)
                
                # Get image filename - use annotation filename (they should match)
                # DeepFashion2 annotation files match image filenames
                img_filename = ann_file.stem + ".jpg"
                
                # Check for Kaggle split-based structure first
                img_path = None
                kaggle_root = self.df2_dir / "deepfashion2_original_images"
                split_images = None
                
                if kaggle_root.exists():
                    # Kaggle uses "image" not "images"
                    split_images = kaggle_root / prefix / "image"
                    if split_images.exists():
                        # Try annotation stem name first (most common case)
                        img_path = split_images / (ann_file.stem + ".jpg")
                        if not img_path.exists():
                            # Try the filename from annotation
                            img_path = split_images / img_filename
                            if not img_path.exists():
                                # Try different extensions
                                for ext in [".jpg", ".png", ".JPG", ".PNG", ".jpeg", ".JPEG"]:
                                    alt_path = split_images / (ann_file.stem + ext)
                                    if alt_path.exists():
                                        img_path = alt_path
                                        break
                                    # Also try with original filename
                                    if img_filename:
                                        alt_path = split_images / (Path(img_filename).stem + ext)
                                        if alt_path.exists():
                                            img_path = alt_path
                                            break
                
                # If not found, try subdirectory structure
                if img_path is None or not img_path.exists():
                    subdir = self.images_dir / prefix
                    if subdir.exists():
                        img_path = subdir / img_filename
                        if not img_path.exists():
                            img_path = subdir / (ann_file.stem + ".jpg")
                            if not img_path.exists():
                                for ext in [".jpg", ".png", ".JPG", ".PNG", ".jpeg", ".JPEG"]:
                                    alt_path = subdir / (ann_file.stem + ext)
                                    if alt_path.exists():
                                        img_path = alt_path
                                        break
                
                # If not in subdirectory, try flat structure
                if img_path is None or not img_path.exists():
                    img_path = self.images_dir / img_filename
                    if not img_path.exists():
                        img_path = self.images_dir / (ann_file.stem + ".jpg")
                        if not img_path.exists():
                            # Try with different extensions
                            for ext in [".jpg", ".png", ".JPG", ".PNG", ".jpeg", ".JPEG"]:
                                alt_path = self.images_dir / (ann_file.stem + ext)
                                if alt_path.exists():
                                    img_path = alt_path
                                    break
                
                # Debug: Show first few failures
                if not img_path or not img_path.exists():
                    if skipped < 3:
                        print(f"\nDEBUG: Image not found for {ann_file.name}")
                        print(f"  Annotation stem: {ann_file.stem}")
                        print(f"  Looking for image: {img_filename}")
                        if split_images and split_images.exists():
                            print(f"  Image directory: {split_images}")
                            print(f"  Tried path: {split_images / (ann_file.stem + '.jpg')}")
                            sample_files = list(split_images.glob("*"))[:3]
                            print(f"  Sample files in image dir: {[f.name for f in sample_files]}")
                        else:
                            print(f"  Image directory not found: {split_images}")
                    skipped += 1
                    continue
                
                # Create combined mask for all clothing items
                img = cv2.imread(str(img_path))
                if img is None:
                    if skipped < 3:
                        print(f"\nDEBUG: Could not read image {img_path}")
                        print(f"  Image exists: {img_path.exists()}")
                    skipped += 1
                    continue
                
                h, w = img.shape[:2]
                combined_mask = np.zeros((h, w), dtype=np.uint8)
                
                # DeepFashion2 uses item1, item2, etc. instead of item dict
                has_clothing = False
                item_keys = [k for k in ann_data.keys() if k.startswith("item")]
                
                if not item_keys:
                    if skipped < 3:
                        print(f"\nDEBUG: No items in annotation {ann_file.name}")
                    skipped += 1
                    continue
                
                for item_key in item_keys:
                    item_data = ann_data.get(item_key, {})
                    if not item_data:
                        continue
                    
                    # Get segmentation mask
                    segmentation = item_data.get("segmentation", [])
                    if not segmentation:
                        continue
                    
                    # Create mask from polygon
                    mask = self._polygon_to_mask(segmentation, h, w)
                    if mask is not None:
                        combined_mask[mask > 0] = 255
                        has_clothing = True
                
                if not has_clothing:
                    skipped += 1
                    continue
                
                # Save image and mask
                new_img_name = f"{split}_{ann_file.stem}.jpg"
                new_mask_name = f"{split}_{ann_file.stem}.png"
                
                new_img_path = self.output_dir / "images" / new_img_name
                new_mask_path = self.output_dir / "masks" / new_mask_name
                
                # Copy image
                shutil.copy2(img_path, new_img_path)
                
                # Save mask
                cv2.imwrite(str(new_mask_path), combined_mask)
                
                annotations.append({
                    "image": str(new_img_path),
                    "mask": str(new_mask_path),
                    "original_annotation": str(ann_file)
                })
                
                processed += 1
                
            except Exception as e:
                print(f"\nWARNING: Error processing {ann_file}: {e}")
                skipped += 1
                continue
        
        print(f"\nProcessed: {processed} images")
        print(f"  Skipped: {skipped} images")
        
        return annotations
    
    def _polygon_to_mask(self, segmentation: List, height: int, width: int) -> np.ndarray:
        """
        Convert polygon segmentation to binary mask
        
        Args:
            segmentation: List of polygon coordinates
            height: Image height
            width: Image width
            
        Returns:
            Binary mask
        """
        if not segmentation:
            return None
        
        mask = np.zeros((height, width), dtype=np.uint8)
        
        # Handle different segmentation formats
        if isinstance(segmentation, list):
            if len(segmentation) > 0:
                if isinstance(segmentation[0], list):
                    # List of polygons
                    for poly in segmentation:
                        if len(poly) >= 6:  # At least 3 points (x,y pairs)
                            pts = np.array(poly, dtype=np.int32).reshape(-1, 2)
                            cv2.fillPoly(mask, [pts], 255)
                elif isinstance(segmentation[0], (int, float)):
                    # Single polygon as flat list
                    if len(segmentation) >= 6:
                        pts = np.array(segmentation, dtype=np.int32).reshape(-1, 2)
                        cv2.fillPoly(mask, [pts], 255)
        
        return mask
    
    def create_splits(self, train_ratio: float = 0.7, val_ratio: float = 0.15):
        """
        Create train/val/test splits from converted data
        
        Args:
            train_ratio: Training set ratio
            val_ratio: Validation set ratio
        """
        # Get all converted images
        all_images = list((self.output_dir / "images").glob("*.jpg"))
        
        if not all_images:
            print("WARNING: No converted images found. Run convert_annotations first.")
            return
        
        # Split by prefix if already split, or create new splits
        train_imgs = [img for img in all_images if "train_" in img.name]
        val_imgs = [img for img in all_images if "val" in img.name or "validation" in img.name]
        test_imgs = [img for img in all_images if "test_" in img.name]
        
        # If not already split, create splits
        if not train_imgs and not val_imgs and not test_imgs:
            print("Creating train/val/test splits...")
            np.random.seed(42)
            np.random.shuffle(all_images)
            
            n_train = int(len(all_images) * train_ratio)
            n_val = int(len(all_images) * val_ratio)
            
            train_imgs = all_images[:n_train]
            val_imgs = all_images[n_train:n_train+n_val]
            test_imgs = all_images[n_train+n_val:]
        
        # Create annotation files
        splits = {
            "train": train_imgs,
            "val": val_imgs,
            "test": test_imgs
        }
        
        for split_name, imgs in splits.items():
            annotations = []
            for img_path in imgs:
                mask_path = self.output_dir / "masks" / f"{img_path.stem}.png"
                if mask_path.exists():
                    annotations.append({
                        "image": str(img_path),
                        "mask": str(mask_path)
                    })
            
            ann_file = self.output_dir / f"{split_name}_annotations.json"
            with open(ann_file, 'w') as f:
                json.dump(annotations, f, indent=2)
            
            print(f"Created {split_name} split: {len(annotations)} samples")
    
    def convert_all(self):
        """Convert all splits"""
        all_annotations = []
        
        # Convert each split
        for split in ["train", "val", "test"]:
            annotations = self.convert_annotations(split)
            all_annotations.extend(annotations)
        
        # Create split files
        self.create_splits()
        
        print(f"\n{'='*60}")
        print(f"Conversion complete!")
        print(f"Total images: {len(all_annotations)}")
        print(f"Output directory: {self.output_dir}")
        print(f"{'='*60}\n")


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Convert DeepFashion2 dataset to training format"
    )
    parser.add_argument(
        "--deepfashion2_dir",
        type=str,
        required=True,
        help="Path to DeepFashion2 dataset root directory"
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="fashion_dataset",
        help="Output directory for converted dataset"
    )
    parser.add_argument(
        "--split",
        type=str,
        choices=["train", "val", "test", "all"],
        default="all",
        help="Which split to convert (default: all)"
    )
    
    args = parser.parse_args()
    
    # Check if directory exists
    df2_path = Path(args.deepfashion2_dir)
    if not df2_path.exists():
        print(f"ERROR: DeepFashion2 directory not found: {df2_path}")
        print("\nExpected structure:")
        print("  deepfashion2_dir/")
        print("    +-- images/")
        print("    |   +-- train_001.jpg")
        print("    |   +-- validation_001.jpg")
        print("    |   +-- ...")
        print("    +-- annos/")
        print("        +-- train_001.json")
        print("        +-- validation_001.json")
        print("        +-- ...")
        return
    
    converter = DeepFashion2Converter(args.deepfashion2_dir, args.output_dir)
    
    if args.split == "all":
        converter.convert_all()
    else:
        converter.convert_annotations(args.split)
        converter.create_splits()


if __name__ == "__main__":
    main()