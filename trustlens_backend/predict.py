import torch
import cv2
import numpy as np
from PIL import Image
import torchvision.transforms as transforms
from model import LipSyncAuthenticityNet


device = torch.device("cpu")

# Load model
model = LipSyncAuthenticityNet(num_classes=2)

model.load_state_dict(
    torch.load("models/best_model.pth", map_location=device)
)

model.eval()


transform = transforms.Compose([
    transforms.Resize((128, 256)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


def extract_frames(video_path, num_frames=10):

    cap = cv2.VideoCapture(video_path)

    frames = []
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if total == 0:
        return frames

    step = max(total // num_frames, 1)

    count = 0
    idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if idx % step == 0 and count < num_frames:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(frame)
            count += 1

        idx += 1

    cap.release()

    return frames


def predict_frame(img_array):

    img = Image.fromarray(img_array).convert("RGB")
    img = transform(img)
    img = img.unsqueeze(0)

    with torch.no_grad():
        out = model(img)
        prob = torch.softmax(out, dim=1)

    return prob[0][0].item(), prob[0][1].item()


def predict_image(path):

    # IMAGE
    if path.lower().endswith((".jpg", ".png", ".jpeg")):

        img = Image.open(path).convert("RGB")
        img = transform(img)
        img = img.unsqueeze(0)

        with torch.no_grad():
            out = model(img)
            prob = torch.softmax(out, dim=1)

        real = prob[0][0].item()
        fake = prob[0][1].item()

        return ("FAKE", fake) if fake > real else ("REAL", real)


    # VIDEO
    elif path.lower().endswith(".mp4"):

        frames = extract_frames(path)

        if len(frames) == 0:
            return "ERROR", 0.0

        real_scores = []
        fake_scores = []

        for frame in frames:
            real, fake = predict_frame(frame)

            real_scores.append(real)
            fake_scores.append(fake)

        avg_real = np.mean(real_scores)
        avg_fake = np.mean(fake_scores)

        return ("FAKE", avg_fake) if avg_fake > avg_real else ("REAL", avg_real)


    return "UNSUPPORTED", 0.0


import torch
import cv2
import numpy as np
from PIL import Image
import torchvision.transforms as transforms
from model import LipSyncAuthenticityNet


device = torch.device("cpu")

# Load model
model = LipSyncAuthenticityNet(num_classes=2)

model.load_state_dict(
    torch.load("models/best_model.pth", map_location=device)
)

model.eval()


transform = transforms.Compose([
    transforms.Resize((128, 256)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


def extract_frames(video_path, num_frames=10):

    cap = cv2.VideoCapture(video_path)

    frames = []
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if total == 0:
        return frames

    step = max(total // num_frames, 1)

    count = 0
    idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if idx % step == 0 and count < num_frames:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(frame)
            count += 1

        idx += 1

    cap.release()

    return frames


def predict_frame(img_array):

    img = Image.fromarray(img_array).convert("RGB")
    img = transform(img)
    img = img.unsqueeze(0)

    with torch.no_grad():
        out = model(img)
        prob = torch.softmax(out, dim=1)

    return prob[0][0].item(), prob[0][1].item()


def predict_image(path):

    # IMAGE
    if path.lower().endswith((".jpg", ".png", ".jpeg")):

        img = Image.open(path).convert("RGB")
        img = transform(img)
        img = img.unsqueeze(0)

        with torch.no_grad():
            out = model(img)
            prob = torch.softmax(out, dim=1)

        real = prob[0][0].item()
        fake = prob[0][1].item()

        return ("FAKE", fake) if fake > real else ("REAL", real)


    # VIDEO
    elif path.lower().endswith(".mp4"):

        frames = extract_frames(path)

        if len(frames) == 0:
            return "ERROR", 0.0

        real_scores = []
        fake_scores = []

        for frame in frames:
            real, fake = predict_frame(frame)

            real_scores.append(real)
            fake_scores.append(fake)

        avg_real = np.mean(real_scores)
        avg_fake = np.mean(fake_scores)

        return ("FAKE", avg_fake) if avg_fake > avg_real else ("REAL", avg_real)


    return "UNSUPPORTED", 0.0