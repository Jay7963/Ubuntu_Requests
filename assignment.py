import requests
import os
from urllib.parse import urlparse
import hashlib

def sanitize_filename(url):
    """Generate a safe filename from URL or hash if none is present."""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    
    if not filename:  # If no filename, create one
        filename = f"image_{hashlib.md5(url.encode()).hexdigest()}.jpg"
    
    # Ensure extension
    if "." not in filename:
        filename += ".jpg"
        
    return filename

def fetch_image(url, save_dir="Fetched_Images", seen_hashes=None):
    """Download an image from the web with precautions."""
    try:
        os.makedirs(save_dir, exist_ok=True)

        # Fetch image with headers
        headers = {"User-Agent": "Ubuntu-Image-Fetcher/1.0"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        # Precaution: check Content-Type
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped (Not an image): {url}")
            return

        # Prevent duplicates by hashing content
        file_hash = hashlib.md5(response.content).hexdigest()
        if seen_hashes is not None and file_hash in seen_hashes:
            print(f"✗ Duplicate skipped: {url}")
            return
        if seen_hashes is not None:
            seen_hashes.add(file_hash)

        filename = sanitize_filename(url)
        filepath = os.path.join(save_dir, filename)

        with open(filepath, "wb") as f:
            f.write(response.content)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Get multiple URLs from user
    urls = input("Please enter one or more image URLs (separate with spaces): ").split()

    if not urls:
        print("✗ No URLs provided. Exiting.")
        return

    seen_hashes = set()  # Track duplicates
    
    for url in urls:
        fetch_image(url, seen_hashes=seen_hashes)

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
