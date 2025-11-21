"""
Download sample traffic images for testing
"""
import requests
from PIL import Image
import io

def download_sample_image():
    """Download a sample car image"""
    try:
        # Using a placeholder image service
        print("📥 Downloading sample traffic image...")
        
        # Create a realistic test image with a car
        from PIL import ImageDraw, ImageFont
        
        img = Image.new('RGB', (800, 600), color=(100, 150, 200))
        draw = ImageDraw.Draw(img)
        
        # Draw a simple car shape
        # Car body
        draw.rectangle([250, 300, 550, 450], fill=(200, 50, 50), outline=(100, 25, 25), width=3)
        # Windows
        draw.rectangle([270, 310, 370, 380], fill=(150, 200, 255))
        draw.rectangle([430, 310, 530, 380], fill=(150, 200, 255))
        # Wheels
        draw.ellipse([270, 420, 330, 480], fill=(40, 40, 40), outline=(0, 0, 0), width=2)
        draw.ellipse([470, 420, 530, 480], fill=(40, 40, 40), outline=(0, 0, 0), width=2)
        
        # License plate area
        draw.rectangle([350, 440, 450, 470], fill=(255, 255, 255), outline=(0, 0, 0), width=2)
        draw.text((360, 445), "MH12AB1234", fill=(0, 0, 0))
        
        # Road
        draw.rectangle([0, 500, 800, 600], fill=(60, 60, 60))
        
        # Save
        img.save('dataset/sample_car.jpg', 'JPEG')
        print("✅ Sample image created: dataset/sample_car.jpg")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating sample image: {e}")
        return False

if __name__ == "__main__":
    import os
    os.makedirs('dataset', exist_ok=True)
    download_sample_image()
