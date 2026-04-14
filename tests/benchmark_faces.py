import requests
import time
import os
import psutil
import argparse
from collections import defaultdict

# Default configuration
DEFAULT_SERVER_URL = "http://localhost:5000/detect"
DEFAULT_DATASET_DIR = os.path.join("data", "dataset", "faces")


import re

def get_face_images(dataset_dir, flat=False):
    """
    Yields (label, image_path) for each image.
    If flat=True, assumes all images are in one folder, label diambil dari nama file.
    If flat=False, assumes subfolder per label.
    """
    if flat:
        for fname in os.listdir(dataset_dir):
            if fname.lower().endswith((".jpg", ".jpeg", ".png")):
                # Ekstrak label: ambil bagian huruf di depan (misal: DIJE_1775.jpg -> DIJE, Kanna.jpg -> Kanna)
                match = re.match(r"([A-Za-z]+)", fname)
                label = match.group(1) if match else os.path.splitext(fname)[0]
                yield label, os.path.join(dataset_dir, fname)
    else:
        for label in os.listdir(dataset_dir):
            label_dir = os.path.join(dataset_dir, label)
            if not os.path.isdir(label_dir):
                continue
            for fname in os.listdir(label_dir):
                if fname.lower().endswith((".jpg", ".jpeg", ".png")):
                    yield label, os.path.join(label_dir, fname)



def benchmark(server_url, dataset_dir, limit=None, delay=0, flat=False):
    images = list(get_face_images(dataset_dir, flat=flat))
    if limit:
        images = images[:limit]
    total_files = len(images)
    if total_files == 0:
        print(f"Dataset kosong di {dataset_dir}!")
        return

    print(f"--- Memulai Pengujian pada {total_files} Gambar dari {dataset_dir} ---")
    process = psutil.Process(os.getpid())
    label_stats = defaultdict(lambda: {"success": 0, "total": 0, "time": 0.0})
    total_time = 0
    success_count = 0

    for label, img_path in images:
        with open(img_path, 'rb') as img:
            start_req = time.time()
            response = requests.post(server_url, files={'image': img}, data={'name': label})
            end_req = time.time()
            duration = (end_req - start_req) * 1000
            total_time += duration
            label_stats[label]["total"] += 1
            label_stats[label]["time"] += duration
            if response.status_code == 200:
                data = response.json()
                if data.get('faces') and data['faces'][0]['name'] == label:
                    label_stats[label]["success"] += 1
                    success_count += 1
        if delay > 0:
            time.sleep(delay)

    avg_time = total_time / total_files
    ram_usage = process.memory_info().rss / (1024 * 1024)
    success_rate = (success_count / total_files) * 100

    print("\n--- HASIL ANALISIS ---")
    print(f"Success Rate : {success_rate:.2f}%")
    print(f"Avg Time     : {avg_time:.2f} ms")
    print(f"RAM Usage    : {ram_usage:.2f} MB")
    print("\nAkurasi per Label:")
    for label, stats in label_stats.items():
        rate = (stats["success"] / stats["total"]) * 100 if stats["total"] else 0
        avg = stats["time"] / stats["total"] if stats["total"] else 0
        print(f"  {label:15} | Akurasi: {rate:5.2f}% | Avg Time: {avg:7.2f} ms | Total: {stats['total']}")


def main():
    parser = argparse.ArgumentParser(description="Benchmark Face Recognition API using dataset/faces/")
    parser.add_argument('--server', type=str, default=DEFAULT_SERVER_URL, help='URL endpoint Flask server')
    parser.add_argument('--dataset', type=str, default=DEFAULT_DATASET_DIR, help='Path to faces dataset')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of images to test')
    parser.add_argument('--delay', type=float, default=0, help='Delay (seconds) between requests')
    parser.add_argument('--flat', action='store_true', help='Use flat folder (all images in one folder, label from filename)')
    args = parser.parse_args()
    benchmark(args.server, args.dataset, args.limit, args.delay, flat=args.flat)

if __name__ == "__main__":
    main()
