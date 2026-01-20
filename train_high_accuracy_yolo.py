"""Train YOLO with optimized settings for 90%+ accuracy"""

import subprocess
import sys
from pathlib import Path

def main():
    print("\n" + "="*70)
    print("🚀 Training YOLO for 90%+ Accuracy")
    print("="*70)
    print("\n📊 Strategy:")
    print("  1. Use yolov8s (small) or yolov8m (medium) model")
    print("  2. Higher resolution: 1280px (better for small objects)")
    print("  3. More epochs: 100+ with patience=20")
    print("  4. Larger dataset: 20k-30k images")
    print("\n" + "="*70 + "\n")
    
    # Check if dataset exists
    dataset_yaml = Path("yolo_dataset/dataset.yaml")
    if not dataset_yaml.exists():
        print("❌ Error: Dataset not found!")
        print("\n📝 First, convert more DeepFashion2 data:")
        print("   python convert_to_yolo.py --deepfashion2_dir \"E:\\DeepFashion2\" \\")
        print("     --output_dir yolo_dataset --splits train val --max_samples 30000")
        sys.exit(1)
    
    # Check dataset size
    train_images = len(list(Path("yolo_dataset/images/train").glob("*.jpg")))
    val_images = len(list(Path("yolo_dataset/images/val").glob("*.jpg")))
    
    print(f"📦 Dataset: {train_images} train, {val_images} val images")
    
    if train_images < 10000:
        print("\n⚠️  Warning: Dataset is small (<10k images)")
        print("   For 90%+ accuracy, recommend 20k-30k images")
        response = input("\n   Continue anyway? (y/n): ")
        if response.lower() != 'y':
            print("\n   Convert more data first:")
            print("   python convert_to_yolo.py --deepfashion2_dir \"E:\\DeepFashion2\" \\")
            print("     --output_dir yolo_dataset --splits train val --max_samples 30000")
            sys.exit(0)
    
    # Model selection
    print("\n🤖 Model Selection:")
    print("  1. yolov8s.pt - Small (recommended, ~2-3 hours)")
    print("  2. yolov8m.pt - Medium (best accuracy, ~4-6 hours)")
    print("  3. yolov8n.pt - Nano (fast but lower accuracy)")
    
    choice = input("\n   Select model (1/2/3) [default: 1]: ").strip()
    if choice == "2":
        model = "yolov8m.pt"
        batch = 4  # Smaller batch for medium model
    elif choice == "3":
        model = "yolov8n.pt"
        batch = 16
    else:
        model = "yolov8s.pt"
        batch = 8
    
    # Resolution selection
    print("\n🖼️  Image Resolution:")
    print("  1. 1280px - High resolution (best accuracy, more GPU memory)")
    print("  2. 640px - Standard (faster, less memory)")
    
    res_choice = input("\n   Select resolution (1/2) [default: 1]: ").strip()
    imgsz = 1280 if res_choice != "2" else 640
    
    # Adjust batch size for higher resolution
    if imgsz == 1280 and batch > 4:
        batch = 4
        print(f"\n   ⚠️  Reduced batch size to {batch} for 1280px resolution")
    
    print("\n" + "="*70)
    print("🎯 Training Configuration:")
    print(f"   Model: {model}")
    print(f"   Resolution: {imgsz}px")
    print(f"   Batch Size: {batch}")
    print(f"   Epochs: 100")
    print(f"   Patience: 20")
    print("="*70 + "\n")
    
    # Build command
    import platform
    workers = 0 if platform.system() == "Windows" else 8
    
    cmd = [
        "python", "train_yolo_detection.py",
        "--dataset_yaml", str(dataset_yaml),
        "--model", model,
        "--epochs", "100",
        "--imgsz", str(imgsz),
        "--batch", str(batch),
        "--device", "0",
        "--patience", "20",
        "--name", "fashion_detection_high_acc"
    ]
    
    print("🚀 Starting training...\n")
    print("Command:", " ".join(cmd))
    print("\n" + "="*70 + "\n")
    
    try:
        subprocess.run(cmd, check=True)
        print("\n" + "="*70)
        print("✅ Training Complete!")
        print("="*70)
        print("\n📝 Next steps:")
        print("1. Check results in: runs/detect/fashion_detection_high_acc/")
        print("2. Update config.py:")
        print("   YOLO_MODEL = 'runs/detect/fashion_detection_high_acc/weights/best.pt'")
        print("3. Test the model with your pipeline")
        print("\n" + "="*70 + "\n")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Training failed: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Training interrupted by user")
        sys.exit(0)

if __name__ == "__main__":
    main()
