"""Quick script to check DeepFashion2 structure"""

from pathlib import Path

df2_dir = Path("E:\\DeepFashion2")

print(f"Checking: {df2_dir}")
print(f"Exists: {df2_dir.exists()}")

if df2_dir.exists():
    print("\nContents:")
    for item in df2_dir.iterdir():
        print(f"  {item.name} ({'DIR' if item.is_dir() else 'FILE'})")
    
    kaggle_root = df2_dir / "deepfashion2_original_images"
    print(f"\nKaggle root: {kaggle_root}")
    print(f"Exists: {kaggle_root.exists()}")
    
    if kaggle_root.exists():
        print("\nKaggle root contents:")
        for item in kaggle_root.iterdir():
            print(f"  {item.name} ({'DIR' if item.is_dir() else 'FILE'})")
            
            if item.is_dir():
                subitems = list(item.iterdir())[:5]
                print(f"    First 5 items: {[s.name for s in subitems]}")
