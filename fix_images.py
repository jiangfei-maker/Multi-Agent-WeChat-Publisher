import os
from PIL import Image

def fix_images():
    image_dir = os.path.join("data", "images")
    files = [f for f in os.listdir(image_dir) if f.endswith(".jpg")]
    
    for filename in files:
        filepath = os.path.join(image_dir, filename)
        try:
            with Image.open(filepath) as img:
                print(f"Processing {filename}: Format={img.format}, Mode={img.mode}")
                
                # Convert to RGB (standard JPG)
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Save as pure JPG
                img.save(filepath, 'JPEG', quality=95)
                print(f"Fixed and saved {filename}")
                
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            # If image is corrupt, maybe delete it so we know? 
            # But better to leave it and maybe try to redownload later if needed.

if __name__ == "__main__":
    fix_images()
