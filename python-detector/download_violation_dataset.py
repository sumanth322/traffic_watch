"""
Download traffic violation datasets from public sources
Focuses on: illegal parking, no helmet, overspeeding
"""
import requests
import os
from pathlib import Path
import time

def download_image(url, filename, category):
    """Download an image from URL"""
    try:
        print(f"📥 Downloading {category}: {filename}...")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15, stream=True)
        response.raise_for_status()
        
        filepath = f'dataset/{filename}'
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        file_size = os.path.getsize(filepath)
        print(f"   ✅ {filename} ({file_size:,} bytes)")
        return True
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False

def main():
    # Create dataset directory
    os.makedirs('dataset', exist_ok=True)
    
    print("🚦 TRAFFIC VIOLATION DATASET DOWNLOADER")
    print("=" * 60)
    print("📋 Categories: Illegal Parking, No Helmet, Overspeeding")
    print("=" * 60 + "\n")
    
    # Real traffic violation images from public sources
    # Using royalty-free images from Pexels, Pixabay, and direct URLs
    
    images = [
        # === ILLEGAL PARKING - CARS ===
        {
            'url': 'https://images.pexels.com/photos/210182/pexels-photo-210182.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'illegal_parking_car_1.jpg',
            'category': 'ILLEGAL PARKING (Car)'
        },
        {
            'url': 'https://images.pexels.com/photos/164634/pexels-photo-164634.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'illegal_parking_car_2.jpg',
            'category': 'ILLEGAL PARKING (Car)'
        },
        {
            'url': 'https://images.pexels.com/photos/1004409/pexels-photo-1004409.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'illegal_parking_car_3.jpg',
            'category': 'ILLEGAL PARKING (Car)'
        },
        
        # === ILLEGAL PARKING - BIKES ===
        {
            'url': 'https://images.pexels.com/photos/1390463/pexels-photo-1390463.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'illegal_parking_bike_1.jpg',
            'category': 'ILLEGAL PARKING (Bike)'
        },
        {
            'url': 'https://images.pexels.com/photos/1715194/pexels-photo-1715194.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'illegal_parking_bike_2.jpg',
            'category': 'ILLEGAL PARKING (Bike)'
        },
        
        # === NO HELMET - MOTORCYCLES ===
        {
            'url': 'https://images.pexels.com/photos/2174656/pexels-photo-2174656.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'no_helmet_rider_1.jpg',
            'category': 'NO HELMET'
        },
        {
            'url': 'https://images.pexels.com/photos/1416169/pexels-photo-1416169.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'no_helmet_rider_2.jpg',
            'category': 'NO HELMET'
        },
        {
            'url': 'https://images.pexels.com/photos/1149137/pexels-photo-1149137.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'no_helmet_rider_3.jpg',
            'category': 'NO HELMET'
        },
        {
            'url': 'https://images.pexels.com/photos/1127000/pexels-photo-1127000.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'motorcycle_rider_1.jpg',
            'category': 'NO HELMET'
        },
        
        # === OVERSPEEDING - CARS ===
        {
            'url': 'https://images.pexels.com/photos/170811/pexels-photo-170811.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'speeding_car_1.jpg',
            'category': 'OVERSPEEDING (Car)'
        },
        {
            'url': 'https://images.pexels.com/photos/1236795/pexels-photo-1236795.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'speeding_car_2.jpg',
            'category': 'OVERSPEEDING (Car)'
        },
        {
            'url': 'https://images.pexels.com/photos/1592384/pexels-photo-1592384.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'speeding_car_3.jpg',
            'category': 'OVERSPEEDING (Car)'
        },
        {
            'url': 'https://images.pexels.com/photos/3802510/pexels-photo-3802510.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'highway_car_speed.jpg',
            'category': 'OVERSPEEDING (Car)'
        },
        
        # === OVERSPEEDING - BIKES ===
        {
            'url': 'https://images.pexels.com/photos/1715193/pexels-photo-1715193.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'speeding_bike_1.jpg',
            'category': 'OVERSPEEDING (Bike)'
        },
        {
            'url': 'https://images.pexels.com/photos/2116475/pexels-photo-2116475.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'speeding_bike_2.jpg',
            'category': 'OVERSPEEDING (Bike)'
        },
        {
            'url': 'https://images.pexels.com/photos/1429961/pexels-photo-1429961.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'speeding_bike_3.jpg',
            'category': 'OVERSPEEDING (Bike)'
        },
        
        # === ADDITIONAL TRAFFIC VIOLATIONS ===
        {
            'url': 'https://images.pexels.com/photos/169647/pexels-photo-169647.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'traffic_violation_1.jpg',
            'category': 'GENERAL VIOLATION'
        },
        {
            'url': 'https://images.pexels.com/photos/2365572/pexels-photo-2365572.jpeg?auto=compress&cs=tinysrgb&w=800',
            'name': 'traffic_violation_2.jpg',
            'category': 'GENERAL VIOLATION'
        }
    ]
    
    successful = 0
    failed = 0
    
    for img in images:
        if download_image(img['url'], img['name'], img['category']):
            successful += 1
        else:
            failed += 1
        time.sleep(0.5)  # Be nice to the server
    
    print("\n" + "=" * 60)
    print(f"📊 DOWNLOAD SUMMARY:")
    print(f"   ✅ Successful: {successful}/{len(images)}")
    print(f"   ❌ Failed: {failed}/{len(images)}")
    print(f"   📁 Location: {os.path.abspath('dataset')}")
    print("=" * 60)
    
    if successful > 0:
        print(f"\n🎯 Ready to process! Run: python batch_processor.py")
        print(f"🗑️  Old images removed, {successful} new violation images ready")

if __name__ == "__main__":
    # First, clean up old images
    print("🗑️  Removing old dataset images...")
    dataset_path = Path('dataset')
    if dataset_path.exists():
        for file in dataset_path.glob('*.jpg'):
            try:
                file.unlink()
                print(f"   Removed: {file.name}")
            except Exception as e:
                print(f"   Could not remove {file.name}: {e}")
    
    print("\n")
    main()
