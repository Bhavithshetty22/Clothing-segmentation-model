"""Train YOLO model for clothing detection"""

import subprocess
import sys
from pathlib import Path
import argparse

def check_yolo_installed():
    """Check if ultralytics YOLO is installed"""
    try:
        from ultralytics import YOLO
        return True
    except ImportError:
        return False

def train_yolo(dataset_yaml: str, model: str = "yolov8n.pt", 
               epochs: int = 50, imgsz: int = 640, batch: int = 8,
               device: str = "0", project: str = "runs/detect", name: str = "fashion_detection",
               patience: int = 10, lr0: float = None, lrf: float = None):
    """
    Train YOLO model for clothing detection
    
    Args:
        dataset_yaml: Path to dataset.yaml file
        model: YOLO model to use (yolov8n.pt, yolov8s.pt, yolov8m.pt, etc.)
        epochs: Number of training epochs
        imgsz: Image size for training
        batch: Batch size
        device: Device to use (0 for GPU, cpu for CPU)
        project: Project directory
        name: Run name
    """
    if not check_yolo_installed():
        print("❌ Error: ultralytics not installed")
        print("Install with: pip install ultralytics")
        return False
    
    dataset_path = Path(dataset_yaml)
    if not dataset_path.exists():
        print(f"❌ Error: Dataset YAML not found: {dataset_yaml}")
        return False
    
    print(f"\n{'='*60}")
    print("Training YOLO Model for Clothing Detection")
    print(f"{'='*60}\n")
    print(f"Dataset: {dataset_yaml}")
    print(f"Model: {model}")
    print(f"Epochs: {epochs}")
    print(f"Image Size: {imgsz}")
    print(f"Batch Size: {batch}")
    print(f"Device: {device}")
    print(f"\n{'='*60}\n")
    
    # Build YOLO training command
    # Reduce workers on Windows to avoid paging file issues
    import platform
    workers = 0 if platform.system() == "Windows" else 8  # 0 = main process only on Windows
    
    cmd = [
        "yolo",
        "detect",
        "train",
        f"data={dataset_yaml}",
        f"model={model}",
        f"epochs={epochs}",
        f"imgsz={imgsz}",
        f"batch={batch}",
        f"device={device}",
        f"project={project}",
        f"name={name}",
        f"workers={workers}",  # Reduce workers on Windows
        f"patience={patience}",  # Early stopping
        "save=True",
        "plots=True",
        "amp=True",  # Mixed precision for speed
    ]
    
    # Add learning rate if specified
    if lr0 is not None:
        cmd.append(f"lr0={lr0}")
    if lrf is not None:
        cmd.append(f"lrf={lrf}")
    
    try:
        # Run training
        result = subprocess.run(cmd, check=True)
        print(f"\n{'='*60}")
        print("✓ Training complete!")
        print(f"Best model saved in: {project}/{name}/weights/best.pt")
        print(f"{'='*60}\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Training failed: {e}")
        return False
    except FileNotFoundError:
        print("❌ Error: 'yolo' command not found")
        print("Make sure ultralytics is installed: pip install ultralytics")
        return False


def main():
    parser = argparse.ArgumentParser(description="Train YOLO for clothing detection")
    parser.add_argument("--dataset_yaml", type=str, required=True,
                       help="Path to dataset.yaml file")
    parser.add_argument("--model", type=str, default="yolov8n.pt",
                       choices=["yolov8n.pt", "yolov8s.pt", "yolov8m.pt", "yolov8l.pt", "yolov8x.pt"],
                       help="YOLO model to use")
    parser.add_argument("--epochs", type=int, default=50,
                       help="Number of training epochs")
    parser.add_argument("--imgsz", type=int, default=640,
                       help="Image size for training")
    parser.add_argument("--batch", type=int, default=8,
                       help="Batch size")
    parser.add_argument("--device", type=str, default="0",
                       help="Device (0 for GPU, cpu for CPU)")
    parser.add_argument("--project", type=str, default="runs/detect",
                       help="Project directory")
    parser.add_argument("--name", type=str, default="fashion_detection",
                       help="Run name")
    parser.add_argument("--patience", type=int, default=10,
                       help="Early stopping patience (epochs)")
    parser.add_argument("--lr0", type=float, default=None,
                       help="Initial learning rate (auto if None)")
    parser.add_argument("--lrf", type=float, default=None,
                       help="Final learning rate factor (auto if None)")
    
    args = parser.parse_args()
    
    success = train_yolo(
        dataset_yaml=args.dataset_yaml,
        model=args.model,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        project=args.project,
        name=args.name,
        patience=args.patience,
        lr0=args.lr0,
        lrf=args.lrf
    )
    
    if success:
        print("\n💡 Next steps:")
        print("1. Update config.py with the trained model path:")
        print(f"   YOLO_MODEL = 'runs/detect/{args.name}/weights/best.pt'")
        print("2. Test the model with your pipeline")
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
