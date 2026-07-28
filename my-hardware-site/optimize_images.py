"""Batch optimize product images: resize, compress JPEG, generate WebP."""
import os
import sys
from pathlib import Path
from PIL import Image

ASSETS_DIR = Path(r"E:\my-hardware-site\assets\images")
MAX_DIM = 1600
JPEG_QUALITY = 80
WEBP_QUALITY = 80

def optimize_image(filepath: Path):
    """Resize and compress a single image, generate WebP copy."""
    try:
        img = Image.open(filepath)
        # Convert to RGB if needed (RGBA, P, etc.)
        if img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGBA")
        
        # Resize if larger than MAX_DIM on longest side
        w, h = img.size
        if max(w, h) > MAX_DIM:
            ratio = MAX_DIM / max(w, h)
            new_size = (int(w * ratio), int(h * ratio))
            # Use LANCZOS for high-quality downscaling
            img_resized = img.resize(new_size, Image.LANCZOS)
        else:
            img_resized = img
        
        ext = filepath.suffix.lower()
        
        if ext in (".jpg", ".jpeg"):
            # Overwrite with compressed JPEG
            if img_resized.mode == "RGBA":
                # JPEG doesn't support alpha, flatten to white bg
                background = Image.new("RGB", img_resized.size, (255, 255, 255))
                background.paste(img_resized, mask=img_resized.split()[3])
                img_resized = background
            elif img_resized.mode != "RGB":
                img_resized = img_resized.convert("RGB")
            img_resized.save(filepath, "JPEG", quality=JPEG_QUALITY, optimize=True)
            
            # Also generate WebP version
            webp_path = filepath.with_suffix(".webp")
            img.save(webp_path, "WEBP", quality=WEBP_QUALITY)
            
        elif ext == ".png":
            # Compress PNG
            img_resized.save(filepath, "PNG", optimize=True)
            # Generate WebP
            webp_path = filepath.with_suffix(".webp")
            img.save(webp_path, "WEBP", quality=WEBP_QUALITY)
        
        return True, filepath
    except Exception as e:
        return False, f"{filepath}: {e}"

def main():
    if not ASSETS_DIR.exists():
        print(f"Assets dir not found: {ASSETS_DIR}")
        sys.exit(1)
    
    # Collect all image files, skip "actual photo" subdirs (keep originals)
    image_files = []
    for root, dirs, files in os.walk(ASSETS_DIR):
        # Skip "actual photo" directories
        dirs[:] = [d for d in dirs if d.lower() != "actual photo"]
        for f in files:
            if f.lower().endswith((".jpg", ".jpeg", ".png")):
                image_files.append(Path(root) / f)
    
    print(f"Found {len(image_files)} images to optimize\n")
    
    success = 0
    failed = 0
    
    for i, fp in enumerate(image_files, 1):
        orig_size = fp.stat().st_size
        ok, result = optimize_image(fp)
        if ok:
            new_size = fp.stat().st_size
            reduction = (1 - new_size / orig_size) * 100 if orig_size > 0 else 0
            print(f"[{i}/{len(image_files)}] {fp.name}: {orig_size//1024}KB -> {new_size//1024}KB ({reduction:.0f}% smaller)")
            success += 1
        else:
            print(f"[{i}/{len(image_files)}] FAILED: {result}")
            failed += 1
    
    print(f"\nDone. {success} optimized, {failed} failed.")

if __name__ == "__main__":
    main()
