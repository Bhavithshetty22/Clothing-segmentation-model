# Using Your Trained Segmentation Model

## ✅ Model is Ready!

Your trained DeepLabV3 model has been saved to:
```
models/fashion_segmentation_best_deeplabv3.pth
```

## 🚀 How to Use It

The pipeline **automatically uses your trained model** if it exists! No configuration needed.

### Option 1: Use the CLI (Recommended)

```bash
python main.py --image "path/to/your/outfit.jpg" --user_id "your_user_id"
```

The system will:
1. ✅ Automatically detect the trained model
2. ✅ Load it instead of SAM
3. ✅ Use it for better segmentation accuracy

### Option 2: Use the API

```bash
# Start the API server
python api.py

# Then upload an image via POST request
curl -X POST "http://localhost:8000/process-outfit" \
  -F "image=@your_outfit.jpg" \
  -F "user_id=your_user_id"
```

### Option 3: Use Programmatically

```python
from pipeline import process_outfit

results = process_outfit(
    image_path="path/to/outfit.jpg",
    user_id="your_user_id"
)

print(f"Detected {len(results['detected_items'])} items")
print(f"Segmented {len(results['segmented_items'])} items")
print(f"Added {results['items_added']} items to wardrobe")
```

## 🔍 Verify Model is Being Used

When you run the pipeline, you should see:
```
✓ Found trained fashion segmentation model: models/fashion_segmentation_best_deeplabv3.pth
Loading trained model from models/fashion_segmentation_best_deeplabv3.pth...
✓ Loaded deeplabv3 model (IoU: X.XXXX)
```

If you see this, your trained model is active! 🎉

## 📊 Expected Improvements

With your trained model, you should see:
- ✅ Better segmentation accuracy (especially for t-shirts, jeans, shoes)
- ✅ More accurate boundaries
- ✅ Less background noise
- ✅ Better handling of overlapping items

## 🧪 Test It Out

Try processing the same image you used before training and compare:
- Before: Using SAM (general-purpose segmentation)
- After: Using your trained model (fashion-specific segmentation)

You should notice improved accuracy!

## 🔄 Fallback Behavior

If the trained model is not found, the system automatically falls back to SAM. This ensures the pipeline always works.

## 📝 Next Steps

1. **Test with different outfit images** to see improvements
2. **Compare results** before/after training
3. **Fine-tune further** if needed by training more epochs
4. **Train on more data** for even better accuracy

---

**Note:** The trained model is automatically used - no code changes needed! 🎯
