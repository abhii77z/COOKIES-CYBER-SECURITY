from PIL import Image, ImageDraw, ImageFont
import os

def create_icon(size, filename):
    # Create a base image with a gradient-like background
    img = Image.new('RGBA', (size, size), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw a circle
    margin = size // 10
    draw.ellipse([margin, margin, size - margin, size - margin], fill=(99, 102, 241)) # Indigo
    
    # Draw a cookie-like shape (dots)
    center = size // 2
    dots_radius = size // 6
    draw.ellipse([center - dots_radius, center - dots_radius, center + dots_radius, center + dots_radius], fill=(255, 255, 255, 100))
    
    # Draw a "lock" symbol (simple rectangle and arc)
    lock_size = size // 3
    lock_x = center - lock_size // 2
    lock_y = center - lock_size // 3
    
    # Simple rectangle for lock body
    draw.rectangle([lock_x, lock_y + lock_size//2, lock_x + lock_size, lock_y + lock_size], fill=(255, 215, 0))
    
    # Simple arc for lock shackle
    draw.arc([lock_x + lock_size//4, lock_y, lock_x + 3*lock_size//4, lock_y + lock_size//2], 180, 0, fill=(255, 215, 0), width=max(1, size//20))
    
    # Save the image
    img.save(filename)
    print(f"Created {filename}")

if __name__ == "__main__":
    icon_dir = "cookie-security-extension/icons"
    if not os.path.exists(icon_dir):
        os.makedirs(icon_dir)
    
    sizes = [16, 32, 48, 128]
    for size in sizes:
        create_icon(size, f"{icon_dir}/icon{size}.png")
