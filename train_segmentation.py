"""Training script for fashion clothing segmentation model"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms as transforms
from PIL import Image
import cv2
import numpy as np
import json
from pathlib import Path
from typing import Dict, List, Tuple
import albumentations as A
from albumentations.pytorch import ToTensorV2
from tqdm import tqdm
import config

# Try importing segmentation models
try:
    from segment_anything import sam_model_registry, SamPredictor
    SAM_AVAILABLE = True
except ImportError:
    SAM_AVAILABLE = False
    print("⚠ SAM not available, will use DeepLabV3+ instead")

try:
    import torchvision.models.segmentation as segmentation_models
    DEEPLAB_AVAILABLE = True
except ImportError:
    DEEPLAB_AVAILABLE = False


class FashionSegmentationDataset(Dataset):
    """Dataset for fashion clothing segmentation"""
    
    def __init__(self, data_dir: str, split: str = "train", transform=None, max_samples: int = None):
        """
        Args:
            data_dir: Directory containing dataset
            split: 'train', 'val', or 'test'
            transform: Albumentations transform
            max_samples: Maximum number of samples to use (None for all)
        """
        self.data_dir = Path(data_dir)
        self.split = split
        self.transform = transform
        
        # Load annotations
        annotations_file = self.data_dir / f"{split}_annotations.json"
        if annotations_file.exists():
            with open(annotations_file, 'r') as f:
                self.annotations = json.load(f)
        else:
            # Create from directory structure if no annotations file
            self.annotations = self._load_from_directory()
        
        # Limit dataset size if specified
        if max_samples is not None and len(self.annotations) > max_samples:
            self.annotations = self.annotations[:max_samples]
        
        print(f"Loaded {len(self.annotations)} samples for {split} split")
    
    def _load_from_directory(self) -> List[Dict]:
        """Load dataset from directory structure"""
        annotations = []
        
        # Expected structure:
        # data_dir/
        #   images/
        #     *.jpg
        #   masks/
        #     *.png (grayscale masks with class IDs)
        
        images_dir = self.data_dir / "images"
        masks_dir = self.data_dir / "masks"
        
        if not images_dir.exists() or not masks_dir.exists():
            return []
        
        for img_path in images_dir.glob("*.jpg"):
            mask_path = masks_dir / f"{img_path.stem}.png"
            if mask_path.exists():
                annotations.append({
                    "image": str(img_path),
                    "mask": str(mask_path)
                })
        
        return annotations
    
    def __len__(self):
        return len(self.annotations)
    
    def __getitem__(self, idx):
        ann = self.annotations[idx]
        
        # Load image
        image = cv2.imread(ann["image"])
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Load mask
        mask = cv2.imread(ann["mask"], cv2.IMREAD_GRAYSCALE)
        
        # Apply transforms
        if self.transform:
            transformed = self.transform(image=image, mask=mask)
            image = transformed["image"]
            mask = transformed["mask"]
        
        # Convert mask to class indices (0=background, 1=tshirt, 2=jeans, 3=shoes, etc.)
        # Assuming mask values: 0=bg, 255=clothing (or use multi-class)
        mask = (mask > 127).long()  # Binary for now, can extend to multi-class
        
        return image, mask


class SegmentationTrainer:
    """Trainer for clothing segmentation models"""
    
    def __init__(self, model_type: str = "deeplabv3", num_classes: int = 2, 
                 device: str = "auto"):
        """
        Initialize trainer
        
        Args:
            model_type: 'deeplabv3', 'sam', or 'unet'
            num_classes: Number of classes (2 for binary, more for multi-class)
            device: 'cuda', 'cpu', or 'auto'
        """
        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        
        self.device = device
        self.model_type = model_type
        self.num_classes = num_classes
        
        # Initialize model
        self.model = self._create_model(model_type, num_classes)
        self.model.to(device)
        
        # Loss function
        self.criterion = nn.CrossEntropyLoss()
        
        # Optimizer
        self.optimizer = optim.AdamW(self.model.parameters(), lr=1e-4, weight_decay=1e-4)
        
        # Learning rate scheduler
        self.scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer, mode='min', factor=0.5, patience=5
        )
    
    def _create_model(self, model_type: str, num_classes: int):
        """Create segmentation model"""
        if model_type == "deeplabv3":
            if not DEEPLAB_AVAILABLE:
                raise ImportError("torchvision not available for DeepLabV3")
            
            model = segmentation_models.deeplabv3_resnet50(
                pretrained=True,
                num_classes=21  # Will modify last layer
            )
            # Replace classifier for our number of classes
            model.classifier[4] = nn.Conv2d(256, num_classes, kernel_size=1)
            return model
        
        elif model_type == "sam":
            if not SAM_AVAILABLE:
                raise ImportError("SAM not available")
            
            # Fine-tune SAM (more complex, requires custom implementation)
            # For now, we'll use DeepLabV3 as it's easier to fine-tune
            print("⚠ SAM fine-tuning not fully implemented, using DeepLabV3")
            return self._create_model("deeplabv3", num_classes)
        
        elif model_type == "unet":
            # Simple U-Net implementation
            from torchvision.models import resnet34
            backbone = resnet34(pretrained=True)
            # Create U-Net with ResNet backbone
            # (Simplified - would need full U-Net implementation)
            print("⚠ U-Net not fully implemented, using DeepLabV3")
            return self._create_model("deeplabv3", num_classes)
        
        else:
            raise ValueError(f"Unknown model type: {model_type}")
    
    def train_epoch(self, train_loader: DataLoader, epoch: int):
        """Train for one epoch"""
        self.model.train()
        total_loss = 0.0
        num_batches = 0
        
        pbar = tqdm(train_loader, desc=f"Epoch {epoch}")
        for images, masks in pbar:
            images = images.to(self.device)
            masks = masks.to(self.device)
            
            # Forward pass
            self.optimizer.zero_grad()
            outputs = self.model(images)['out']
            
            # Resize output to match mask size
            if outputs.shape[2:] != masks.shape[1:]:
                outputs = nn.functional.interpolate(
                    outputs, size=masks.shape[1:], mode='bilinear', align_corners=False
                )
            
            # Calculate loss
            loss = self.criterion(outputs, masks)
            
            # Backward pass
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
            num_batches += 1
            pbar.set_postfix({'loss': loss.item()})
        
        avg_loss = total_loss / num_batches
        return avg_loss
    
    def validate(self, val_loader: DataLoader):
        """Validate model"""
        self.model.eval()
        total_loss = 0.0
        num_batches = 0
        total_iou = 0.0
        
        with torch.no_grad():
            for images, masks in tqdm(val_loader, desc="Validating"):
                images = images.to(self.device)
                masks = masks.to(self.device)
                
                outputs = self.model(images)['out']
                
                # Resize output
                if outputs.shape[2:] != masks.shape[1:]:
                    outputs = nn.functional.interpolate(
                        outputs, size=masks.shape[1:], mode='bilinear', align_corners=False
                    )
                
                loss = self.criterion(outputs, masks)
                total_loss += loss.item()
                
                # Calculate IoU
                pred_masks = torch.argmax(outputs, dim=1)
                iou = self._calculate_iou(pred_masks, masks)
                total_iou += iou
                num_batches += 1
        
        avg_loss = total_loss / num_batches
        avg_iou = total_iou / num_batches
        return avg_loss, avg_iou
    
    def _calculate_iou(self, pred: torch.Tensor, target: torch.Tensor) -> float:
        """Calculate Intersection over Union"""
        intersection = (pred & target).float().sum()
        union = (pred | target).float().sum()
        iou = (intersection / (union + 1e-6)).item()
        return iou
    
    def train(self, train_loader: DataLoader, val_loader: DataLoader, 
              num_epochs: int = 50, save_dir: str = "models",
              early_stopping_patience: int = 10):
        """Full training loop with early stopping"""
        save_dir = Path(save_dir)
        save_dir.mkdir(exist_ok=True)
        
        best_iou = 0.0
        best_val_loss = float('inf')
        train_losses = []
        val_losses = []
        val_ious = []
        epochs_without_improvement = 0
        
        print(f"\n{'='*60}")
        print(f"Training {self.model_type} for up to {num_epochs} epochs")
        print(f"Early stopping patience: {early_stopping_patience} epochs")
        print(f"Device: {self.device}")
        print(f"Classes: {self.num_classes}")
        print(f"{'='*60}\n")
        
        for epoch in range(1, num_epochs + 1):
            # Train
            train_loss = self.train_epoch(train_loader, epoch)
            train_losses.append(train_loss)
            
            # Validate
            val_loss, val_iou = self.validate(val_loader)
            val_losses.append(val_loss)
            val_ious.append(val_iou)
            
            # Update learning rate
            self.scheduler.step(val_loss)
            
            print(f"Epoch {epoch}/{num_epochs}:")
            print(f"  Train Loss: {train_loss:.4f}")
            print(f"  Val Loss: {val_loss:.4f}, Val IoU: {val_iou:.4f}")
            
            # Check for improvement
            improved = False
            if val_iou > best_iou:
                best_iou = val_iou
                improved = True
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                improved = True
            
            if improved:
                epochs_without_improvement = 0
                model_path = save_dir / f"fashion_segmentation_best_{self.model_type}.pth"
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': self.model.state_dict(),
                    'optimizer_state_dict': self.optimizer.state_dict(),
                    'val_iou': val_iou,
                    'model_type': self.model_type,
                    'num_classes': self.num_classes
                }, model_path)
                print(f"  ✓ Saved best model (IoU: {best_iou:.4f})")
            else:
                epochs_without_improvement += 1
                print(f"  No improvement ({epochs_without_improvement}/{early_stopping_patience})")
            
            # Early stopping
            if epochs_without_improvement >= early_stopping_patience:
                print(f"\n{'='*60}")
                print(f"Early stopping triggered after {epoch} epochs")
                print(f"No improvement for {early_stopping_patience} epochs")
                print(f"Best IoU: {best_iou:.4f}")
                print(f"{'='*60}")
                break
            
            # Save checkpoint every 10 epochs
            if epoch % 10 == 0:
                checkpoint_path = save_dir / f"checkpoint_epoch_{epoch}.pth"
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': self.model.state_dict(),
                    'optimizer_state_dict': self.optimizer.state_dict(),
                    'train_losses': train_losses,
                    'val_losses': val_losses,
                    'val_ious': val_ious
                }, checkpoint_path)
        
        print(f"\n{'='*60}")
        print(f"Training complete! Best IoU: {best_iou:.4f}")
        print(f"{'='*60}\n")


def create_data_transforms():
    """Create data augmentation transforms"""
    train_transform = A.Compose([
        A.Resize(512, 512),
        A.HorizontalFlip(p=0.5),
        A.RandomBrightnessContrast(p=0.2),
        A.RandomGamma(p=0.2),
        A.ShiftScaleRotate(shift_limit=0.1, scale_limit=0.1, rotate_limit=15, p=0.5),
        A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ToTensorV2()
    ])
    
    val_transform = A.Compose([
        A.Resize(512, 512),
        A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ToTensorV2()
    ])
    
    return train_transform, val_transform


def main():
    """Main training function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Train fashion segmentation model")
    parser.add_argument("--data_dir", type=str, required=True,
                       help="Path to dataset directory")
    parser.add_argument("--model_type", type=str, default="deeplabv3",
                       choices=["deeplabv3", "sam", "unet"],
                       help="Model architecture")
    parser.add_argument("--num_classes", type=int, default=2,
                       help="Number of classes (2 for binary, more for multi-class)")
    parser.add_argument("--batch_size", type=int, default=8,
                       help="Batch size")
    parser.add_argument("--num_epochs", type=int, default=50,
                       help="Number of training epochs")
    parser.add_argument("--num_workers", type=int, default=4,
                       help="Number of data loading workers")
    parser.add_argument("--save_dir", type=str, default="models",
                       help="Directory to save models")
    parser.add_argument("--max_samples", type=int, default=None,
                       help="Maximum number of training samples per epoch (None for all)")
    parser.add_argument("--early_stopping_patience", type=int, default=10,
                       help="Number of epochs without improvement before early stopping")
    
    args = parser.parse_args()
    
    # Create transforms
    train_transform, val_transform = create_data_transforms()
    
    # Create datasets
    train_dataset = FashionSegmentationDataset(
        args.data_dir, split="train", transform=train_transform,
        max_samples=args.max_samples
    )
    val_dataset = FashionSegmentationDataset(
        args.data_dir, split="val", transform=val_transform,
        max_samples=args.max_samples // 6 if args.max_samples else None  # ~1/6 for validation
    )
    
    # Create data loaders
    # Reduced memory usage: pin_memory=False, fewer workers
    train_loader = DataLoader(
        train_dataset, batch_size=args.batch_size, shuffle=True,
        num_workers=min(args.num_workers, 2), pin_memory=False  # Reduced for memory
    )
    val_loader = DataLoader(
        val_dataset, batch_size=args.batch_size, shuffle=False,
        num_workers=min(args.num_workers, 2), pin_memory=False  # Reduced for memory
    )
    
    # Create trainer
    trainer = SegmentationTrainer(
        model_type=args.model_type,
        num_classes=args.num_classes
    )
    
    # Train
    trainer.train(train_loader, val_loader, num_epochs=args.num_epochs, 
                  save_dir=args.save_dir, 
                  early_stopping_patience=args.early_stopping_patience)


if __name__ == "__main__":
    main()
