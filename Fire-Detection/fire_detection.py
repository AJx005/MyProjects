"""
Fire Detection Application
===========================
This application utilizes OpenCV, NumPy, and Pygame to perform real-time
fire detection using the default webcam.

Key Features:
1. Captures live video feed from the default webcam.
2. Converts BGR frames to the HSV color space for color segmentation.
3. Segments red, orange, and yellow colors characteristic of fire.
4. Uses morphological operations to reduce noise and group detected pixels.
5. Draws red bounding boxes around detected fire regions.
6. Displays a prominent "FIRE DETECTED!" warning on the screen.
7. Logs fire detection events (and clearances) to `fire_log.txt` with timestamps.
8. Plays a siren alarm when a fire is detected, preventing repeated playback/stutter.
9. Includes a synthesized alarm audio fallback if `siren.mp3` is missing.
10. Implements a frame-based debounce to prevent sound/log flickering from frame drops.
"""

import os
import sys
import datetime
import cv2
import numpy as np
import pygame

# Initialize pygame mixer for handling audio feedback
try:
    pygame.mixer.init()
    print("[INFO] Pygame mixer initialized successfully.")
except Exception as e:
    print(f"[ERROR] Failed to initialize pygame mixer: {e}")

# ==========================================
# Audio Setup and Siren Fallback Synthesis
# ==========================================

def create_fallback_siren():
    """
    Synthesizes a 1.0-second oscillating frequency wave to act as a siren.
    This runs if 'siren.mp3' is not present in the script directory, ensuring
    the application remains functional without external dependencies.
    """
    try:
        sample_rate = 44100
        duration = 1.0
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # Oscillation of frequency between 600 Hz and 1000 Hz, 2 times per second
        modulation_freq = 2.0
        frequency_sweep = 800 + 200 * np.sin(2 * np.pi * modulation_freq * t)
        
        # Integrate frequency to get continuous phase
        phase = 2 * np.pi * np.cumsum(frequency_sweep) / sample_rate
        
        # Generate sine wave and convert to 16-bit signed integers
        wave = np.sin(phase) * 32767
        wave = wave.astype(np.int16)
        
        # Convert to 2D array for stereo channel compatibility in pygame
        stereo_wave = np.repeat(wave[:, np.newaxis], 2, axis=1)
        
        # Generate the pygame Sound object
        sound = pygame.sndarray.make_sound(stereo_wave)
        print("[INFO] Synthesized custom fallback siren sound successfully.")
        return sound
    except Exception as e:
        print(f"[ERROR] Failed to synthesize fallback sound: {e}")
        return None

# Load or synthesize the siren sound
siren_loaded = False
fallback_sound = None
fallback_channel = None

if os.path.exists('siren.mp3'):
    try:
        pygame.mixer.music.load('siren.mp3')
        siren_loaded = True
        print("[INFO] Loaded 'siren.mp3' successfully.")
    except Exception as e:
        print(f"[WARNING] Failed to load 'siren.mp3': {e}. Creating synthesized fallback sound...")
        fallback_sound = create_fallback_siren()
else:
    print("[WARNING] 'siren.mp3' not found in current directory. Creating synthesized fallback sound...")
    fallback_sound = create_fallback_siren()

# Track siren playing state to prevent restarting/stuttering
siren_playing = False

def play_siren():
    global siren_playing, fallback_channel
    if not siren_playing:
        try:
            if siren_loaded:
                pygame.mixer.music.play(-1)  # -1 plays in an infinite loop
            elif fallback_sound is not None:
                fallback_channel = fallback_sound.play(-1)
            siren_playing = True
            print("[ALERT] Siren playing.")
        except Exception as e:
            print(f"[ERROR] Failed to play siren: {e}")

def stop_siren():
    global siren_playing, fallback_channel
    if siren_playing:
        try:
            if siren_loaded:
                pygame.mixer.music.stop()
            elif fallback_channel is not None:
                fallback_channel.stop()
                fallback_channel = None
            siren_playing = False
            print("[INFO] Siren stopped.")
        except Exception as e:
            print(f"[ERROR] Failed to stop siren: {e}")

# ==========================================
# Logging Helper
# ==========================================

def log_detection(is_start=True):
    """
    Saves the detection status along with the current date and time to 'fire_log.txt'.
    """
    try:
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{now}] - FIRE DETECTED!\n" if is_start else f"[{now}] - Fire cleared.\n"
        
        # Open in append mode to preserve previous logs
        with open("fire_log.txt", "a") as log_file:
            log_file.write(log_message)
        
        print(f"[LOG] {log_message.strip()}")
    except Exception as e:
        print(f"[ERROR] Failed to write to 'fire_log.txt': {e}")

# ==========================================
# Webcam and OpenCV Setup
# ==========================================

# Initialize video capture using default webcam (index 0)
cap = cv2.VideoCapture(0)

# Check if webcam opened successfully
if not cap.isOpened():
    print("[ERROR] Could not open webcam. Please check if camera is connected/accessible.")
    pygame.quit()
    sys.exit(1)

print("[INFO] Webcam initialized. Press 'Q' or 'q' in the window to exit.")

# State variables for tracking detection and implementing debouncing
fire_active = False
consecutive_fire_frames = 0
consecutive_no_fire_frames = 0

# Debounce thresholds (frames)
FIRE_TRIGGER_THRESHOLD = 3      # Frames of continuous fire required to trigger alarm
FIRE_CLEAR_THRESHOLD = 15       # Frames of continuous no-fire required to clear alarm

# Main frame processing loop
while True:
    # Read frame-by-frame from webcam
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Failed to grab frame from webcam. Exiting application.")
        break

    # Convert the frame from BGR (OpenCV default) to HSV color space
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Define color ranges in HSV space for detecting fire colors (red, orange, yellow)
    # Red wrap-around requires combining two separate range masks:
    # Range 1: Hue [0, 35] - covers Red (lower), Orange, and Yellow
    lower_fire1 = np.array([0, 50, 100])
    upper_fire1 = np.array([35, 255, 255])
    
    # Range 2: Hue [170, 180] - covers Red (upper) wrap-around
    lower_fire2 = np.array([170, 50, 100])
    upper_fire2 = np.array([180, 255, 255])

    # Threshold the HSV image to get only fire colors
    mask1 = cv2.inRange(hsv, lower_fire1, upper_fire1)
    mask2 = cv2.inRange(hsv, lower_fire2, upper_fire2)
    
    # Combine masks using bitwise OR
    mask = cv2.bitwise_or(mask1, mask2)

    # Perform morphological operations to clean up noise and close small gaps
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)   # Removes small speckles
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)  # Fills holes in detected regions

    # Find contours in the filtered binary mask
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Track if fire is detected in the current frame
    fire_in_current_frame = False

    # Process each contour to filter by area and draw boundaries
    for contour in contours:
        # Filter contours by minimum area to ignore minor noise or reflections
        if cv2.contourArea(contour) > 500:
            fire_in_current_frame = True
            
            # Obtain coordinates for the bounding box around the detected fire
            x, y, w, h = cv2.boundingRect(contour)
            
            # Draw a red bounding box around the contour
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)

    # ==========================================
    # State Machine & Debounce Logic
    # ==========================================
    if fire_in_current_frame:
        consecutive_fire_frames += 1
        consecutive_no_fire_frames = 0
        
        # Trigger alarm if fire is detected consistently for threshold frames
        if consecutive_fire_frames >= FIRE_TRIGGER_THRESHOLD:
            if not fire_active:
                fire_active = True
                log_detection(is_start=True)
                play_siren()
    else:
        consecutive_no_fire_frames += 1
        consecutive_fire_frames = 0
        
        # Clear alarm if fire is absent consistently for threshold frames
        if consecutive_no_fire_frames >= FIRE_CLEAR_THRESHOLD:
            if fire_active:
                fire_active = False
                log_detection(is_start=False)
                stop_siren()

    # Display Warning Message if fire state is active
    if fire_active:
        # Draw "FIRE DETECTED!" text in large bold red at the top-left of the window
        cv2.putText(
            frame, 
            "FIRE DETECTED!", 
            (30, 60), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            1.5, 
            (0, 0, 255), 
            3, 
            cv2.LINE_AA
        )

    # Display the resulting frame in a window
    cv2.imshow("Fire Detection System", frame)

    # Wait for key press and check if user wants to exit
    # 0xFF masks cv2.waitKey to match keyboard characters correctly
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q') or key == ord('Q'):
        print("[INFO] Quit key ('Q'/'q') pressed. Exiting application...")
        break

# Cleanup resources
print("[INFO] Releasing webcam and closing windows...")
cap.release()
cv2.destroyAllWindows()

# Stop alarm and quit pygame mixer
stop_siren()
try:
    pygame.quit()
    print("[INFO] Pygame mixer shut down successfully.")
except Exception as e:
    print(f"[ERROR] Error during pygame cleanup: {e}")

print("[INFO] Execution finished. Safe environment.")
