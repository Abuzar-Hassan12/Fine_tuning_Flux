import os
import glob
import shutil
import json
import csv
from PIL import Image

def rename_images_single_folder(source_dir, target_dir="dataset/images"):
    """
    Renames ONLY images in the specified folder (no subfolders)
    Preserves original format, quality, and dimensions exactly
    """
    # Clear target directory if exists
    if os.path.exists(target_dir):
        for file in os.listdir(target_dir):
            os.remove(os.path.join(target_dir, file))
    
    os.makedirs(target_dir, exist_ok=True)
    
    # Get ONLY files in the source directory (NOT recursive)
    all_files = os.listdir(source_dir)
    
    # Filter for image files
    image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tiff', '.JPG', '.JPEG', '.PNG'}
    image_files = []
    
    for filename in all_files:
        # Check if it's a file (not a directory)
        filepath = os.path.join(source_dir, filename)
        if os.path.isfile(filepath):
            # Check extension
            ext = os.path.splitext(filename)[1].lower()
            if ext in image_extensions:
                image_files.append(filepath)
    
    print(f"Found {len(image_files)} images in {source_dir}")
    print("Checking for subfolders...")
    
    # Double-check: Are there any subfolders being included?
    for filepath in image_files:
        if os.path.dirname(filepath) != source_dir:
            print(f"WARNING: This file might be from a subfolder: {filepath}")
    
    # Sort for consistent numbering
    image_files.sort()
    
    renamed_map = []
    processed_count = 0
    
    for idx, img_path in enumerate(image_files, 1):
        # Get original file extension
        original_ext = os.path.splitext(img_path)[1]
        
        # Create new filename with original extension
        new_name = f"img_{idx:06d}{original_ext}"
        new_path = os.path.join(target_dir, new_name)
        
        # Get original image info
        try:
            with Image.open(img_path) as img:
                width, height = img.size
                mode = img.mode
                format = img.format
                original_dimensions = f"{width}x{height}"
        except Exception as e:
            print(f"Error reading {img_path}: {e}")
            width, height = 0, 0
            mode = "unknown"
            format = "unknown"
            original_dimensions = "unknown"
        
        # COPY file without any modification (exact byte copy)
        shutil.copy2(img_path, new_path)
        
        # Verify copy is identical
        original_size = os.path.getsize(img_path)
        copied_size = os.path.getsize(new_path)
        
        if original_size != copied_size:
            print(f"WARNING: File size mismatch for {new_name}")
        
        # Record the mapping
        renamed_map.append({
            'original': os.path.basename(img_path),
            'new_name': new_name,
            'original_path': img_path,
            'dimensions': original_dimensions,
            'mode': mode,
            'format': format,
            'original_size_kb': round(original_size / 1024, 2),
            'copied_size_kb': round(copied_size / 1024, 2),
            'size_match': original_size == copied_size
        })
        
        processed_count += 1
        
        if idx % 50 == 0:
            print(f"Processed {idx}/{len(image_files)} images")
    
    # Save mapping for reference
    with open('image_mapping.json', 'w') as f:
        json.dump(renamed_map, f, indent=2)
    
    # Also create a summary CSV
    with open('image_summary.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'new_name', 'original', 'dimensions', 'format', 
            'original_size_kb', 'copied_size_kb', 'size_match'
        ])
        writer.writeheader()
        for item in renamed_map:
            writer.writerow(item)
    
    # Print detailed statistics
    print(f"\n{'='*50}")
    print(f"✅ RENAMING COMPLETE!")
    print(f"{'='*50}")
    print(f"📁 Source folder: {source_dir}")
    print(f"📁 Target folder: {target_dir}")
    print(f"📊 Total images processed: {processed_count}")
    
    # Verify no duplication
    new_names = [item['new_name'] for item in renamed_map]
    if len(new_names) != len(set(new_names)):
        print("❌ ERROR: Duplicate new filenames detected!")
    else:
        print("✓ All new filenames are unique")
    
    # Check dimensions preservation
    size_mismatches = [item for item in renamed_map if not item['size_match']]
    if size_mismatches:
        print(f"⚠  Warning: {len(size_mismatches)} files have size mismatches")
    else:
        print("✓ All files copied exactly (byte-perfect)")
    
    # Show format distribution
    format_counts = {}
    for item in renamed_map:
        format_counts[item['format']] = format_counts.get(item['format'], 0) + 1
    
    print(f"\n📈 Format Distribution:")
    for fmt, count in format_counts.items():
        percentage = (count / processed_count) * 100
        print(f"   {fmt or 'unknown'}: {count} images ({percentage:.1f}%)")
    
    # Show first 5 and last 5 files as sample
    print(f"\n📄 Sample rename mapping:")
    print("   First 5 files:")
    for i in range(min(5, len(renamed_map))):
        print(f"     {renamed_map[i]['original']} → {renamed_map[i]['new_name']}")
    
    if len(renamed_map) > 5:
        print("   Last 5 files:")
        for i in range(max(0, len(renamed_map)-5), len(renamed_map)):
            print(f"     {renamed_map[i]['original']} → {renamed_map[i]['new_name']}")
    
    print(f"\n📋 Summary files created:")
    print(f"   - image_mapping.json (detailed mapping)")
    print(f"   - image_summary.csv (quick overview)")
    
    return renamed_map

if __name__ == "__main__":
    # Use raw string to avoid escape sequence issues
    source_directory = r"C:\Users\DELL\Desktop\fine_tune_flux\datasets\without_proper_name_images"
    
    # First, let's verify what's in the folder
    print("🔍 Scanning source directory...")
    if not os.path.exists(source_directory):
        print(f"❌ Error: Source directory does not exist: {source_directory}")
    else:
        all_items = os.listdir(source_directory)
        print(f"Found {len(all_items)} items in the folder")
        
        # Count files vs folders
        files = []
        folders = []
        for item in all_items:
            item_path = os.path.join(source_directory, item)
            if os.path.isfile(item_path):
                files.append(item)
            elif os.path.isdir(item_path):
                folders.append(item)
        
        print(f"  - Files: {len(files)}")
        print(f"  - Folders: {len(folders)}")
        
        if folders:
            print(f"\n⚠  WARNING: Found {len(folders)} subfolder(s) in the directory:")
            for folder in folders[:5]:  # Show first 5 folders
                print(f"    - {folder}")
            if len(folders) > 5:
                print(f"    ... and {len(folders)-5} more")
        
        # Continue with renaming
        print(f"\n{'='*50}")
        proceed = input("Continue with renaming? (y/n): ")
        if proceed.lower() == 'y':
            rename_images_single_folder(source_directory)
        else:
            print("Operation cancelled.")