# Traffic Watch - AI Detection Service

Python-based AI detection service using YOLO + EasyOCR that integrates with the Node.js backend.

## Setup

### 1. Install Python (if not already installed)
Download Python 3.9+ from https://www.python.org/downloads/

### 2. Create Virtual Environment
```bash
cd python-detector
python -m venv venv
```

### 3. Activate Virtual Environment
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

This will install:
- FastAPI (Python web framework)
- YOLO (object detection)
- EasyOCR (license plate reading)
- OpenCV (image processing)

### 5. Download YOLO Model
The YOLOv8 model will download automatically on first run.

## Usage

### Start the Detection Service
```bash
python detector.py
```

Server runs on `http://localhost:8000`

### Test Single Image Detection

**Using Python:**
```python
import requests

with open('test_image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/detect',
        files={'file': f},
        data={'location': 'Mumbai Highway', 'auto_save': 'true'}
    )
    print(response.json())
```

**Using cURL:**
```bash
curl -X POST "http://localhost:8000/detect" \
  -F "file=@test_image.jpg" \
  -F "location=Mumbai Highway" \
  -F "auto_save=true"
```

### Batch Process Dataset

1. Create `dataset` folder and add images
2. Run batch processor:
```bash
python batch_processor.py
```

## API Endpoints

### POST /detect
Detect violations from a single image

**Parameters:**
- `file` (required): Image file
- `location` (optional): Location string
- `auto_save` (optional): Boolean, auto-save to database

**Response:**
```json
{
  "success": true,
  "vehicle_number": "MH12AB1234",
  "ocr_confidence": 89.5,
  "violation_type": "no_helmet",
  "detection_confidence": 92.3,
  "location": "Mumbai Highway",
  "fine_amount": 300,
  "description": "Potential helmet violation detected",
  "saved_to_database": true,
  "database_id": 15
}
```

### POST /batch-detect
Process multiple images at once

### GET /
Health check and service info

## Integration with Node.js Backend

The Python detector automatically sends detected violations to the Node.js backend API at `http://localhost:3000/api/violations`.

Make sure your Node.js server is running before starting the detector service.

## Workflow

1. **Start Node.js Backend** (port 3000)
   ```bash
   npm run dev
   ```

2. **Start Python Detector** (port 8000)
   ```bash
   python detector.py
   ```

3. **Upload images** via:
   - Python API directly
   - Batch processor script
   - Dashboard upload (future feature)

4. **View results** in dashboard at `http://localhost:3000`

## Notes

- YOLO detection is simplified for demo. For production, train custom models for specific violations.
- OCR works best with clear, front-facing license plates.
- For better accuracy, use YOLOv8m or YOLOv8l models (larger but more accurate).
- Enable GPU support by setting `gpu=True` in EasyOCR initialization.

## Customization

Edit `detector.py` to:
- Add custom violation detection logic
- Improve OCR patterns for your region
- Adjust confidence thresholds
- Add more sophisticated helmet/seatbelt detection
