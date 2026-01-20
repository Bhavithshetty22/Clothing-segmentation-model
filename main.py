"""Main CLI entry point for FitSense Module 1"""

import argparse
from pathlib import Path
from pipeline import OutfitProcessingPipeline
import config

def main():
    parser = argparse.ArgumentParser(
        description="FitSense Module 1: Digital Wardrobe from Outfit Image"
    )
    parser.add_argument(
        "--image",
        type=str,
        required=True,
        help="Path to outfit image"
    )
    parser.add_argument(
        "--user_id",
        type=str,
        default="default_user",
        help="User identifier (default: default_user)"
    )
    parser.add_argument(
        "--no-segment",
        action="store_true",
        help="Skip segmentation step"
    )
    parser.add_argument(
        "--visualize",
        action="store_true",
        help="Save visualization of detections"
    )
    
    args = parser.parse_args()
    
    # Validate image path
    image_path = Path(args.image)
    if not image_path.exists():
        print(f"❌ Error: Image not found at {image_path}")
        return
    
    # Initialize pipeline
    pipeline = OutfitProcessingPipeline()
    
    # Process outfit
    results = pipeline.process_outfit(
        str(image_path),
        args.user_id,
        save_segmented=not args.no_segment
    )
    
    # Visualize if requested
    if args.visualize:
        from detection import ClothingDetector
        detector = ClothingDetector()
        detections = detector.detect(str(image_path))
        viz_path = config.UPLOAD_DIR / f"{args.user_id}_detections.jpg"
        detector.visualize_detections(str(image_path), detections, str(viz_path))
        print(f"✓ Detection visualization saved to {viz_path}")
        
        # Also save visualization in results for API
        results["detection_visualization_path"] = str(viz_path)
    
    # Print summary
    print("\n📊 Results Summary:")
    print(f"  User ID: {results['user_id']}")
    print(f"  Items detected: {sum(results['detections'].values())}")
    print(f"  Items classified: {len(results['classified_items'])}")
    print(f"  Items added to wardrobe: {len(results['wardrobe_updates'])}")
    
    # Safely print wardrobe summary
    if 'wardrobe_summary' in results:
        print(f"\n  Wardrobe summary:")
        for category, count in results['wardrobe_summary']['by_category'].items():
            if count > 0:
                print(f"    {category}: {count}")

if __name__ == "__main__":
    main()
