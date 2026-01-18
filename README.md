# FitSense - Digital Wardrobe Module 1

## 🎯 Module 1: Digital Wardrobe from Outfit Image

This module processes a full-outfit photo and extracts individual clothing items into a digital wardrobe.

### Features

1. **Clothing Item Detection** - YOLOv8 detects all clothing items with bounding boxes
2. **Pixel-Perfect Segmentation** - SAM (Segment Anything Model) extracts clean clothing images with transparent backgrounds
3. **Attribute Classification** - CNN classifies color, pattern, fit, sleeve type, etc.
4. **Digital Wardrobe Storage** - Persistent JSON-based storage of all items with metadata

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Setup models (optional - YOLO auto-downloads, SAM needs manual download)
python setup_models.py
```

### Quick Start

#### CLI Mode
```bash
# Process an outfit image
python main.py --image path/to/outfit.jpg --user_id bhavith_01

# With visualization
python main.py --image path/to/outfit.jpg --user_id bhavith_01 --visualize

# Skip segmentation (detection only)
python main.py --image path/to/outfit.jpg --user_id bhavith_01 --no-segment
```

#### API Mode
```bash
# Start API server
python api.py

# Then POST to /upload-outfit with image file
curl -X POST "http://localhost:8000/upload-outfit" \
  -F "file=@outfit.jpg" \
  -F "user_id=bhavith_01"

# Get wardrobe
curl "http://localhost:8000/wardrobe/bhavith_01"

# Search wardrobe
curl "http://localhost:8000/wardrobe/bhavith_01/search?color=black&pattern=solid"
```

### Pipeline Flow

```
1. Upload Outfit Image
   ↓
2. YOLOv8 Detection → Bounding boxes for each clothing item
   ↓
3. SAM Segmentation → Pixel-perfect masks, extract items with transparent background
   ↓
4. CNN Classification → Attributes (color, pattern, fit, etc.)
   ↓
5. Digital Wardrobe Storage → JSON database with metadata
```

### Project Structure

```
fitsense2/
├── config.py              # Configuration settings
├── detection.py           # YOLOv8 clothing detection
├── segmentation.py        # SAM segmentation
├── classification.py      # Attribute classification
├── wardrobe.py            # Digital wardrobe storage
├── pipeline.py            # Main orchestrator
├── main.py                # CLI entry point
├── api.py                 # FastAPI REST API
├── setup_models.py        # Model setup script
├── example_usage.py       # Usage examples
├── requirements.txt      # Dependencies
└── README.md             # This file
```

### Model Notes

**YOLOv8**: 
- Auto-downloads on first use
- Default model: `yolov8n.pt` (nano - fastest)
- Can use larger models: `yolov8s.pt`, `yolov8m.pt`, `yolov8l.pt`, `yolov8x.pt`
- For better fashion detection, consider fine-tuning on fashion dataset

**SAM (Segment Anything Model)**:
- Requires manual download (~2.4GB for vit_h)
- Download from: https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth
- Save to `models/sam_vit_h.pth`
- Smaller alternatives: `sam_vit_l.pth` (1.2GB), `sam_vit_b.pth` (375MB)

**Classification**:
- Uses EfficientNet-B0 (auto-downloads)
- Currently uses simple color histogram approach
- Can be replaced with trained fashion classification models

### Wardrobe Schema

```json
{
  "user_id": "bhavith_01",
  "wardrobe": {
    "tshirts": [
      {
        "id": "tshirt_1",
        "image": "wardrobe/bhavith_01/images/tshirt_0.png",
        "color": "black",
        "pattern": "solid",
        "attributes": {...},
        "added_at": "2024-01-01T12:00:00"
      }
    ],
    "jeans": [],
    "shoes": [],
    "watches": [],
    "caps": [],
    "bags": []
  }
}
```

### Next Steps

1. **Fine-tune YOLO** on fashion dataset for better detection
2. **Train classification models** for accurate attribute prediction
3. **Add more attributes** (brand, material, season, etc.)
4. **Implement outfit matching** using wardrobe items
5. **Add image similarity search** for duplicate detection
