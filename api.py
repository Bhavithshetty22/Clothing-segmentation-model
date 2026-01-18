"""FastAPI REST API for FitSense Module 1"""

from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
from pathlib import Path
import shutil
from typing import Optional
from pipeline import OutfitProcessingPipeline
import config

app = FastAPI(
    title="FitSense Module 1 API",
    description="Digital Wardrobe from Outfit Image",
    version="1.0.0"
)

# Initialize pipeline (lazy loading)
pipeline: Optional[OutfitProcessingPipeline] = None

def get_pipeline():
    """Lazy initialization of pipeline"""
    global pipeline
    if pipeline is None:
        pipeline = OutfitProcessingPipeline()
    return pipeline

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "FitSense Module 1 API",
        "version": "1.0.0",
        "endpoints": {
            "POST /upload-outfit": "Upload outfit image and process",
            "GET /wardrobe/{user_id}": "Get user's wardrobe",
            "GET /wardrobe/{user_id}/summary": "Get wardrobe summary"
        }
    }

@app.post("/upload-outfit")
async def upload_outfit(
    file: UploadFile = File(...),
    user_id: str = Form(default="default_user")
):
    """
    Upload an outfit image and process it through the pipeline
    
    Args:
        file: Outfit image file
        user_id: User identifier
        
    Returns:
        Processing results
    """
    try:
        # Save uploaded file
        upload_path = config.UPLOAD_DIR / file.filename
        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process through pipeline
        pipeline = get_pipeline()
        results = pipeline.process_outfit(
            str(upload_path),
            user_id,
            save_segmented=True
        )
        
        return JSONResponse(content={
            "success": True,
            "message": "Outfit processed successfully",
            "results": {
                "user_id": results["user_id"],
                "detections": results["detections"],
                "items_classified": len(results["classified_items"]),
                "items_added": len(results["wardrobe_updates"]),
                "wardrobe_summary": results["wardrobe_summary"]
            }
        })
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )

@app.get("/wardrobe/{user_id}")
async def get_wardrobe(user_id: str):
    """
    Get user's complete wardrobe
    
    Args:
        user_id: User identifier
        
    Returns:
        User's wardrobe data
    """
    try:
        pipeline = get_pipeline()
        wardrobe = pipeline.wardrobe.get_user_wardrobe(user_id)
        return JSONResponse(content={
            "success": True,
            "wardrobe": wardrobe
        })
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )

@app.get("/wardrobe/{user_id}/summary")
async def get_wardrobe_summary(user_id: str):
    """
    Get wardrobe summary statistics
    
    Args:
        user_id: User identifier
        
    Returns:
        Wardrobe summary
    """
    try:
        pipeline = get_pipeline()
        summary = pipeline.wardrobe.get_wardrobe_summary(user_id)
        return JSONResponse(content={
            "success": True,
            "summary": summary
        })
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )

@app.get("/wardrobe/{user_id}/search")
async def search_wardrobe(
    user_id: str,
    color: Optional[str] = None,
    pattern: Optional[str] = None,
    category: Optional[str] = None
):
    """
    Search wardrobe items by filters
    
    Args:
        user_id: User identifier
        color: Filter by color
        pattern: Filter by pattern
        category: Filter by category
        
    Returns:
        Matching items
    """
    try:
        pipeline = get_pipeline()
        
        filters = {}
        if color:
            filters["color"] = color
        if pattern:
            filters["pattern"] = pattern
        
        items = pipeline.wardrobe.search_items(user_id, filters)
        
        # Filter by category if specified
        if category:
            items = [item for item in items if category in item.get("image", "")]
        
        return JSONResponse(content={
            "success": True,
            "count": len(items),
            "items": items
        })
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
