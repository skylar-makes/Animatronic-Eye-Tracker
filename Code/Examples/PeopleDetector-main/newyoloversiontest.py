import cv2
from motpy import Detection, MultiObjectTracker
import torch
from ultralytics import YOLO


def draw_boxes(frame, track_results):
    # Draw bounding boxes for tracked objects
    for object in track_results:
        x, y, w, h = object.box
        x, y, w, h = int(x), int(y), int(w), int(h)
        object_id = object.id
        confidence = object.score
        cv2.rectangle(frame, (x, y), (w, h), (0, 255, 0), 2)
        cv2.putText(frame, f"{str(id_dict[object_id])}: {str(round(confidence, 2))}", (x, y - 10), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)
    cv2.putText(frame, "People Count: {}".format(len(track_results)), (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)


def update_id_dict(id_dict, j, track_results):
    # Update the dictionary with new object IDs and corresponding labels
    for track_result in track_results:
        if track_result.id not in id_dict:
            id_dict[track_result.id] = j
            j += 1
    return id_dict, j


if __name__ == '__main__':
    # Load YOLOv5 model
    model = YOLO("yolo11n.pt")

    # Open video file
    #cap = cv2.VideoCapture('video1.mp4')
    cap = cv2.VideoCapture(0)
    cap_fps = cap.get(cv2.CAP_PROP_FPS)

    cv2.namedWindow('FRAME')

    # Initialize ID dictionary and counter
    id_dict = {}
    j = 0

    while True:
        ret, frame = cap.read()
        
        results = model.track(frame, persist=True)
        annotated_frame = results[0].plot()
        cv2.imshow("YOLO11 Tracking", annotated_frame)
        
        for result in results:
            names = [result.names[cls.item()] for cls in result.boxes.cls.int()]
            for name in names:
                if name == 'person':
                    confs = result.boxes.conf
                    xyxy = result.boxes.xyxy  # top-left-x, top-left-y, bottom-right-x, bottom-right-y
                    print("confs:", confs)
                    print("xyxy:", xyxy)
        

        # Filter objects with label "person"
        #objects = output[output['name'] == 'person']

        detections = []

        # Pass YOLO detections to motpy
        for index, obj in objects.iterrows():
            coordinates = [int(obj['xmin']), int(obj['ymin']), int(obj['xmax']), int(obj['ymax'])]
            detections.append(Detection(box=coordinates, score=obj['confidence'], class_id=obj['class']))
        

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
