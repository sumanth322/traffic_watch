"""
Complete end-to-end test: Image → Detector → Database
"""
import requests
import time
import os

DETECTOR_URL = "http://localhost:8000"
BACKEND_URL = "http://localhost:3000/api"

def test_full_workflow():
    """Test complete workflow"""
    
    print("🧪 Traffic Watch - End-to-End Test\n")
    print("=" * 70)
    
    # Step 1: Check detector
    print("\n1️⃣ Checking detector service...")
    try:
        response = requests.get(f"{DETECTOR_URL}/", timeout=5)
        print(f"   ✅ Detector running: {response.json()['status']}")
    except:
        print(f"   ❌ Detector not running. Please start it first.")
        return False
    
    # Step 2: Check backend
    print("\n2️⃣ Checking Node.js backend...")
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        print(f"   ✅ Backend running: {response.json()['status']}")
    except:
        print(f"   ❌ Backend not running. Please start it with: npm run dev")
        return False
    
    # Step 3: Get current violation count
    print("\n3️⃣ Getting current violations count...")
    response = requests.get(f"{BACKEND_URL}/statistics/overview")
    before_count = response.json()['data']['total_violations']
    print(f"   📊 Current violations in database: {before_count}")
    
    # Step 4: Send test image to detector
    print("\n4️⃣ Sending test image to detector...")
    
    image_path = 'dataset/sample_car.jpg'
    if not os.path.exists(image_path):
        print(f"   ❌ Test image not found. Run: python create_sample.py")
        return False
    
    with open(image_path, 'rb') as f:
        files = {'file': ('car.jpg', f, 'image/jpeg')}
        data = {
            'location': 'Test Highway - Mumbai',
            'auto_save': 'true'
        }
        
        response = requests.post(
            f"{DETECTOR_URL}/detect",
            files=files,
            data=data,
            timeout=30
        )
    
    if response.status_code != 200:
        print(f"   ❌ Detection failed: {response.status_code}")
        print(f"   {response.text}")
        return False
    
    result = response.json()
    print(f"   ✅ Detection complete!")
    print(f"      • Vehicle: {result.get('vehicle_number', 'N/A')}")
    print(f"      • Violation: {result.get('violation_type', 'N/A')}")
    print(f"      • Confidence: {result.get('detection_confidence', 0):.1f}%")
    print(f"      • Fine: ₹{result.get('fine_amount', 0)}")
    print(f"      • Saved to DB: {result.get('saved_to_database', False)}")
    
    if result.get('saved_to_database'):
        print(f"      • Database ID: {result.get('database_id')}")
    
    # Step 5: Verify in database
    print("\n5️⃣ Verifying in database...")
    time.sleep(1)
    response = requests.get(f"{BACKEND_URL}/statistics/overview")
    after_count = response.json()['data']['total_violations']
    print(f"   📊 Violations after test: {after_count}")
    
    if after_count > before_count:
        print(f"   ✅ New violation added successfully! (+{after_count - before_count})")
    else:
        print(f"   ⚠️  No new violation added (might have failed to save)")
    
    # Step 6: Get recent violations
    print("\n6️⃣ Fetching recent violations...")
    response = requests.get(f"{BACKEND_URL}/violations?page=1&limit=5")
    violations = response.json()['data']
    
    if violations:
        latest = violations[0]
        print(f"   📋 Latest violation:")
        print(f"      • ID: {latest['id']}")
        print(f"      • Vehicle: {latest['vehicle_number']}")
        print(f"      • Type: {latest['violation_type']}")
        print(f"      • Location: {latest['location']}")
        print(f"      • Time: {latest['timestamp']}")
        print(f"      • Fine: ₹{latest['fine_amount']}")
    
    print("\n" + "=" * 70)
    print("✅ End-to-end test complete!\n")
    print("🌐 View dashboard at: http://localhost:3000")
    print("📡 Detector API docs: http://localhost:8000/docs")
    
    return True

if __name__ == "__main__":
    test_full_workflow()
