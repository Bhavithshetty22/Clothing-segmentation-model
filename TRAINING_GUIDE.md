# Fashion Segmentation Model Training Guide

## Overview

This guide will help you train a high-accuracy clothing segmentation model on a large fashion dataset.

## Quick Start

### Option 1: Use Pre-trained Fashion Model (Recommended)

Instead of training from scratch, consider using pre-trained models:

1. **DeepFashion2 Segmentation Models**
   - Pre-trained on large fashion dataset
   - Download from: https://github.com/switchablenorms/DeepFashion2

2. **Fashionpedia Models**
   - Fashion-specific segmentation
   - Available on HuggingFace

3. **ModaNet Models**
   - Fashion segmentation models
   - Check: https://github.com/eBay/modanet

### Option 2: Fine-tune on Your Data

If you have labeled data, fine-tune a pre-trained model:

```bash
# Prepare your dataset
python prepare_dataset.py --mode custom \
  --images_dir path/to/images \
  --masks_dir path/to/masks \
  --output_dir fashion_dataset

# Train model
python train_segmentation.py \
  --data_dir fashion_dataset \
  --model_type deeplabv3 \
  --num_classes 2 \
  --batch_size 8 \
  --num_epochs 50
```

## Dataset Options

### 1. DeepFashion Dataset (Recommended)

**Download:**
- Website: http://mmlab.ie.cuhk.edu.hk/projects/DeepFashion.html
- Size: ~800K images with annotations
- Includes: Segmentation masks, keypoints, attributes

**Structure:**
```
DeepFashion/
  ├── img/
  │   ├── *.jpg
  ├── Anno/
  │   ├── segmentation/  # Segmentation masks
```

### 2. Fashionpedia Dataset

**Download:**
- Website: https://fashionpedia.github.io/home/
- Size: ~50K images
- Includes: Fine-grained segmentation with 27 clothing categories

### 3. ModaNet Dataset

**Download:**
- GitHub: https://github.com/eBay/modanet
- Size: ~55K images
- Includes: 13 clothing categories

### 4. Create Your Own Dataset

**Option A: Manual Annotation**
- Use tools like LabelMe, CVAT, or Supervisely
- Annotate clothing items in your images
- Export as masks

**Option B: Synthetic Masks (Bootstrap)**
```bash
# Use current segmentation to create initial masks
python prepare_dataset.py --mode synthetic \
  --images_dir path/to/outfit_images \
  --output_dir fashion_dataset

# Then manually refine masks
```

## Training Steps

### Step 1: Prepare Dataset

```bash
python prepare_dataset.py --mode custom \
  --images_dir ./data/images \
  --masks_dir ./data/masks \
  --output_dir ./fashion_dataset \
  --train_ratio 0.7 \
  --val_ratio 0.15
```

### Step 2: Install Dependencies

```bash
pip install torch torchvision
pip install albumentations
pip install tqdm
pip install opencv-python
```

### Step 3: Train Model

```bash
python train_segmentation.py \
  --data_dir ./fashion_dataset \
  --model_type deeplabv3 \
  --num_classes 2 \
  --batch_size 8 \
  --num_epochs 50 \
  --num_workers 4 \
  --save_dir ./models
```

### Step 4: Monitor Training

Training will:
- Save best model based on validation IoU
- Save checkpoints every 10 epochs
- Print training/validation metrics

### Step 5: Use Trained Model

Update `segmentation.py` to use your trained model:

```python
# In segmentation.py, modify __init__:
model_path = "models/fashion_segmentation_best_deeplabv3.pth"
checkpoint = torch.load(model_path)
self.model.load_state_dict(checkpoint['model_state_dict'])
```

## Model Architectures

### DeepLabV3+ (Recommended)
- **Pros**: Fast, good accuracy, easy to train
- **Cons**: Less precise than SAM for fine details
- **Best for**: General clothing segmentation

### SAM (Segment Anything Model)
- **Pros**: Excellent precision, handles fine details
- **Cons**: Harder to fine-tune, requires more data
- **Best for**: High-precision segmentation

### U-Net
- **Pros**: Simple, works well with limited data
- **Cons**: Less accurate than modern models
- **Best for**: Small datasets

## Training Tips

### 1. Data Augmentation
- Already included: horizontal flip, brightness, rotation
- Add more: color jitter, elastic transform, cutout

### 2. Learning Rate
- Start with: 1e-4
- Use ReduceLROnPlateau (already implemented)
- Monitor validation loss

### 3. Batch Size
- GPU memory dependent
- Try: 4, 8, 16
- Larger = more stable training

### 4. Multi-class vs Binary
- **Binary** (2 classes): Clothing vs background
- **Multi-class**: T-shirt, jeans, shoes separately
- Start with binary, then expand

### 5. Transfer Learning
- Use pre-trained ImageNet weights (already done)
- Fine-tune last layers first
- Then fine-tune entire model

## Expected Results

With a good dataset (10K+ images):
- **IoU**: 0.85-0.95 (binary segmentation)
- **Training time**: 2-8 hours on GPU
- **Inference**: 50-100ms per image

## Integration with FitSense

After training, update `segmentation.py`:

```python
class ClothingSegmenter:
    def __init__(self, model_path: str = None):
        if model_path is None:
            # Try trained model first
            trained_model = config.MODELS_DIR / "fashion_segmentation_best_deeplabv3.pth"
            if trained_model.exists():
                model_path = trained_model
            else:
                # Fallback to SAM
                model_path = config.MODELS_DIR / config.SAM_MODEL
        # ... rest of initialization
```

## Troubleshooting

### Issue: Out of Memory
- **Solution**: Reduce batch size, use gradient accumulation

### Issue: Poor Validation Results
- **Solution**: Check data quality, increase dataset size, adjust learning rate

### Issue: Model Not Improving
- **Solution**: Check data distribution, try different architecture, add more augmentation

## Next Steps

1. **Collect/Download Dataset** (10K+ images recommended)
2. **Prepare Dataset** using `prepare_dataset.py`
3. **Train Model** using `train_segmentation.py`
4. **Evaluate** on test set
5. **Integrate** into FitSense pipeline

## Resources

- **DeepFashion**: http://mmlab.ie.cuhk.edu.hk/projects/DeepFashion.html
- **Fashionpedia**: https://fashionpedia.github.io/home/
- **ModaNet**: https://github.com/eBay/modanet
- **LabelMe**: https://github.com/wkentaro/labelme
- **CVAT**: https://github.com/openvinotoolkit/cvat
