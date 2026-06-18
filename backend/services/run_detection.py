import subprocess
import os
import sys
import json

# Path to ML model scripts
ML_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../ml_model"))

def run_video_detection():
    """Run video detection and return JSON data"""
    try:
        # Run the detection script
        script_path = os.path.join(ML_PATH, "detect_video.py")
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True,
            check=True
        )
        
        # Read the generated JSON file
        json_path = os.path.join(ML_PATH, "detection_output.json")
        
        if os.path.exists(json_path):
            with open(json_path, "r") as f:
                data = json.load(f)
            return data
        else:
            return {"error": "Detection output file not found"}
            
    except subprocess.CalledProcessError as e:
        return {"error": f"Detection failed: {e.stderr}"}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}

def run_live_detection():
    try:
        script_path = os.path.join(ML_PATH, "detect_live.py")
        subprocess.run([sys.executable, script_path], check=True)
        json_path = os.path.join(ML_PATH, "live_detection_output.json")
        if os.path.exists(json_path):
            with open(json_path, "r") as f:
                data = json.load(f)
            return data
        return {"error": "No detection data found"}
    except subprocess.CalledProcessError as e:
        return {"error": f"Live detection script error: {e}"}
    except Exception as e:
        return {"error": str(e)}
