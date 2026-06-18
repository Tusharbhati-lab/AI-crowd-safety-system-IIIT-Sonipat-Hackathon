import cv2
import os
import json
import random

# Initialize detector
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

# Open webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Could not access webcam")
    exit()

# Create window
cv2.namedWindow('Live Crowd Detection', cv2.WINDOW_NORMAL)

detected_coords = []

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to capture frame")
            break

        frame = cv2.resize(frame, (640, 480))
        boxes, _ = hog.detectMultiScale(frame, winStride=(8,8), padding=(16,16), scale=1.05)

        # Draw boxes and collect coords
        for (x, y, w, h) in boxes:
            cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
            # Generate GPS coords with random variation
            base_lat, base_lng = 17.385044, 78.486671
            detected_coords.append([
                base_lat + random.uniform(-0.0005, 0.0005),
                base_lng + random.uniform(-0.0005, 0.0005),
                round(random.uniform(0.6, 1.0), 2)
            ])

        # Show frame
        cv2.imshow('Live Crowd Detection', frame)

        # Exit on 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
finally:
    # Save detection data
    output_data = {
        "total_frames": 0,  # optional, can be tracked if needed
        "total_people": len(detected_coords),
        "points": detected_coords
    }
    json_path = os.path.join(os.path.dirname(__file__), "live_detection_output.json")
    with open(json_path, "w") as f:
        json.dump(output_data, f)
    cap.release()
    cv2.destroyAllWindows()
