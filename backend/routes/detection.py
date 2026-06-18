from fastapi import APIRouter, HTTPException
from services.run_detection import run_video_detection, run_live_detection

router = APIRouter(prefix="/detect")

@router.get("/video")
def detect_video():
    """Run video detection and return results"""
    try:
        output = run_video_detection()
        
        if "error" in output:
            raise HTTPException(status_code=500, detail=output["error"])
            
        return {"status": "success", "output": output}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video detection failed: {str(e)}")

@router.get("/live")
def detect_live():
    """Run live camera detection and return results"""
    try:
        output = run_live_detection()
        
        if "error" in output:
            raise HTTPException(status_code=500, detail=output["error"])
            
        return {"status": "success", "output": output}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Live detection failed: {str(e)}")
