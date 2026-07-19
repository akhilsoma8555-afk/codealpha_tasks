import os
import cv2
from ultralytics import YOLO

# Load YOLO model (fastest)
model = YOLO("yolov8n.pt")

video_path = "input/sample1.mp4"

cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("Error: Cannot open video!")
    exit()

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

if fps <= 0:
    fps = 30

os.makedirs("output", exist_ok=True)

writer = cv2.VideoWriter(
    "output/output.mp4",
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (width, height)
)

cv2.namedWindow("Object Detection & Tracking", cv2.WINDOW_NORMAL)

frame_count = 0

while True:

    ret, frame = cap.read()

    if not ret:
        break

    frame_count += 1

    # Skip every alternate frame for smoother playback
    if frame_count % 2 != 0:
        continue

    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        conf=0.35,
        imgsz=640,
        verbose=False
    )

    annotated = results[0].plot()

    writer.write(annotated)

    # Resize only for display
    h, w = annotated.shape[:2]

    max_width = 1000
    max_height = 700

    scale = min(max_width / w, max_height / h)

    if scale < 1:
        display = cv2.resize(
            annotated,
            (int(w * scale), int(h * scale)),
            interpolation=cv2.INTER_AREA
        )
    else:
        display = annotated

    cv2.imshow("Object Detection & Tracking", display)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q") or key == ord("Q") or key == 27:
        break

cap.release()
writer.release()
cv2.destroyAllWindows()

print("Finished!")
print("Output saved to output/output.mp4")