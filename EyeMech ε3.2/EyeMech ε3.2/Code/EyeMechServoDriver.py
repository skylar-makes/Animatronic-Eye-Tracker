"""
Will Cogley's Eye Mechanism control code
Requires the micropython-servo and picozero libraries
https://pypi.org/project/micropython-servo/
https://pypi.org/project/picozero/
"""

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
    "BR": (90, 160),
}

# Set all servos to central position for assembly
def calibrate():
    for name, servo in servos.items():
#         print("neutral position")  # Debug output
        servo.angle = 90

# Neutral pose
def neutral():
    eyes = list(servos.keys())[2:]  # Get last 4 servo names
    for name, servo in servos.items():
        servo.angle = 90
    lids = list(servos.keys())[-4:]  # Get last 4 servo names
    for servo in lids:
        max_angle = servo_limits[servo][1]  # Get min angle
        servos[servo].angle = max_angle  # Move to min      
        
def move_servo_random(servo):
    """Moves the servo to a random position within its defined range."""
    min_angle, max_angle = servo_limits[servo]  # Get range from dictionary
    random_angle = random.randint(min_angle, max_angle)  # Get random value
    servos[servo].angle = random_angle
    print(f"Moved {servo} to {random_angle}°")  # Debug output
#     move_servo_random("LR")

def move_servo_extremes(servo, delay): # Moves the servo between its min and max values
    min_angle, max_angle = servo_limits[servo]
    servos[servo].angle = min_angle  # Move to min position
    print(min_angle)
    time.sleep(delay / 1000)
    servos[servo].angle = max_angle  # Move to max position
    print(max_angle)
    time.sleep(delay / 1000)
    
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

def update_eyelid_limits(trim_value):
    # Define the trim value range
    trim_min = 7000
    trim_max = 14500
    
    # Target max ranges for each eyelid servo
    TL_max_range = (130, 170)  # from most closed to most open
    BR_max_range = (130, 170)
    BL_max_range = (50, 10)    # reversed range
    TR_max_range = (50, 10)
    
    # Scale trim_value to target max ranges
    trim_progress = (trim_value - trim_min) / (trim_max - trim_min)  # 0 (closed) to 1 (open)
    trim_progress = max(0, min(1, trim_progress))  # Clamp to [0, 1] range

    # Update servo limits
    servo_limits["TL"] = (90, TL_max_range[0] + (TL_max_range[1] - TL_max_range[0]) * trim_progress)
    servo_limits["BR"] = (90, BR_max_range[0] + (BR_max_range[1] - BR_max_range[0]) * trim_progress)
    servo_limits["BL"] = (90, BL_max_range[0] + (BL_max_range[1] - BL_max_range[0]) * trim_progress)
    servo_limits["TR"] = (90, TR_max_range[0] + (TR_max_range[1] - TR_max_range[0]) * trim_progress)

#     print("Updated servo limits:")
#     print(servo_limits)
        
        
while True:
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