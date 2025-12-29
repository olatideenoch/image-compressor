from PIL import Image
from pathlib import Path

print(" ============= Welcome to Image Compressor | Compress your jpg/jpeg files with ease ============ \n")
print(" ============= Make sure the image format is in jpg/jpeg ============= \n\n")
input_image = str(input("Enter the name of the file you want to compress with the extension(e.g image.jpg): "))
output_image = str(input("Enter the name you want to save the compressed file with the extension(e.g compressed_image.jpg): "))
target_size= int(input("Enter the target size for the image in KB without the extension (e.g 20): "))
def compress_image_precise(
    input_path,
    output_path,
    target_size_kb,
    max_width=1000,         # Starting max width for resizing
    min_quality=30,         # Avoid too low quality
    quality_step=5,
    resize_step=0.9         # Reduce width by 10% each time
):
    img = Image.open(input_path)
    if img.mode in ("RGBA", "P", "CMYK"):
        img = img.convert("RGB")
    
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    best_path = None
    best_size = float('inf')  # Track the closest size >= target
    
    # Phase 1: Try different quality levels (no resizing)
    current_img = img.copy()
    for quality in range(95, min_quality - 1, -quality_step):
        current_img.save(output_path, "JPEG", quality=quality, optimize=True)
        size_kb = output_path.stat().st_size / 1024
        
        print(f"Quality {quality} → {size_kb:.1f} KB (original size)")
        
        # If we're under target, keep this as backup but stop quality reduction
        if size_kb < target_size_kb:
            print(f"   (Under target — saving as fallback)")
            if best_path is None or size_kb > (best_size / 1024): 
                best_path = output_path
                best_size = size_kb * 1024
            break  # No need to lower quality further
        
        # If we're in acceptable range (at or just above target), save and finish
        if size_kb <= target_size_kb * 1.1:  # Allow up to 10% over
            print(f"✅ Perfect! Final size: {size_kb:.1f} KB (quality {quality})")
            return str(output_path)
        
        best_path = output_path
        best_size = output_path.stat().st_size
    
    # Phase 2: Resize if still too big
    print("Quality alone not enough. Starting controlled resize...")
    width = img.width
    while width >= 300:
        height = int((width / img.width) * img.height)
        resized_img = img.resize((width, height), Image.LANCZOS)
        
        # Try multiple qualities on resized image for fine control
        for q in range(85, 50, -5):
            resized_img.save(output_path, "JPEG", quality=q, optimize=True)
            size_kb = output_path.stat().st_size / 1024
            
            print(f"   Resized {width}x{height}, Quality {q} → {size_kb:.1f} KB")
            
            if size_kb < target_size_kb:
                if best_path is None or abs(size_kb - target_size_kb) < abs((best_size / 1024) - target_size_kb):
                    best_path = output_path
                    best_size = output_path.stat().st_size
                break  # Stop lowering quality
            
            # Perfect or close enough above target
            if size_kb <= target_size_kb * 1.1:
                print(f"✅ Success! Final size: {size_kb:.1f} KB (resized to {width}x{height})")
                return str(output_path)
            
            # Still too big — update best
            best_path = output_path
            best_size = output_path.stat().st_size
        
        # Reduce size for next loop
        width = int(width * resize_step)
    
    # If we never hit the target, return the closest one (even if slightly under)
    final_size_kb = best_size / 1024
    print(f"Closest achieved: {final_size_kb:.1f} KB")
    output_path.write_bytes(Path(best_path).read_bytes())  # Ensure best is saved
    return str(output_path)


if __name__ == "__main__":
    compress_image_precise(
        input_path= input_image,
        output_path= output_image,
        target_size_kb= target_size
    )