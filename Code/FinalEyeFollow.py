#Import all libraries
import cv2
import dlib
from picamera2 import Picamera2

import time
import random
from adafruit_servokit import ServoKit

kit = ServoKit(channels=16)

# Define servos
servos = {
    "LR": kit.servo[0],
    "UD": kit.servo[1],
    "TL": kit.servo[2],
    "BL": kit.servo[3],
    "TR": kit.servo[4],
    "BR": kit.servo[5],
}

# Min, Max
servo_limits = {
    "LR": (40, 140),   
    "UD": (40, 140),
    "TL": (90, 170),
    "BL": (90, 10),
    "TR": (90, 10),
    "BR": (90, 170),
}

#Initialize a face cascade using the frontal face haar cascade provided with
#the OpenCV library
faceCascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

#The deisred output width and height
OUTPUT_SIZE_WIDTH = 1280
OUTPUT_SIZE_HEIGHT = 720

INPUT_SIZE_WIDTH = 320
INPUT_SIZE_HEIGHT = 180

camera_angle_width = 62.2  # Camera horizontal field of view in degrees
camera_angle_height = 48.8 # Camera vertical field of view in degrees

face_tracking_timeout = 5  # Seconds to wait before going to idle

blink_range = (2000, 5000)  # milliseconds

global t_x, t_y, t_w, t_h
t_x, t_y, t_w, t_h = 0, 0, 0, 0  # Initialize face coordinates
    
def blink():
    lids = list(servos.keys())[-4:]  # Get last 4 servo names
    for servo in lids:
        min_angle = servo_limits[servo][0]  # Get min angle
        servos[servo].angle = min_angle  # Move to min
        
def control_ud_and_lids(ud_angle): # Moves UD servo and makes TL/TR follow instantly based on UD's position
    # Get limits
    ud_min, ud_max = servo_limits["UD"]
    tl_min, tl_max = servo_limits["TL"]
    tr_min, tr_max = servo_limits["TR"]
    bl_min, bl_max = servo_limits["BL"]
    br_min, br_max = servo_limits["BR"]

    # Normalize UD position to a 0-1 range
    ud_progress = (ud_angle - ud_min) / (ud_max - ud_min)  # 0 (min) → 1 (max)
    
    # Find target positions
    tl_target = tl_max - ((tl_max - tl_min)*(0.8*(1-ud_progress)))
    tr_target = tr_max + ((tr_min - tr_max)*(0.8*(1-ud_progress)))
    bl_target = bl_max + ((bl_min - bl_max)*(0.4*(ud_progress)))
    br_target = br_max - ((br_max - br_min)*(0.4*(ud_progress)))
   
# Move all servos instantly
    servos["UD"].angle = ud_angle
    servos["TL"].angle = tl_target
    servos["TR"].angle = tr_target
    servos["BL"].angle = bl_target
    servos["BR"].angle = br_target
    
def point_eyes_at_face(face_left, face_top, face_width, face_height):
    # measure distance from center of image to face
    face_x = -1 * ((face_left + face_width // 2) - INPUT_SIZE_WIDTH // 2) # Center x of the face
    face_y = -1 * ((face_top + face_height // 4) - INPUT_SIZE_HEIGHT // 2)  # Center y of the face
    
    
    # Map face_x (0 to 320) to LR servo angle based on camera fov(58.9 to 121.1)
    lr_angle = 90 + (face_x / (INPUT_SIZE_WIDTH // 2)) * (camera_angle_width / 2)
    lr_angle = max(90 - camera_angle_width / 2, min(90 + camera_angle_width / 2, lr_angle))  # Clamp to limits

    # Map face_y (0 to 180) to UD servo angle based on camera fov (65.6 to 114.4)
    ud_angle = 90 + (face_y / (INPUT_SIZE_HEIGHT // 2)) * (camera_angle_height / 2)
    ud_angle = max(90 - camera_angle_height / 2, min(90 + camera_angle_height / 2, ud_angle))  # Clamp to limits

    # Move servos
    servos["LR"].angle = lr_angle
    control_ud_and_lids(ud_angle)  # This will also move the lids

def idle_eyes():
    command = random.randint(0,10)
    if command < 2:
        blink()
        time.sleep(100 / 1000)
    elif command < 4:
        blink()
        time.sleep(100 / 1000)
        control_ud_and_lids(random.randint(servo_limits["UD"][0],servo_limits["UD"][1]))
        servos["LR"].angle = random.randint(servo_limits["LR"][0],servo_limits["LR"][1])
        time.sleep(random.randint(500,2000) / 1000)
    elif command <= 10:
        control_ud_and_lids(random.randint(servo_limits["UD"][0],servo_limits["UD"][1]))
        servos["LR"].angle = random.randint(servo_limits["LR"][0],servo_limits["LR"][1])
        time.sleep(random.randint(500,2000) / 1000)

def detectAndTrackLargestFace():
    last_blink = time.time()
    
    face_last_detected = time.time()  # Time since last face detected
    
    picam2 = Picamera2()
    picam2.preview_configuration.main.size = (1280, 720)
    #picam2.preview_configuration.main.size = (640, 360)
    picam2.preview_configuration.main.format = "RGB888"
    picam2.preview_configuration.align()
    picam2.configure("preview")
    picam2.start()
    
    #Create two opencv named windows
    cv2.namedWindow("base-image", cv2.WINDOW_AUTOSIZE)
    cv2.namedWindow("result-image", cv2.WINDOW_AUTOSIZE)

    #Position the windows next to eachother
    cv2.moveWindow("base-image",0,100)
    cv2.moveWindow("result-image",400,100)
    
    #Start the window thread for the two windows we are using
    cv2.startWindowThread()


    #Create the tracker we will use
    tracker = dlib.correlation_tracker()

    #The variable we use to keep track of the fact whether we are
    #currently using the dlib tracker
    trackingFace = 0

    #The color of the rectangle we draw around the face
    rectangleColor = (0,165,255)


    try:
        while True:
            #Retrieve the latest image from the webcam
            fullSizeBaseImage = picam2.capture_array()

            #Resize the image to 320x180 for faster processing
            baseImage = cv2.resize( fullSizeBaseImage, (INPUT_SIZE_WIDTH, INPUT_SIZE_HEIGHT))


            #Check if a key was pressed and if it was Q, then destroy all
            #opencv windows and exit the application
            pressedKey = cv2.waitKey(2)
            if pressedKey == ord('Q'):
                cv2.destroyAllWindows()
                exit(0)


            #Result image is the image we will show the user, which is a
            #combination of the original image from the webcam and the
            #overlayed rectangle for the largest face
            resultImage = baseImage.copy()


            #If we are not tracking a face, then try to detect one
            if not trackingFace:

                #For the face detection, we need to make use of a gray
                #colored image so we will convert the baseImage to a
                #gray-based image
                gray = cv2.cvtColor(baseImage, cv2.COLOR_BGR2GRAY)
                #Now use the haar cascade detector to find all faces
                #in the image
                faces = faceCascade.detectMultiScale(gray, 1.3, 5)

                #In the console we can show that only now we are
                #using the detector for a face
                print("Using the cascade detector to detect face")


                #For now, we are only interested in the 'largest'
                #face, and we determine this based on the largest
                #area of the found rectangle. First initialize the
                #required variables to 0
                maxArea = 0
                x = 0
                y = 0
                w = 0
                h = 0


                #Loop over all faces and check if the area for this
                #face is the largest so far
                #We need to convert it to int here because of the
                #requirement of the dlib tracker. If we omit the cast to
                #int here, you will get cast errors since the detector
                #returns numpy.int32 and the tracker requires an int
                for (_x,_y,_w,_h) in faces:
                    if  _w*_h > maxArea:
                        x = int(_x)
                        y = int(_y)
                        w = int(_w)
                        h = int(_h)
                        maxArea = w*h

                #If one or more faces are found, initialize the tracker
                #on the largest face in the picture
                if maxArea > 0 :

                    #Initialize the tracker
                    tracker.start_track(baseImage,
                                        dlib.rectangle( x-10,
                                                        y-20,
                                                        x+w+10,
                                                        y+h+20))

                    #Set the indicator variable such that we know the
                    #tracker is tracking a region in the image
                    trackingFace = 1

            #Check if the tracker is actively tracking a region in the image
            if trackingFace:

                #Update the tracker and request information about the
                #quality of the tracking update
                trackingQuality = tracker.update( baseImage )


                #If the tracking quality is good enough, determine the
                #updated position of the tracked region and draw the
                #rectangle
                if trackingQuality >= 8.75:
                    tracked_position =  tracker.get_position()

                    t_x = int(tracked_position.left())
                    t_y = int(tracked_position.top())
                    t_w = int(tracked_position.width())
                    t_h = int(tracked_position.height())
                    cv2.rectangle(resultImage, (t_x, t_y),
                                                (t_x + t_w , t_y + t_h),
                                                rectangleColor ,2)
                    
                    point_eyes_at_face(t_x, t_y, t_w, t_h)
                    face_last_detected = time.time()  # Update last detected time

                else:
                    #If the quality of the tracking update is not
                    #sufficient (e.g. the tracked region moved out of the
                    #screen) we stop the tracking of the face and in the
                    #next loop we will find the largest face in the image
                    #again
                    trackingFace = 0
            
            if time.time() - face_last_detected > face_tracking_timeout:  # If no face detected for 5 seconds
                idle_eyes()
            else:
                if time.time() - last_blink > random.randint(blink_range[0], blink_range[1]) / 1000:
                    blink()
                    time.sleep(100 / 1000)
                    point_eyes_at_face(t_x, t_y, t_w, t_h)
                    last_blink = time.time()


            #Since we want to show something larger on the screen than the
            #original 320x240, we resize the image again
            #
            #Note that it would also be possible to keep the large version
            #of the baseimage and make the result image a copy of this large
            #base image and use the scaling factor to draw the rectangle
            #at the right coordinates.
            largeResult = cv2.resize(resultImage,
                                     (OUTPUT_SIZE_WIDTH,OUTPUT_SIZE_HEIGHT))
            
            #If we have a display, show the images
            #Finally, we want to show the images on the screen
            cv2.imshow("base-image", baseImage)
            cv2.imshow("result-image", largeResult)


    #To ensure we can also deal with the user pressing Ctrl-C in the console
    #we have to check for the KeyboardInterrupt exception and destroy
    #all opencv windows and exit the application
    except KeyboardInterrupt as e:
        cv2.destroyAllWindows()
        picam2.stop()
        picam2.close()
        exit(0)


if __name__ == '__main__':
    detectAndTrackLargestFace()
