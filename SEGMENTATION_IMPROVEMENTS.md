# Segmentation Improvements

## Problems Fixed

### 1. **T-shirt Segmentation Including Head/Arms**
   - **Problem**: T-shirt segmentation was including person's head, neck, and arms
   - **Solution**: 
     - Improved bounding box calculation to exclude head area (starts 18% down from top)
     - Added mask refinement to remove top 20% and side 15% regions
     - Enhanced skin tone detection to remove exposed skin areas

### 2. **Inconsistent Segmentation Results**
   - **Problem**: Segmentation results varied between runs
   - **Solution**:
     - Added point prompts to guide SAM (center of clothing region)
     - Use multiple mask outputs and select the best one (highest score)
     - Category-specific center point adjustments

### 3. **Shoes Segmentation Issues**
   - **Problem**: Shoes sometimes included pants or other areas
   - **Solution**:
     - Better bounding box for shoes (bottom 15% only)
     - Remove top 10% of shoe region to exclude pants

## Key Improvements

### 1. **Better Bounding Boxes** (`detection.py`)
   - **T-shirt**: Starts below head (18% from top), ends at waist (50%)
   - **Jeans**: From waist (50%) to ankles (85%), excludes feet
   - **Shoes**: Bottom 15% only, narrower width

### 2. **Enhanced SAM Segmentation** (`segmentation.py`)
   - **Point Prompts**: Uses center point of clothing region as positive prompt
   - **Multi-mask Selection**: Generates 3 masks, picks the best one
   - **Category-aware**: Adjusts center point based on clothing type

### 3. **Mask Refinement** (`segmentation.py`)
   - **Skin Detection**: Removes skin-colored pixels using HSV color space
   - **Region Removal**: 
     - T-shirt: Removes top 20% (head/neck) and sides 15% (arms)
     - Shoes: Removes top 10% (pants overlap)
   - **Morphological Operations**: Cleans up mask with closing/opening operations
   - **Validation**: Ensures mask is not too small (minimum 100 pixels)

## Usage

The improvements are automatic - just run the pipeline as before:

```bash
python main.py --image D:\download.jpg --user_id test_user
```

The segmentation should now:
- ✅ Exclude head/neck from t-shirt
- ✅ Exclude arms from t-shirt
- ✅ Focus on actual clothing items only
- ✅ Produce consistent results

## Technical Details

### Skin Detection
- Uses HSV color space for better skin tone detection
- Handles various skin tones (light to dark)
- Removes detected skin pixels from clothing mask

### Mask Refinement Process
1. Crop to bounding box region
2. Detect and remove skin tones
3. Remove category-specific unwanted regions
4. Apply morphological operations (close + open)
5. Validate mask size
6. Merge back into full image mask

### Point Prompt Strategy
- **T-shirt**: Center point at 60% down from top (avoids head)
- **Jeans**: Center point at 50% (middle of region)
- **Shoes**: Center point at 50% (middle of foot area)

## Future Improvements

1. **Pose Estimation**: Use pose keypoints to better define clothing regions
2. **Deep Learning Refinement**: Train a model to refine masks
3. **Edge Detection**: Use edge detection to better separate clothing from background
4. **Color-based Segmentation**: Use clothing color to refine masks further
