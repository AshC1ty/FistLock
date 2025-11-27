#!/home/ghost/.pyenv/versions/fistlock/bin/python3
import cv2
import mediapipe as mp
import subprocess
import time

FINGER_HOLD_DURATION = 0.1

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Could not open webcam.")
    exit(1)

open_fingers_detected = False
open_fingers_time = 0

closed_fingers_detected = False
closed_fingers_time = 0

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = hands.process(rgb_frame)

        fingers_status = []

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                landmarks = hand_landmarks.landmark
                # Draw hand landmarks on the frame
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                
                # For index (tip id 8, pip id 6), middle (12 vs 10),
                # ring (16 vs 14), and pinky (20 vs 18)
                for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
                    if landmarks[tip].y < landmarks[pip].y:
                        fingers_status.append(1)  # Finger is open
                    else:
                        fingers_status.append(0)  # Finger is closed

        if fingers_status:
            if sum(fingers_status) == 4:  # All fingers open
                if not open_fingers_detected:
                    open_fingers_detected = True
                    open_fingers_time = time.time()
                elif time.time() - open_fingers_time >= FINGER_HOLD_DURATION:
                    closed_fingers_detected = False  # Reset closed detection
            elif sum(fingers_status) == 0 and open_fingers_detected:  # All fingers closed
                if not closed_fingers_detected:
                    closed_fingers_detected = True
                    closed_fingers_time = time.time()
                elif time.time() - closed_fingers_time >= FINGER_HOLD_DURATION:
                    print("Gesture detected. Locking screen with swaylock.")
                    subprocess.run(["playerctl", "--all-players", "pause"])
                    subprocess.Popen(["swaylock"])
                    open_fingers_detected = False
                    closed_fingers_detected = False
                    time.sleep(1)
            else:
                open_fingers_detected = False
                closed_fingers_detected = False

        # Display the camera feed with hand landmarks
        #cv2.imshow("Hand Gesture Detection", frame)
        #if cv2.waitKey(1) & 0xFF == ord('q'):
        #    break

except KeyboardInterrupt:
    print("Script terminated by user.")

finally:
    cap.release()
    hands.close()
    cv2.destroyAllWindows()

