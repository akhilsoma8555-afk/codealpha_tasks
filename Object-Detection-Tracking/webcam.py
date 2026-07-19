import cv2
from ultralytics import YOLO

# Better accuracy than yolov8n
model = YOLO("yolov8m.pt")

# Open webcam
cap = cv2.VideoCapture(0)

# Set webcam resolution (if supported)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

if not cap.isOpened():
    print("Cannot open webcam")
    exit()

cv2.namedWindow("YOLOv8 Webcam", cv2.WINDOW_NORMAL)

while True:
    ret, frame = cap.read()

    if not ret:
        break

    # Object detection + tracking
    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        conf=0.15,      # Lower confidence = more detections
        imgsz=960,      # Increase to 1280 if your PC is powerful
        verbose=False
    )

    annotated = results[0].plot()

    # Display object count
    count = len(results[0].boxes)
    cv2.putText(
        annotated,
        f"Objects: {count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    cv2.imshow("YOLOv8 Webcam", annotated)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q") or key == 27:
        break

cap.release()
cv2.destroyAllWindows()