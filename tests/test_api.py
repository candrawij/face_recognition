#!/usr/bin/env python3
"""
Test script for Face Recognition API with debugging
"""

import requests
import time
import cv2
import numpy as np
import base64
import json

def test_face_recognition_api():
    """Test the face recognition API with a sample image"""

    # Create a simple test image (black square)
    test_image = np.zeros((480, 640, 3), dtype=np.uint8)
    # Add some white rectangle to simulate a face
    cv2.rectangle(test_image, (200, 150), (400, 350), (255, 255, 255), -1)

    # Convert to JPEG
    success, encoded_image = cv2.imencode('.jpg', test_image)
    if not success:
        print("Failed to encode test image")
        return

    # Convert to bytes
    image_bytes = encoded_image.tobytes()

    # API endpoint
    url = 'http://localhost:5000/detect'

    print("Testing Face Recognition API...")
    print(f"Sending image of size: {len(image_bytes)} bytes")

    start_time = time.time()

    try:
        # Send POST request
        files = {'image': ('test.jpg', image_bytes, 'image/jpeg')}
        response = requests.post(url, files=files, timeout=10)

        end_time = time.time()

        print(f"Response time: {end_time - start_time:.3f}s")
        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            print("Response:")
            print(json.dumps(result, indent=2))
        else:
            print(f"Error: {response.text}")

    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")

if __name__ == '__main__':
    test_face_recognition_api()