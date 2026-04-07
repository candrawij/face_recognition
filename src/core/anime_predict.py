import os
import cv2
import numpy as np
import torch
import torch.nn as nn
import torchvision.transforms as transforms
import sys

# Add parent directory to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import ANIME_CONFIG
from training.utils import load_class_names, get_device

# ========================
# CONFIG
# ========================
MODEL_PATH = ANIME_CONFIG['MODEL_PATH']
CLASS_NAMES_PATH = ANIME_CONFIG['CLASS_NAMES_PATH']
IMG_SIZE = ANIME_CONFIG['IMG_SIZE']

# ========================
# DEVICE
# ========================
device = get_device()

# ========================
# LOAD CLASS NAMES
# ========================
class_names = load_class_names(CLASS_NAMES_PATH)

# ========================
# MODEL (HARUS SAMA DENGAN TRAINING)
# ========================
class CNN(nn.Module):
    def __init__(self, num_classes):
        super(CNN, self).__init__()

        self.features = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2, 2),

            nn.Conv2d(32, 64, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2, 2),

            nn.Conv2d(64, 128, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2, 2),
        )

        self.pool = nn.AdaptiveAvgPool2d((1, 1))

        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(128, 128),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(128, num_classes)
        )

    def forward(self, x):
        x = self.features(x)
        x = self.pool(x)
        x = self.classifier(x)
        return x

# ========================
# LOAD MODEL
# ========================
model = CNN(len(class_names)).to(device)
if os.path.exists(MODEL_PATH):
    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    model.eval()
else:
    print(f"[WARNING] Model not found: {MODEL_PATH}")
    model = None

# ========================
# TRANSFORM
# ========================
transform = transforms.Compose([
    transforms.ToPILImage(),
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

# ========================
# PREDICT FUNCTION
# ========================
def predict_anime(face_img):
    try:
        if face_img is None or face_img.size == 0:
            return "Unknown", 0.0

        if model is None:
            return "Unknown", 0.0

        img = cv2.cvtColor(face_img, cv2.COLOR_BGR2RGB)
        img = transform(img).unsqueeze(0).to(device)

        with torch.no_grad():
            outputs = model(img)
            probs = torch.softmax(outputs, dim=1)
            conf, pred = torch.max(probs, 1)

        label = class_names[pred.item()]
        confidence = conf.item() * 100

        return label, confidence

    except Exception as e:
        print(f"[ERROR PREDICT] {e}")
        return "Error", 0.0
