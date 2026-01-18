"""Setup script to download required models"""

import urllib.request
from pathlib import Path
import config

def download_file(url: str, filepath: Path):
    """Download a file from URL"""
    print(f"Downloading {filepath.name}...")
    print(f"URL: {url}")
    print(f"Destination: {filepath}")
    
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        urllib.request.urlretrieve(url, filepath)
        print(f"✓ Downloaded {filepath.name}")
        return True
    except Exception as e:
        print(f"✗ Error downloading {filepath.name}: {e}")
        return False

def setup_sam_model():
    """Download SAM model checkpoint"""
    sam_path = config.MODELS_DIR / config.SAM_MODEL
    
    if sam_path.exists():
        print(f"✓ SAM model already exists at {sam_path}")
        return True
    
    print("\n" + "="*60)
    print("SAM Model Setup")
    print("="*60)
    print("\nSAM model is required for segmentation.")
    print("Please download manually from:")
    print(f"  {config.SAM_CHECKPOINT_URL}")
    print(f"\nSave it to: {sam_path}")
    print("\nOr use one of these smaller models:")
    print("  - sam_vit_l_4b8939.pth (2.4GB)")
    print("  - sam_vit_b_01ec64.pth (375MB)")
    print("\nUpdate config.py to use a different model if needed.")
    print("="*60 + "\n")
    
    return False

def setup_yolo_model():
    """YOLO model will be auto-downloaded by ultralytics"""
    print("\n" + "="*60)
    print("YOLO Model Setup")
    print("="*60)
    print("YOLO model will be automatically downloaded on first use.")
    print("This is handled by the ultralytics library.")
    print("="*60 + "\n")
    return True

def main():
    """Main setup function"""
    print("\n" + "="*60)
    print("FitSense Module 1 - Model Setup")
    print("="*60 + "\n")
    
    # Setup YOLO (auto-download)
    setup_yolo_model()
    
    # Setup SAM (manual download required)
    setup_sam_model()
    
    print("\n✓ Setup complete!")
    print("\nNote: You can run the pipeline without SAM for detection-only mode.")
    print("Segmentation will be skipped if SAM model is not found.\n")

if __name__ == "__main__":
    main()
