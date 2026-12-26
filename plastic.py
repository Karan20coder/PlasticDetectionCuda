import cv2
import torch
from ultralytics import YOLO
from huggingface_hub import hf_hub_download

# Download pretrained model
model_path = hf_hub_download(
    repo_id="fabiocigaina/TACO-yolo11s",
    filename="best_model.pt"
)

model = YOLO(model_path)

# Use RTX 4050
device = 0 if torch.cuda.is_available() else "cpu"

print("Model loaded successfully")
print("Device:", device)
print("Classes:", model.names)

# Open webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Camera not detected")

while True:
    ret, frame = cap.read()

    if not ret:
        break

    results = model.predict(
        frame,
        conf=0.20,
        imgsz=896,
        device=device,
        classes=[0, 2, 3, 5],
        verbose=False
    )

    annotated_frame = results[0].plot()
    count = len(results[0].boxes)

    if count > 0:
        status = "POSSIBLE PLASTIC DETECTED"
        color = (0, 0, 255)
    else:
        status = "NO TARGET DETECTED"
        color = (0, 255, 0)

    cv2.putText(
        annotated_frame,
        status,
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        color,
        2
    )

    cv2.imshow("Plastic Detection", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()