"""
Vision Service Manual Test Script
Tests every endpoint: /health, /schema, /currency, /document, /ocr, /qr, /image
"""
import cv2
import numpy as np
import urllib.request
import urllib.error
import json
import os

VISION_URL = "http://localhost:8002"

def create_test_note_image(path="test_note_500.png"):
    """Generate a synthetic Indian 500-rupee note image."""
    w, h = 600, 264
    img = np.ones((h, w, 3), dtype=np.uint8) * 130
    img[:, :, 1] = 160
    img[:, :, 0] = 90
    cv2.rectangle(img, (5, 5), (w - 5, h - 5), (50, 80, 30), 3)
    # Security thread (vertical dark band at 1/3 from left)
    cv2.rectangle(img, (w // 3 - 3, 0), (w // 3 + 3, h), (20, 20, 20), -1)
    cv2.putText(img, "Reserve Bank of India", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    cv2.putText(img, "500", (w // 2 - 40, h // 2 + 20), cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 0, 0), 3)
    cv2.putText(img, "FIVE HUNDRED RUPEES", (20, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    cv2.putText(img, "MN 123456", (w - 180, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    cv2.imwrite(path, img)
    print(f"  [OK] Created test image: {path}")
    return path


def post_image_multipart(url, image_path):
    """Post an image file as multipart/form-data."""
    boundary = b"----WebKitFormBoundary7MA4YWxkTrZu0gW"
    with open(image_path, "rb") as f:
        file_bytes = f.read()
    filename = os.path.basename(image_path)
    body = (
        b"--" + boundary + b"\r\n"
        + b"Content-Disposition: form-data; name=\"file\"; filename=\"" + filename.encode() + b"\"\r\n"
        + b"Content-Type: image/png\r\n\r\n"
        + file_bytes
        + b"\r\n--" + boundary + b"--\r\n"
    )
    content_type = b"multipart/form-data; boundary=" + boundary
    req = urllib.request.Request(
        url, data=body,
        headers={"Content-Type": content_type.decode()},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, {"raw": body}
    except Exception as e:
        return 0, {"error": str(e)}


def http_get(url):
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode())
    except Exception as e:
        return 0, {"error": str(e)}


def test_vision():
    print("=" * 65)
    print("  VISION AI SERVICE MANUAL TEST (PORT 8002)  ")
    print("=" * 65)

    # 1. Health
    status, res = http_get(f"{VISION_URL}/health")
    print(f"\n[1] GET /health -> {status}: {res}")

    # 2. Schema
    status, res = http_get(f"{VISION_URL}/schema")
    print(f"[2] GET /schema -> {status}: {res}")

    # 3. Currency detection
    img_path = create_test_note_image()
    print(f"\n[3] POST /currency (synthetic 500 note)...")
    status, res = post_image_multipart(f"{VISION_URL}/currency", img_path)
    print(f"  Status {status}:")
    print(json.dumps(res, indent=2))

    # 4. OCR
    print(f"\n[4] POST /ocr (same image)...")
    status, res = post_image_multipart(f"{VISION_URL}/ocr", img_path)
    print(f"  Status {status}:")
    print(json.dumps(res, indent=2))

    # 5. Document analysis
    print(f"\n[5] POST /document (same image)...")
    status, res = post_image_multipart(f"{VISION_URL}/document", img_path)
    print(f"  Status {status}:")
    print(json.dumps(res, indent=2))

    # 6. QR test
    print(f"\n[6] POST /qr (same image, no QR expected)...")
    status, res = post_image_multipart(f"{VISION_URL}/qr", img_path)
    print(f"  Status {status}:")
    print(json.dumps(res, indent=2))

    # 7. General image analysis
    print(f"\n[7] POST /image (general analysis)...")
    status, res = post_image_multipart(f"{VISION_URL}/image", img_path)
    print(f"  Status {status}:")
    print(json.dumps(res, indent=2))

    print("\n" + "=" * 65)
    print("  VISION SERVICE TEST COMPLETE  ")
    print("=" * 65)


if __name__ == "__main__":
    test_vision()
