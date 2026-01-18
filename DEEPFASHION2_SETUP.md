# DeepFashion2 Dataset Setup Guide

## Overview

[DeepFashion2](https://github.com/switchablenorms/DeepFashion2) is a comprehensive fashion dataset with:
- **491K images** across 13 clothing categories
- **801K clothing items** with per-pixel masks
- **Training set**: 391K images
- **Validation set**: 34K images  
- **Test set**: 67K images

## Dataset Structure

After downloading, your DeepFashion2 directory should look like:

```
DeepFashion2/
├── images/
│   ├── train_001.jpg
│   ├── train_002.jpg
│   ├── validation_001.jpg
│   ├── test_001.jpg
│   └── ...
└── annos/
    ├── train_001.json
    ├── train_002.json
    ├── validation_001.json
    ├── test_001.json
    └── ...
```

## Step 1: Convert DeepFashion2 to Training Format

Run the converter script:

```bash
python convert_deepfashion2.py \
  --deepfashion2_dir /path/to/DeepFashion2 \
  --output_dir fashion_dataset \
  --split all
```

This will:
1. Read all annotation files from DeepFashion2
2. Extract segmentation masks from polygon annotations
3. Create binary masks for clothing items
4. Save images and masks in our training format
5. Create train/val/test split annotation files

### Expected Output

```
fashion_dataset/
├── images/
│   ├── train_001.jpg
│   ├── train_002.jpg
│   └── ...
├── masks/
│   ├── train_001.png
│   ├── train_002.png
│   └── ...
├── train_annotations.json
├── val_annotations.json
└── test_annotations.json
```

## Step 2: Verify Conversion

Check the converted dataset:

```bash
# Count images
ls fashion_dataset/images/ | wc -l

# Check a sample mask
python -c "
import cv2
import numpy as np
mask = cv2.imread('fashion_dataset/masks/train_001.png', 0)
print(f'Mask shape: {mask.shape}')
print(f'Unique values: {np.unique(mask)}')
print(f'Clothing pixels: {np.sum(mask > 0)}')
"
```

## Step 3: Train the Model

Now train your segmentation model:

```bash
python train_segmentation.py \
  --data_dir fashion_dataset \
  --model_type deeplabv3 \
  --num_classes 2 \
  --batch_size 8 \
  --num_epochs 50 \
  --num_workers 4
```

### Training Parameters

- **batch_size**: Adjust based on GPU memory (4, 8, 16)
- **num_epochs**: Start with 50, increase if needed
- **num_workers**: Number of CPU cores for data loading

### Expected Training Time

- **GPU (RTX 3090)**: ~4-6 hours for 50 epochs
- **GPU (RTX 2080)**: ~6-8 hours for 50 epochs
- **CPU**: Not recommended (would take days)

## Step 4: Monitor Training

Training will show:
- Training loss per epoch
- Validation loss and IoU
- Best model saved automatically

Example output:
```
Epoch 1/50:
  Train Loss: 0.4523
  Val Loss: 0.3891, Val IoU: 0.7234
  ✓ Saved best model (IoU: 0.7234)
```

## Step 5: Use Trained Model

The trained model will be automatically used by the pipeline:

```bash
python main.py --image D:\download.jpg --user_id test_user
```

The system will:
1. Check for trained model in `models/fashion_segmentation_best_deeplabv3.pth`
2. Use it if found (better accuracy)
3. Fall back to SAM if not found

## Troubleshooting

### Issue: "No annotation files found"

**Solution**: Check the directory structure:
```bash
ls /path/to/DeepFashion2/annos/ | head -5
```

If annotations are in a different location, update the path in `convert_deepfashion2.py`.

### Issue: "Image not found"

**Solution**: DeepFashion2 might use different image naming. The converter tries multiple formats, but you may need to adjust the image filename matching logic.

### Issue: "Out of memory during training"

**Solution**: Reduce batch size:
```bash
python train_segmentation.py --batch_size 4 ...
```

### Issue: "Mask is empty"

**Solution**: Some annotations might not have segmentation. The converter skips these. Check the annotation format:
```bash
python -c "
import json
with open('path/to/train_001.json') as f:
    data = json.load(f)
    print(data.keys())
    if 'item' in data:
        for k, v in list(data['item'].items())[:1]:
            print(f'Item {k}:', v.keys())
"
```

## DeepFashion2 Categories

DeepFashion2 has 13 categories that map to our categories:

| DeepFashion2 | Our Category |
|-------------|--------------|
| short_sleeved_shirt | tshirt |
| long_sleeved_shirt | tshirt |
| short_sleeved_outwear | tshirt |
| long_sleeved_outwear | tshirt |
| vest | tshirt |
| sling | tshirt |
| shorts | jeans |
| trousers | jeans |
| skirt | jeans |
| short_sleeved_dress | tshirt |
| long_sleeved_dress | tshirt |
| vest_dress | tshirt |
| sling_dress | tshirt |

## Expected Results

With DeepFashion2 dataset (391K training images):
- **IoU**: 0.85-0.95 (binary segmentation)
- **Training time**: 4-8 hours on GPU
- **Inference**: 50-100ms per image

## Next Steps

1. ✅ Convert dataset: `python convert_deepfashion2.py ...`
2. ✅ Train model: `python train_segmentation.py ...`
3. ✅ Test model: `python main.py --image ...`
4. ✅ Evaluate on test set (optional)

## References

- [DeepFashion2 Paper](https://arxiv.org/pdf/1901.07973.pdf)
- [DeepFashion2 GitHub](https://github.com/switchablenorms/DeepFashion2)
- [DeepFashion2 Dataset](http://mmlab.ie.cuhk.edu.hk/projects/DeepFashion.html)
