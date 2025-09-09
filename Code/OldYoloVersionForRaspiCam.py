import cv2
import torch
from ultralytics import YOLO
from picamera2 import Picamera2

fps = 5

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

if __name__ == '__main__':
    # Load YOLOv5 model
    model = YOLO("yolov3-tinyu.pt")

    # Open video file
    #cap = cv2.VideoCapture('video1.mp4')
    picam2 = Picamera2()
    picam2.preview_configuration.main.size = (1280, 720)
    #picam2.preview_configuration.main.size = (640, 360)
    picam2.preview_configuration.main.format = "RGB888"
    picam2.preview_configuration.align()
    picam2.configure("preview")
    picam2.start()

    cv2.namedWindow('FRAME')

    # Initialize ID dictionary and counter
    id_dict = {}
    j = 0

    while True:
        frame = picam2.capture_array()
        
        results = model.track(frame, persist=True)
        annotated_frame = results[0].plot()
        cv2.imshow("YOLO11 Tracking", annotated_frame)
        """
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
        """
        if cv2.waitKey(1) & 0xFF == 27:
            break

    picam2.stop()
    picam2.close()
    cv2.destroyAllWindows()
