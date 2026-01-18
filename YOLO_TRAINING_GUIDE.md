# YOLO Training Guide for Clothing Detection

## Overview

This guide will help you fine-tune YOLO to accurately detect clothing items and accessories in images.

## Step 1: Convert DeepFashion2 to YOLO Format

First, convert your DeepFashion2 dataset to YOLO format:

```bash
python convert_to_yolo.py --deepfashion2_dir "E:\DeepFashion2" --output_dir yolo_dataset --splits train val
```

**Options:**
- `--deepfashion2_dir`: Path to your DeepFashion2 dataset
- `--output_dir`: Where to save YOLO dataset (default: `yolo_dataset`)
- `--splits`: Which splits to convert (train, val, test, or all)
- `--max_samples`: Limit samples per split (for testing, e.g., `--max_samples 5000`)

**Example with limited samples (for testing):**
```bash
python convert_to_yolo.py --deepfashion2_dir "E:\DeepFashion2" --output_dir yolo_dataset --splits train val --max_samples 10000
```

This will create:
```
yolo_dataset/
  ├── images/
  │   ├── train/
  │   └── val/
  ├── labels/
  │   ├── train/
  │   └── val/
  └── dataset.yaml
```

## Step 2: Train YOLO Model

Train the YOLO model on your converted dataset:

```bash
python train_yolo_detection.py --dataset_yaml yolo_dataset/dataset.yaml --model yolov8n.pt --epochs 50 --batch 8 --device 0
```

**Options:**
- `--dataset_yaml`: Path to dataset.yaml file
- `--model`: YOLO model size:
  - `yolov8n.pt` - Nano (fastest, smallest)
  - `yolov8s.pt` - Small (balanced)
  - `yolov8m.pt` - Medium (better accuracy)
  - `yolov8l.pt` - Large (high accuracy)
  - `yolov8x.pt` - Extra Large (best accuracy, slowest)
- `--epochs`: Number of training epochs (default: 50)
- `--batch`: Batch size (default: 8, reduce if OOM)
- `--device`: Device to use (`0` for GPU, `cpu` for CPU)
- `--imgsz`: Image size (default: 640, can use 1280 for better accuracy)

**Recommended settings for RTX 4060:**
```bash
# Fast training (nano model)
python train_yolo_detection.py --dataset_yaml yolo_dataset/dataset.yaml --model yolov8n.pt --epochs 50 --batch 16 --device 0

# Better accuracy (small model)
python train_yolo_detection.py --dataset_yaml yolo_dataset/dataset.yaml --model yolov8s.pt --epochs 50 --batch 8 --device 0

# Best accuracy (medium model, slower)
python train_yolo_detection.py --dataset_yaml yolo_dataset/dataset.yaml --model yolov8m.pt --epochs 50 --batch 4 --device 0
```

## Step 3: Use Trained Model

After training, update `config.py`:

```python
YOLO_MODEL = "runs/detect/fashion_detection/weights/best.pt"
```

Or copy the best model to your models directory:

```bash
copy runs\detect\fashion_detection\weights\best.pt models\fashion_yolo.pt
```

Then update `config.py`:
```python
YOLO_MODEL = "models/fashion_yolo.pt"
```

## Training Tips

### 1. **Start Small**
- Begin with `yolov8n.pt` and 10K samples
- Test if training works before using full dataset

### 2. **Monitor Training**
- Training logs are saved in `runs/detect/fashion_detection/`
- Check `results.png` for training curves
- Best model is saved automatically

### 3. **Early Stopping**
- YOLO has built-in early stopping (patience=10)
- Training stops if no improvement for 10 epochs

### 4. **Batch Size**
- Reduce if you get CUDA OOM errors
- RTX 4060 (8GB): 
  - yolov8n: batch 16-32
  - yolov8s: batch 8-16
  - yolov8m: batch 4-8

### 5. **Image Size**
- 640: Fast, good for most cases
- 1280: Better accuracy, slower, more memory

## Expected Results

After training, you should see:
- **mAP50**: Mean Average Precision at IoU 0.5 (should be > 0.7 for good model)
- **mAP50-95**: mAP across IoU thresholds (should be > 0.5)

## Troubleshooting

### CUDA Out of Memory
```bash
# Reduce batch size
--batch 4

# Or use smaller model
--model yolov8n.pt
```

### Training Too Slow
```bash
# Use smaller model
--model yolov8n.pt

# Reduce image size
--imgsz 416
```

### Poor Detection Results
- Use more training data (increase `--max_samples`)
- Train for more epochs
- Use larger model (yolov8s, yolov8m)
- Increase image size (`--imgsz 1280`)

## Quick Start (Recommended)

For your RTX 4060, start with:

```bash
# 1. Convert dataset (10K samples for testing)
python convert_to_yolo.py --deepfashion2_dir "E:\DeepFashion2" --output_dir yolo_dataset --splits train val --max_samples 10000

# 2. Train with nano model (fast)
python train_yolo_detection.py --dataset_yaml yolo_dataset/dataset.yaml --model yolov8n.pt --epochs 50 --batch 16 --device 0

# 3. If results are good, train with full dataset and larger model
python convert_to_yolo.py --deepfashion2_dir "E:\DeepFashion2" --output_dir yolo_dataset --splits train val
python train_yolo_detection.py --dataset_yaml yolo_dataset/dataset.yaml --model yolov8s.pt --epochs 50 --batch 8 --device 0
```

## What Gets Detected

The model will detect:
- **Class 0: tshirt** (shirts, tops, dresses, outwear)
- **Class 1: jeans** (pants, trousers, shorts, skirts)

You can extend this by:
1. Adding more classes to `category_map` in `convert_to_yolo.py`
2. Adding class names to `class_names`
3. Retraining

## Next Steps

After training:
1. Test the model on your images
2. Compare with pose-based detection
3. Use the better performing method
4. Fine-tune further if needed

Good luck! 🚀
