"""Script to prepare fashion segmentation dataset from various sources"""

import json
import cv2
import numpy as np
from pathlib import Path
from typing import Dict, List
import shutil
from tqdm import tqdm

class DatasetPreparer:
    """Prepare fashion segmentation datasets"""
    
    def __init__(self, output_dir: str = "fashion_dataset"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Create directory structure
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "masks").mkdir(exist_ok=True)
        (self.output_dir / "train").mkdir(exist_ok=True)
        (self.output_dir / "val").mkdir(exist_ok=True)
        (self.output_dir / "test").mkdir(exist_ok=True)
    
    def prepare_from_deepfashion(self, deepfashion_dir: str):
        """
        Prepare dataset from DeepFashion dataset
        
        DeepFashion structure:
        - images/
        - annotations/ (with segmentation masks)
        """
        deepfashion_path = Path(deepfashion_dir)
        
        if not deepfashion_path.exists():
            print(f"⚠ DeepFashion directory not found: {deepfashion_dir}")
            print("Download from: http://mmlab.ie.cuhk.edu.hk/projects/DeepFashion.html")
            return
        
        print("Preparing DeepFashion dataset...")
        # Implementation would depend on DeepFashion structure
        # This is a placeholder
    
    def prepare_from_custom(self, images_dir: str, masks_dir: str, 
                           train_ratio: float = 0.7, val_ratio: float = 0.15):
        """
        Prepare dataset from custom images and masks
        
        Args:
            images_dir: Directory with images
            masks_dir: Directory with corresponding masks
            train_ratio: Ratio for training set
            val_ratio: Ratio for validation set
        """
        images_path = Path(images_dir)
        masks_path = Path(masks_dir)
        
        if not images_path.exists() or not masks_path.exists():
            print(f"⚠ Directories not found")
            return
        
        # Find matching pairs
        image_files = list(images_path.glob("*.jpg")) + list(images_path.glob("*.png"))
        pairs = []
        
        for img_file in image_files:
            mask_file = masks_path / f"{img_file.stem}.png"
            if mask_file.exists():
                pairs.append((img_file, mask_file))
        
        print(f"Found {len(pairs)} image-mask pairs")
        
        # Split dataset
        np.random.seed(42)
        np.random.shuffle(pairs)
        
        n_train = int(len(pairs) * train_ratio)
        n_val = int(len(pairs) * val_ratio)
        
        train_pairs = pairs[:n_train]
        val_pairs = pairs[n_train:n_train+n_val]
        test_pairs = pairs[n_train+n_val:]
        
        # Copy files
        splits = {
            "train": train_pairs,
            "val": val_pairs,
            "test": test_pairs
        }
        
        annotations = {"train": [], "val": [], "test": []}
        
        for split_name, split_pairs in splits.items():
            print(f"\nProcessing {split_name} split ({len(split_pairs)} samples)...")
            
            for img_file, mask_file in tqdm(split_pairs):
                # Copy to output directory
                new_img_name = f"{split_name}_{img_file.stem}{img_file.suffix}"
                new_mask_name = f"{split_name}_{mask_file.stem}.png"
                
                new_img_path = self.output_dir / "images" / new_img_name
                new_mask_path = self.output_dir / "masks" / new_mask_name
                
                shutil.copy2(img_file, new_img_path)
                shutil.copy2(mask_file, new_mask_path)
                
                annotations[split_name].append({
                    "image": str(new_img_path),
                    "mask": str(new_mask_path)
                })
        
        # Save annotations
        for split_name in ["train", "val", "test"]:
            ann_file = self.output_dir / f"{split_name}_annotations.json"
            with open(ann_file, 'w') as f:
                json.dump(annotations[split_name], f, indent=2)
        
        print(f"\n✓ Dataset prepared in {self.output_dir}")
        print(f"  Train: {len(train_pairs)} samples")
        print(f"  Val: {len(val_pairs)} samples")
        print(f"  Test: {len(test_pairs)} samples")
    
    def create_synthetic_masks(self, images_dir: str, output_masks_dir: str):
        """
        Create synthetic masks using SAM or other methods
        Useful for bootstrapping dataset
        """
        from segmentation import ClothingSegmenter
        from detection import ClothingDetector
        
        images_path = Path(images_dir)
        output_path = Path(output_masks_dir)
        output_path.mkdir(exist_ok=True)
        
        detector = ClothingDetector()
        
        try:
            segmenter = ClothingSegmenter()
        except:
            print("⚠ SAM not available, cannot create synthetic masks")
            return
        
        image_files = list(images_path.glob("*.jpg")) + list(images_path.glob("*.png"))
        
        print(f"Creating synthetic masks for {len(image_files)} images...")
        
        for img_file in tqdm(image_files):
            # Detect clothing
            detections = detector.detect(str(img_file))
            
            # Create combined mask
            img = cv2.imread(str(img_file))
            combined_mask = np.zeros((img.shape[0], img.shape[1]), dtype=np.uint8)
            
            for category, boxes in detections.items():
                for bbox in boxes:
                    mask = segmenter.segment_from_bbox(str(img_file), bbox, category)
                    combined_mask[mask > 0] = 255
            
            # Save mask
            mask_file = output_path / f"{img_file.stem}.png"
            cv2.imwrite(str(mask_file), combined_mask)


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Prepare fashion segmentation dataset")
    parser.add_argument("--mode", type=str, required=True,
                       choices=["custom", "synthetic"],
                       help="Preparation mode")
    parser.add_argument("--images_dir", type=str,
                       help="Directory with images")
    parser.add_argument("--masks_dir", type=str,
                       help="Directory with masks (for custom mode)")
    parser.add_argument("--output_dir", type=str, default="fashion_dataset",
                       help="Output directory")
    parser.add_argument("--train_ratio", type=float, default=0.7,
                       help="Training set ratio")
    parser.add_argument("--val_ratio", type=float, default=0.15,
                       help="Validation set ratio")
    
    args = parser.parse_args()
    
    preparer = DatasetPreparer(args.output_dir)
    
    if args.mode == "custom":
        if not args.images_dir or not args.masks_dir:
            print("❌ --images_dir and --masks_dir required for custom mode")
            return
        preparer.prepare_from_custom(
            args.images_dir, args.masks_dir,
            args.train_ratio, args.val_ratio
        )
    
    elif args.mode == "synthetic":
        if not args.images_dir:
            print("❌ --images_dir required for synthetic mode")
            return
        output_masks = Path(args.output_dir) / "masks"
        preparer.create_synthetic_masks(args.images_dir, str(output_masks))
        # Then prepare from custom
        preparer.prepare_from_custom(
            args.images_dir, str(output_masks),
            args.train_ratio, args.val_ratio
        )


if __name__ == "__main__":
    main()
