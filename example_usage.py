"""Example usage of FitSense Module 1"""

from pipeline import OutfitProcessingPipeline
import config

def example_basic_usage():
    """Basic example of processing an outfit"""
    
    # Initialize pipeline
    print("Initializing pipeline...")
    pipeline = OutfitProcessingPipeline()
    
    # Process an outfit image
    # Replace with your actual image path
    image_path = "path/to/your/outfit.jpg"
    user_id = "bhavith_01"
    
    results = pipeline.process_outfit(
        image_path=image_path,
        user_id=user_id,
        save_segmented=True
    )
    
    # Access results
    print("\nProcessing Results:")
    print(f"  Detected items: {results['detections']}")
    print(f"  Classified items: {len(results['classified_items'])}")
    print(f"  Wardrobe summary: {results['wardrobe_summary']}")
    
    # Access wardrobe
    wardrobe = pipeline.wardrobe.get_user_wardrobe(user_id)
    print(f"\nUser Wardrobe:")
    print(f"  Total items: {wardrobe['wardrobe']}")
    
    # Search wardrobe
    black_items = pipeline.wardrobe.search_items(user_id, {"color": "black"})
    print(f"\nBlack items found: {len(black_items)}")

def example_wardrobe_queries():
    """Example of querying the wardrobe"""
    
    pipeline = OutfitProcessingPipeline()
    user_id = "bhavith_01"
    
    # Get wardrobe summary
    summary = pipeline.wardrobe.get_wardrobe_summary(user_id)
    print(f"Wardrobe Summary: {summary}")
    
    # Get items by category
    tshirts = pipeline.wardrobe.get_items_by_category(user_id, "tshirts")
    print(f"\nT-shirts in wardrobe: {len(tshirts)}")
    
    # Search by filters
    black_solid = pipeline.wardrobe.search_items(
        user_id,
        {"color": "black", "pattern": "solid"}
    )
    print(f"\nBlack solid items: {len(black_solid)}")

if __name__ == "__main__":
    print("FitSense Module 1 - Example Usage\n")
    print("="*60)
    print("Note: Update image_path in example_basic_usage() with your image")
    print("="*60 + "\n")
    
    # Uncomment to run examples
    # example_basic_usage()
    # example_wardrobe_queries()
