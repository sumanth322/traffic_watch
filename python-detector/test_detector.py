"""
Quick test of the detector service
"""
import requests
import time

DETECTOR_URL = "http://localhost:8000"

def test_health():
    """Test if detector is running"""
    try:
        response = requests.get(f"{DETECTOR_URL}/", timeout=5)
        print(f"✅ Detector service is running!")
        print(f"   Response: {response.json()}")
        return True
    except requests.exceptions.ConnectionError:
        print(f"❌ Detector service not running at {DETECTOR_URL}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_detect_with_sample():
    """Test detection with a simple image"""
    try:
        # Create a simple test image
        from PIL import Image, ImageDraw
        import io
        
        # Create a dummy image
        img = Image.new('RGB', (640, 480), color='white')
        draw = ImageDraw.Draw(img)
        draw.rectangle([100, 100, 300, 200], fill='blue')
        draw.text((150, 140), "Test Vehicle", fill='white')
        
        # Save to bytes
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        # Send to detector
        files = {'file': ('test.jpg', img_bytes, 'image/jpeg')}
        data = {'location': 'Test Location', 'auto_save': 'false'}
        
        response = requests.post(f"{DETECTOR_URL}/detect", files=files, data=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ Detection successful!")
            print(f"   Vehicle: {result.get('vehicle_number')}")
            print(f"   Violation: {result.get('violation_type')}")
            print(f"   Confidence: {result.get('detection_confidence')}%")
            print(f"   Fine: ₹{result.get('fine_amount')}")
            return True
        else:
            print(f"❌ Detection failed: {response.status_code}")
            print(f"   {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Test error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Traffic Watch Detector\n")
    print("=" * 60)
    
    # Test 1: Health check
    print("\n1️⃣ Testing health endpoint...")
    if not test_health():
        print("\n⚠️  Please start the detector service first:")
        print("   cd python-detector")
        print("   .\\venv\\Scripts\\python.exe detector.py")
        exit(1)
    
    # Test 2: Detection
    print("\n2️⃣ Testing detection with sample image...")
    test_detect_with_sample()
    
    print("\n" + "=" * 60)
    print("✅ Tests complete!")
