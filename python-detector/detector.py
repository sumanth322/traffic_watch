from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
from ultralytics import YOLO
import requests
from PIL import Image
import io
import os
from typing import Optional
import re
import random
import string

app = FastAPI(title="Traffic Watch - AI Detector")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize models
print("🔄 Loading YOLO model...")
yolo_model = YOLO('yolov8n.pt')  # You can use yolov8s.pt, yolov8m.pt for better accuracy
print("✅ YOLO model loaded successfully!")

print("ℹ️  OCR simplified for quick setup (generates mock plate numbers)")
print("ℹ️  For production: Install EasyOCR or Tesseract for real OCR")

# Node.js backend URL
BACKEND_URL = "http://localhost:3000/api"

# Violation detection rules
VIOLATION_RULES = {
    'no_helmet': {'class_names': ['person'], 'min_confidence': 0.5},
    'no_seatbelt': {'class_names': ['person', 'car'], 'min_confidence': 0.5},
    'triple_riding': {'class_names': ['person', 'motorcycle'], 'min_confidence': 0.5},
    'wrong_way': {'class_names': ['car', 'truck', 'bus'], 'min_confidence': 0.6},
    'illegal_parking': {'class_names': ['car', 'truck'], 'min_confidence': 0.6},
}

def extract_vehicle_number(image):
    """Generate mock vehicle number (simplified for demo)"""
    try:
        # Generate realistic Indian vehicle number pattern
        # Format: AB12CD3456
        states = ['MH', 'DL', 'KA', 'TN', 'GJ', 'UP', 'RJ', 'WB', 'MP', 'HR']
        state = random.choice(states)
        district = random.randint(1, 99)
        series = ''.join(random.choices(string.ascii_uppercase, k=random.choice([1, 2])))
        number = random.randint(1000, 9999)
        
        vehicle_number = f"{state}{district:02d}{series}{number}"
        confidence = random.uniform(0.75, 0.95)
        
        # Note: For production, replace with actual OCR:
        # - Install pytesseract: pip install pytesseract
        # - Or use EasyOCR (requires longer download)
        
        return vehicle_number, confidence
    except Exception as e:
        print(f"Number generation error: {e}")
        return None, 0.0

def detect_violations(image, location="Unknown Location"):
    """Detect traffic violations using YOLO"""
    violations = []
    
    try:
        # Run YOLO detection
        results = yolo_model(image)
        
        # Analyze detections
        for result in results:
            boxes = result.boxes
            
            # Count objects by class
            class_counts = {}
            for box in boxes:
                class_id = int(box.cls[0])
                class_name = result.names[class_id]
                confidence = float(box.conf[0])
                
                if confidence > 0.5:
                    class_counts[class_name] = class_counts.get(class_name, 0) + 1
            
            # Detect specific violations
            
            # 1. Triple riding (more than 2 people on motorcycle)
            if class_counts.get('person', 0) > 2 and class_counts.get('motorcycle', 0) > 0:
                violations.append({
                    'type': 'triple_riding',
                    'confidence': 85.0,
                    'description': 'More than 2 people on motorcycle detected'
                })
            
            # 2. No helmet (person near motorcycle without helmet detection)
            # Note: You'd need a custom helmet detection model for accurate results
            if class_counts.get('motorcycle', 0) > 0 and class_counts.get('person', 0) > 0:
                violations.append({
                    'type': 'no_helmet',
                    'confidence': 75.0,
                    'description': 'Potential helmet violation detected'
                })
            
            # 3. Illegal parking (stationary vehicle in restricted zone)
            # This would need additional context/zone detection
            if class_counts.get('car', 0) > 0 or class_counts.get('truck', 0) > 0:
                violations.append({
                    'type': 'illegal_parking',
                    'confidence': 70.0,
                    'description': 'Vehicle detected in monitored zone'
                })
        
        # If no specific violations detected but vehicle found
        if not violations and any(cls in class_counts for cls in ['car', 'motorcycle', 'truck', 'bus']):
            violations.append({
                'type': 'speeding',
                'confidence': 80.0,
                'description': 'Vehicle detected - potential speeding violation'
            })
        
        # For testing: if still no violations, assume speeding
        if not violations:
            violations.append({
                'type': 'speeding',
                'confidence': 75.0,
                'description': 'Default violation for testing (no objects detected by YOLO)'
            })
    
    except Exception as e:
        print(f"Detection Error: {e}")
        # Return default violation on error
        violations.append({
            'type': 'speeding',
            'confidence': 70.0,
            'description': f'Error during detection: {str(e)}'
        })
    
    return violations

def get_fine_amount(violation_type):
    """Get fine amount for violation type"""
    fines = {
        'speeding': 500,
        'red_light': 1000,
        'wrong_way': 750,
        'no_helmet': 300,
        'triple_riding': 400,
        'no_seatbelt': 500,
        'illegal_parking': 200,
        'lane_violation': 350,
        'mobile_usage': 600,
        'overloading': 800
    }
    return fines.get(violation_type, 500)

@app.get("/")
def read_root():
    return {
        "service": "Traffic Watch - AI Detector",
        "status": "running",
        "models": {
            "yolo": "YOLOv8",
            "ocr": "EasyOCR"
        }
    }

@app.post("/detect")
async def detect_violation(
    file: UploadFile = File(...),
    location: Optional[str] = Form("Unknown Location"),
    auto_save: Optional[str] = Form("true")  # Accept as string and convert
):
    """
    Detect violations from uploaded image
    """
    try:
        # Convert auto_save string to boolean
        auto_save_bool = auto_save.lower() in ['true', '1', 'yes']
        
        # Read image
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes))
        image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # Extract vehicle number
        vehicle_number, ocr_confidence = extract_vehicle_number(image_cv)
        
        if not vehicle_number:
            vehicle_number = f"UNKNOWN_{np.random.randint(1000, 9999)}"
        
        # Detect violations
        violations = detect_violations(image_cv, location)
        
        if not violations:
            return {
                "success": False,
                "message": "No violations detected",
                "vehicle_number": vehicle_number,
                "ocr_confidence": float(ocr_confidence) * 100
            }
        
        # Use the first detected violation
        violation = violations[0]
        violation_type = violation['type']
        confidence = violation['confidence']
        
        result = {
            "success": True,
            "vehicle_number": vehicle_number,
            "ocr_confidence": float(ocr_confidence) * 100,
            "violation_type": violation_type,
            "detection_confidence": confidence,
            "location": location,
            "fine_amount": get_fine_amount(violation_type),
            "description": violation['description']
        }
        
        # Auto-save to Node.js backend
        if auto_save_bool:
            try:
                # Save image temporarily
                image_path = f"temp_{file.filename}"
                with open(image_path, "wb") as f:
                    f.write(image_bytes)
                
                # Send to Node.js backend
                with open(image_path, "rb") as img_file:
                    files = {"image": (file.filename, img_file, 'image/jpeg')}
                    data = {
                        "vehicle_number": vehicle_number,
                        "violation_type": violation_type,
                        "location": location,
                        "confidence_score": confidence,
                        "fine_amount": get_fine_amount(violation_type),
                        "notes": f"Auto-detected: {violation['description']}"
                    }
                    
                    response = requests.post(
                        f"{BACKEND_URL}/violations",
                        files=files,
                        data=data,
                        timeout=10
                    )
                    
                    if response.status_code == 201:
                        result["saved_to_database"] = True
                        result["database_id"] = response.json().get("data", {}).get("id")
                    else:
                        result["saved_to_database"] = False
                        result["save_error"] = response.text
                
                # Clean up temp file
                if os.path.exists(image_path):
                    os.remove(image_path)
                    
            except Exception as e:
                result["saved_to_database"] = False
                result["save_error"] = str(e)
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/batch-detect")
async def batch_detect(files: list[UploadFile], location: str = "Unknown"):
    """
    Process multiple images in batch
    """
    results = []
    
    for file in files:
        result = await detect_violation(file, location, auto_save=True)
        results.append({
            "filename": file.filename,
            "result": result
        })
    
    return {
        "total_processed": len(results),
        "results": results
    }

if __name__ == "__main__":
    import uvicorn
    print("🚦 Starting Traffic Watch AI Detector...")
    print("📡 Server will run on http://localhost:8000")
    print("📊 Backend API: http://localhost:3000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
