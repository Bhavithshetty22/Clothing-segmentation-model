# Quick Start Guide - DeepFashion2 Training

## Step 1: Convert Dataset

Run the converter script. Replace `E:\path\to\DeepFashion2` with your actual path:

```bash
python convert_deepfashion2.py \
  --deepfashion2_dir E:\path\to\DeepFashion2 \
  --output_dir fashion_dataset \
  --split all
```

**What this does:**
- Reads all JSON annotations from `deepfashion2_original_images/annos/`
- Extracts segmentation masks (polygons → binary masks)
- Saves images and masks in training format
- Creates train/val/test split files

**Expected output:**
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

Check that images and masks were created:

```bash
# Count files
dir fashion_dataset\images | find /c ".jpg"
dir fashion_dataset\masks | find /c ".png"

# Should see thousands of files
```

## Step 3: Train the Model

Once conversion is complete, train your segmentation model:

```bash
python train_segmentation.py \
  --data_dir fashion_dataset \
  --model_type deeplabv3 \
  --num_classes 2 \
  --batch_size 8 \
  --num_epochs 50 \
  --num_workers 4
```

**Training parameters:**
- `batch_size`: 8 (reduce to 4 if out of memory)
- `num_epochs`: 50 (can increase for better results)
- `num_workers`: 4 (number of CPU cores)

**Expected training time:**
- GPU: 4-8 hours
- CPU: Not recommended (would take days)

## Step 4: Monitor Training

You'll see output like:
```
Epoch 1/50:
  Train Loss: 0.4523
  Val Loss: 0.3891, Val IoU: 0.7234
  ✓ Saved best model (IoU: 0.7234)
```

The best model is automatically saved to:
```
models/fashion_segmentation_best_deeplabv3.pth
```

## Step 5: Use Trained Model

The trained model will be **automatically used** by your pipeline:

```bash
python main.py --image D:\download.jpg --user_id test_user
```

The system will:
1. ✅ Check for trained model in `models/` directory
2. ✅ Use it automatically (much better accuracy!)
3. ✅ Fall back to SAM if no trained model found

## Troubleshooting

### "No annotation files found"
- Check that `deepfashion2_original_images/annos/` exists
- Verify JSON files are in subdirectories (train/, validation/, test/)

### "Out of memory"
- Reduce batch size: `--batch_size 4`
- Close other applications

### "Image not found"
- The converter handles this automatically
- Check that images are in `deepfashion2_original_images/images/`

## What to Expect

With DeepFashion2 (391K training images):
- **Training time**: 4-8 hours on GPU
- **Final IoU**: 0.85-0.95 (excellent accuracy!)
- **Inference speed**: 50-100ms per image

## Next Steps After Training

1. Test on your images: `python main.py --image ...`
2. Compare results: trained model vs SAM
3. Fine-tune if needed: increase epochs or adjust learning rate
