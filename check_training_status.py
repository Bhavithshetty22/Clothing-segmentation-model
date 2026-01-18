# -*- coding: utf-8 -*-
"""Check training status and provide recommendations"""

import torch
from pathlib import Path
import json
import sys

# Fix Windows encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

def check_model_status(model_path: str = "models/fashion_segmentation_best_deeplabv3.pth"):
    """Check the saved model's training metrics"""
    model_path = Path(model_path)
    
    if not model_path.exists():
        print(f"❌ Model not found at {model_path}")
        return
    
    print(f"\n{'='*60}")
    print(f"Checking model: {model_path.name}")
    print(f"{'='*60}\n")
    
    try:
        checkpoint = torch.load(model_path, map_location='cpu')
        
        # Get metrics
        epoch = checkpoint.get('epoch', 'Unknown')
        val_iou = checkpoint.get('val_iou', 0.0)
        model_type = checkpoint.get('model_type', 'Unknown')
        num_classes = checkpoint.get('num_classes', 2)
        
        print(f"📊 Model Metrics:")
        print(f"  Epoch: {epoch}")
        print(f"  Validation IoU: {val_iou:.4f} ({val_iou*100:.2f}%)")
        print(f"  Model Type: {model_type}")
        print(f"  Classes: {num_classes}")
        
        # Check for training history
        if 'train_losses' in checkpoint:
            train_losses = checkpoint.get('train_losses', [])
            val_losses = checkpoint.get('val_losses', [])
            val_ious = checkpoint.get('val_ious', [])
            
            if len(val_ious) > 0:
                print(f"\n📈 Training History:")
                print(f"  Total epochs trained: {len(val_ious)}")
                print(f"  Best IoU: {max(val_ious):.4f} ({max(val_ious)*100:.2f}%)")
                print(f"  Final IoU: {val_ious[-1]:.4f} ({val_ious[-1]*100:.2f}%)")
                
                # Check if still improving
                if len(val_ious) >= 5:
                    recent_avg = sum(val_ious[-5:]) / 5
                    earlier_avg = sum(val_ious[-10:-5]) / 5 if len(val_ious) >= 10 else recent_avg
                    improvement = recent_avg - earlier_avg
                    
                    print(f"\n📉 Recent Trends:")
                    print(f"  Last 5 epochs avg IoU: {recent_avg:.4f}")
                    if len(val_ious) >= 10:
                        print(f"  Previous 5 epochs avg IoU: {earlier_avg:.4f}")
                        print(f"  Improvement: {improvement:+.4f} ({improvement*100:+.2f}%)")
        
        # Provide recommendations
        print(f"\n💡 Recommendations:")
        
        if val_iou < 0.5:
            print(f"  ⚠ IoU is below 50% - Model needs more training")
            print(f"     - Train for 20-30 more epochs")
            print(f"     - Consider using more training data")
            print(f"     - Check if data quality is good")
        elif val_iou < 0.7:
            print(f"  ✓ IoU is decent (50-70%) - Model is learning")
            print(f"     - Train for 10-20 more epochs if validation still improving")
            print(f"     - Monitor for overfitting")
        elif val_iou < 0.85:
            print(f"  ✓✓ IoU is good (70-85%) - Model is performing well")
            print(f"     - Train 5-10 more epochs if validation still improving")
            print(f"     - Consider this sufficient for production")
        else:
            print(f"  ✓✓✓ IoU is excellent (>85%) - Model is production-ready!")
            print(f"     - No need for more training unless validation still improving")
            print(f"     - Focus on inference optimization")
        
        # Check for overfitting
        if 'train_losses' in checkpoint and 'val_losses' in checkpoint:
            train_loss = checkpoint['train_losses'][-1] if checkpoint['train_losses'] else 0
            val_loss = checkpoint['val_losses'][-1] if checkpoint['val_losses'] else 0
            
            if val_loss > train_loss * 1.5:
                print(f"\n  ⚠ Warning: Possible overfitting detected!")
                print(f"     Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")
                print(f"     Consider stopping training or using regularization")
        
        print(f"\n{'='*60}\n")
        
    except Exception as e:
        print(f"❌ Error loading model: {e}")

def check_checkpoints(checkpoint_dir: str = "models"):
    """Check all available checkpoints"""
    checkpoint_dir = Path(checkpoint_dir)
    
    checkpoints = list(checkpoint_dir.glob("checkpoint_epoch_*.pth"))
    if not checkpoints:
        print("No checkpoints found")
        return
    
    print(f"\n📁 Found {len(checkpoints)} checkpoints:")
    for ckpt in sorted(checkpoints):
        try:
            data = torch.load(ckpt, map_location='cpu')
            epoch = data.get('epoch', '?')
            val_iou = data.get('val_iou', 0.0)
            print(f"  Epoch {epoch}: IoU = {val_iou:.4f}")
        except:
            print(f"  {ckpt.name}: Could not read")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        model_path = sys.argv[1]
    else:
        model_path = "models/fashion_segmentation_best_deeplabv3.pth"
    
    check_model_status(model_path)
    check_checkpoints()
