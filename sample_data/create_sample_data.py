import os
import io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter


def create_authentic_sample(filepath: str):
    """
    Creates a synthetic authentic image with uniform JPEG compression characteristics.
    """
    width, height = 600, 400
    img = Image.new('RGB', (width, height), color=(240, 242, 245))
    draw = ImageDraw.Draw(img)

    # Draw street scene elements
    draw.rectangle([0, 250, 600, 400], fill=(70, 75, 80)) # Road
    draw.line([0, 325, 600, 325], fill=(255, 215, 0), width=4) # Double yellow line
    draw.rectangle([50, 180, 220, 260], fill=(220, 50, 50)) # Red car
    draw.ellipse([70, 240, 100, 270], fill=(20, 20, 20)) # Wheel 1
    draw.ellipse([170, 240, 200, 270], fill=(20, 20, 20)) # Wheel 2
    
    draw.rectangle([350, 190, 480, 260], fill=(50, 100, 220)) # Blue car
    draw.ellipse([370, 240, 400, 270], fill=(20, 20, 20))
    draw.ellipse([450, 240, 480, 270], fill=(20, 20, 20))

    # Add text label
    draw.text((20, 20), "CAMERA 04 - MAIN ST. INTERSECTION", fill=(40, 40, 40))
    draw.text((20, 40), "2026-08-25 14:32:05 UTC", fill=(80, 80, 80))

    # Save cleanly once at JPEG 95 quality
    img.save(filepath, 'JPEG', quality=95)
    print(f"Created authentic sample: {filepath}")


def create_spliced_sample(filepath: str):
    """
    Creates a spliced/tampered sample image by combining two images saved with drastically different
    JPEG compression histories and noise distributions to trigger Error Level Analysis (ELA) anomalies.
    """
    width, height = 600, 400
    
    # 1. Base Image (Saved at low JPEG quality 65)
    base_img = Image.new('RGB', (width, height), color=(230, 235, 240))
    draw = ImageDraw.Draw(base_img)
    draw.rectangle([0, 250, 600, 400], fill=(60, 65, 70))
    draw.rectangle([80, 180, 250, 260], fill=(200, 40, 40))
    draw.text((20, 20), "SECURITY FEED - PARKING STRUCTURE", fill=(30, 30, 30))
    
    buf = io.BytesIO()
    base_img.save(buf, 'JPEG', quality=65)
    buf.seek(0)
    base_compressed = Image.open(buf).convert('RGB')

    # 2. Spliced patch (Separate image generated with high noise & saved at quality 98)
    patch_size = (140, 120)
    patch = Image.new('RGB', patch_size, color=(255, 255, 255))
    p_draw = ImageDraw.Draw(patch)
    p_draw.rectangle([10, 10, 130, 110], fill=(20, 180, 50)) # Spliced intruder object/figure
    p_draw.text((20, 30), "[ADDED OBJECT]", fill=(255, 255, 255))
    
    # Add localized high-frequency noise
    patch_np = np.array(patch)
    noise = np.random.randint(-40, 40, patch_np.shape, dtype='int16')
    patch_noisy = np.clip(patch_np.astype('int16') + noise, 0, 255).astype('uint8')
    patch_img = Image.fromarray(patch_noisy)

    p_buf = io.BytesIO()
    patch_img.save(p_buf, 'JPEG', quality=98)
    p_buf.seek(0)
    patch_compressed = Image.open(p_buf).convert('RGB')

    # 3. Paste patch onto base image
    spliced_img = base_compressed.copy()
    spliced_img.paste(patch_compressed, (380, 160))

    # Save final composite
    spliced_img.save(filepath, 'JPEG', quality=90)
    print(f"Created spliced sample: {filepath}")


if __name__ == "__main__":
    out_dir = os.path.dirname(os.path.abspath(__file__))
    create_authentic_sample(os.path.join(out_dir, "authentic_accident.jpg"))
    create_spliced_sample(os.path.join(out_dir, "spliced_crime_scene.jpg"))
