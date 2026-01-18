# DeepFashion2 from Kaggle - Setup Guide

## Downloading from Kaggle

### Step 1: Install Kaggle API

```bash
pip install kaggle
```

### Step 2: Setup Kaggle Credentials

1. Go to https://www.kaggle.com/settings
2. Scroll to "API" section
3. Click "Create New Token"
4. Download `kaggle.json`
5. Place it in `~/.kaggle/kaggle.json` (Linux/Mac) or `C:\Users\<username>\.kaggle\kaggle.json` (Windows)

### Step 3: Download Dataset

```bash
# Search for the dataset
kaggle datasets list -s deepfashion2

# Download the dataset (replace with actual dataset name)
kaggle datasets download -d <dataset-name> -p ./data

# Unzip
cd ./data
unzip <dataset-name>.zip
```

Or download manually from Kaggle:
1. Go to the DeepFashion2 dataset page on Kaggle
2. Click "Download" button
3. Extract the zip file

## Kaggle Dataset Structure

The Kaggle version has this structure:

```
DeepFashion2/
├── deepfashion2_original_images/
│   ├── images/
│   │   ├── train/
│   │   │   ├── train_001.jpg
│   │   │   └── ...
│   │   ├── validation/
│   │   │   ├── validation_001.jpg
│   │   │   └── ...
│   │   └── test/
│   │       ├── test_001.jpg
│   │       └── ...
│   └── annos/
│       ├── train/
│       │   ├── train_001.json
│       │   └── ...
│       ├── validation/
│       │   ├── validation_001.json
│       │   └── ...
│       └── test/
│           └── (no annotations for test)
│
└── img_info_dataframes/  (optional - pre-processed data)
    ├── train.csv
    ├── validation.csv
    └── test.csv
```

## Step 4: Convert to Training Format

The converter automatically detects Kaggle structure:

```bash
python convert_deepfashion2.py \
  --deepfashion2_dir /path/to/DeepFashion2 \
  --output_dir fashion_dataset \
  --split all
```

The converter will:
- ✅ Auto-detect Kaggle structure (`deepfashion2_original_images/`)
- ✅ Handle subdirectories (train/, validation/, test/)
- ✅ Extract segmentation masks from JSON annotations
- ✅ Create binary masks for training

## Alternative: Handle Subdirectories

If the Kaggle version has images in subdirectories (train/, validation/, test/), the converter will handle it. If you encounter issues, you can flatten the structure:

```bash
# Flatten structure (optional)
mkdir -p DeepFashion2/images DeepFashion2/annos

# Copy all images to one folder
find DeepFashion2/deepfashion2_original_images/images -name "*.jpg" -exec cp {} DeepFashion2/images/ \;

# Copy all annotations to one folder
find DeepFashion2/deepfashion2_original_images/annos -name "*.json" -exec cp {} DeepFashion2/annos/ \;
```

## Step 5: Train Model

Once converted, train as usual:

```bash
python train_segmentation.py \
  --data_dir fashion_dataset \
  --model_type deeplabv3 \
  --num_classes 2 \
  --batch_size 8 \
  --num_epochs 50
```

## Advantages of Kaggle Version

1. **Pre-processed dataframes**: The `img_info_dataframes` folder has CSV files with all annotation info
2. **Organized structure**: Images and annotations are in separate subdirectories
3. **Easy download**: Can use Kaggle API or manual download
4. **Same data**: Contains the original DeepFashion2 dataset

## Using the Dataframes (Optional)

If you want to use the pre-processed dataframes:

```python
import pandas as pd

# Load dataframe
train_df = pd.read_csv('img_info_dataframes/train.csv')

# Access annotation info
print(train_df.columns)
# Should have: image_path, segmentation, bbox, landmarks, etc.
```

## Troubleshooting

### Issue: "No annotation files found"

**Solution**: Check the structure:
```bash
ls -R /path/to/DeepFashion2/deepfashion2_original_images/annos/
```

The converter should auto-detect, but if not, check the paths.

### Issue: Images in subdirectories

**Solution**: The converter handles this automatically. If issues persist, flatten the structure as shown above.

### Issue: Different JSON format

**Solution**: The converter handles standard DeepFashion2 JSON format. If the Kaggle version has a different format, we may need to adjust the converter.

## Quick Start

```bash
# 1. Download from Kaggle (manual or API)
# 2. Extract to a folder

# 3. Convert
python convert_deepfashion2.py \
  --deepfashion2_dir ./DeepFashion2 \
  --output_dir fashion_dataset

# 4. Train
python train_segmentation.py \
  --data_dir fashion_dataset \
  --model_type deeplabv3 \
  --batch_size 8 \
  --num_epochs 50
```

The Kaggle version works perfectly with our converter! 🎉
