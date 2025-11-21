"""
Download real traffic images from the internet for testing
"""
import requests
import os
from pathlib import Path

def download_image(url, filename):
    """Download an image from URL"""
    try:
        print(f"📥 Downloading {filename}...")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        filepath = f'dataset/{filename}'
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        print(f"✅ Downloaded: {filename} ({len(response.content)} bytes)")
        return True
    except Exception as e:
        print(f"❌ Failed to download {filename}: {e}")
        return False

def main():
    # Create dataset directory
    os.makedirs('dataset', exist_ok=True)
    
    # Real traffic images from publicly available sources
    images = [
        # Cars on road
        {
            'url': 'https://images.unsplash.com/photo-1449965408869-eaa3f722e40d?w=800&q=80',
            'name': 'car_traffic_1.jpg'
        },
        {
            'url': 'https://images.unsplash.com/photo-1486299267070-83823f5448dd?w=800&q=80',
            'name': 'car_traffic_2.jpg'
        },
        {
            'url': 'https://images.unsplash.com/photo-1502877338535-766e1452684a?w=800&q=80',
            'name': 'car_highway.jpg'
        },
        # Motorcycles/Bikes
        {
            'url': 'https://images.unsplash.com/photo-1558981852-426c6c22a060?w=800&q=80',
            'name': 'bike_rider_1.jpg'
        },
        {
            'url': 'https://images.unsplash.com/photo-1568772585407-9361f9bf3a87?w=800&q=80',
            'name': 'bike_rider_2.jpg'
        },
        # Traffic scenes
        {
            'url': 'https://images.unsplash.com/photo-1509883675179-f9499f59ee56?w=800&q=80',
            'name': 'traffic_road.jpg'
        },
        {
            'url': 'https://images.unsplash.com/photo-1464219789935-c2d9d9aba644?w=800&q=80',
            'name': 'street_traffic.jpg'
        },
        {
            'url': 'https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?w=800&q=80',
            'name': 'car_road.jpg'
        }
    ]
    
    print("🚗 Downloading real traffic images...\n")
    
    successful = 0
    for img in images:
        if download_image(img['url'], img['name']):
            successful += 1
    
    print(f"\n✅ Successfully downloaded {successful}/{len(images)} images")
    print(f"📁 Images saved to: {os.path.abspath('dataset')}")
    print("\n🎯 Ready to process! Run: python batch_processor.py")

if __name__ == "__main__":
    main()
