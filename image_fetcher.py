import requests
import os
from urllib.parse import urlparse
import hashlib

def sanitize_filename(filename: str) -> str:
    """Fallback for URLs without proper filenames."""
    if not filename:
        return "downloaded_image.jpg"
    return filename

def generate_unique_filename(directory: str, filename: str, content: bytes) -> str:
    """
    Prevent duplicates by checking file content.
    If the same file exists, skip saving.
    Otherwise, return a safe filename path.
    """
    filepath = os.path.join(directory, filename)

    # If file exists, compare content (avoid duplicates)
    if os.path.exists(filepath):
        with open(filepath, "rb") as existing:
            if existing.read() == content:
                return None  # duplicate found, skip saving
        # If same name but different content, make a unique filename
        name, ext = os.path.splitext(filename)
        hash_suffix = hashlib.md5(content).hexdigest()[:6]
        filename = f"{name}_{hash_suffix}{ext}"
        filepath = os.path.join(directory, filename)

    return filepath

def fetch_image(url: str, directory: str = "Fetched_Images") -> None:
    """Download a single image from the given URL and save it locally."""
    try:
        # Create directory if it doesn't exist
        os.makedirs(directory, exist_ok=True)

        # Fetch the image with timeout
        response = requests.get(url.strip(), timeout=10)
        response.raise_for_status()  # Raise exception on HTTP errors

        # Validate MIME type
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped (not an image): {url}")
            return

        # Extract filename from URL
        parsed_url = urlparse(url)
        filename = sanitize_filename(os.path.basename(parsed_url.path))

        # Prevent duplicates
        filepath = generate_unique_filename(directory, filename, response.content)
        if filepath is None:
            print(f"✓ Already have this image, skipped: {filename}")
            return

        # Save image
        with open(filepath, "wb") as f:
            f.write(response.content)

        print(f"✓ Successfully fetched: {os.path.basename(filepath)}")
        print(f"✓ Image saved to {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Accept multiple URLs from user input
    urls = input("Please enter one or more image URLs (separated by spaces): ").split()

    if not urls:
        print("No URLs provided. Exiting.")
        return

    for url in urls:
        fetch_image(url)

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
