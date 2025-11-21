"""
Batch process images from a dataset folder
"""
import os
import requests
from pathlib import Path

DETECTOR_API = "http://localhost:8000/detect"
DATASET_FOLDER = "./dataset"  # Put your images here
LOCATION = "Mumbai Highway"

def process_dataset():
    """Process all images in dataset folder"""
    
    if not os.path.exists(DATASET_FOLDER):
        os.makedirs(DATASET_FOLDER)
        print(f"📁 Created {DATASET_FOLDER} folder. Add your images here.")
        return
    
    # Get all image files
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
    image_files = []
    
    for ext in image_extensions:
        image_files.extend(Path(DATASET_FOLDER).glob(f'*{ext}'))
        image_files.extend(Path(DATASET_FOLDER).glob(f'*{ext.upper()}'))
    
    if not image_files:
        print(f"❌ No images found in {DATASET_FOLDER}")
        return
    
    print(f"📊 Found {len(image_files)} images to process")
    print("-" * 60)
    
    processed = 0
    violations_found = 0
    
    for image_path in image_files:
        try:
            print(f"\n🔍 Processing: {image_path.name}")
            
            # Send to detector API
            with open(image_path, 'rb') as f:
                files = {'file': f}
                data = {
                    'location': LOCATION,
                    'auto_save': 'true'
                }
                
                response = requests.post(DETECTOR_API, files=files, data=data)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    if result.get('success'):
                        print(f"   ✅ Vehicle: {result['vehicle_number']}")
                        print(f"   🚨 Violation: {result['violation_type']}")
                        print(f"   📍 Confidence: {result['detection_confidence']:.1f}%")
                        print(f"   💰 Fine: ₹{result['fine_amount']}")
                        
                        if result.get('saved_to_database'):
                            print(f"   💾 Saved to database (ID: {result.get('database_id')})")
                            violations_found += 1
                        else:
                            print(f"   ⚠️  Not saved: {result.get('save_error', 'Unknown error')}")
                    else:
                        print(f"   ℹ️  {result.get('message', 'No violations detected')}")
                    
                    processed += 1
                else:
                    print(f"   ❌ Error: {response.status_code}")
                    
        except Exception as e:
            print(f"   ❌ Error processing {image_path.name}: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Summary:")
    print(f"   Total images processed: {processed}")
    print(f"   Violations detected and saved: {violations_found}")
    print(f"   Success rate: {(violations_found/processed*100):.1f}%" if processed > 0 else "   No images processed")
    print("=" * 60)

if __name__ == "__main__":
    print("🚦 Traffic Watch - Batch Image Processor")
    print("=" * 60)
    process_dataset()
