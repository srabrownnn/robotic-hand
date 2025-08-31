import cv2
import mediapipe as mp
import requests

# ESP8266 Web Server IP
ESP_IP = "http://192.168.181.94"

# Setup MediaPipe Hands
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.8, min_tracking_confidence=0.8)

# Webcam
cap = cv2.VideoCapture(0)

# Previous states
prev_direction = ""
prev_gripper = ""
prev_wrist = ""

def send_command(cmd):
    try:
        requests.get(f"{ESP_IP}/move?dir={cmd}", timeout=0.3)
        print(f"📡 Sent: {cmd}")
    except Exception as e:
        print(f"⚠️ Error: {e}")

def is_pinch(lm):
    thumb, index = lm[4], lm[8]
    dist = ((thumb.x - index.x)**2 + (thumb.y - index.y)**2)**0.5
    return dist < 0.06

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    h, w, _ = frame.shape
    direction, gripper, wrist = "center", None, None
    multi_hand_landmarks = result.multi_hand_landmarks
    hand_count = len(multi_hand_landmarks) if multi_hand_landmarks else 0

    if multi_hand_landmarks:
        for i, hand in enumerate(multi_hand_landmarks):
            mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)
            lm = hand.landmark

            if i == 0:
                # Movement control (first hand)
                cx, cy = int(lm[9].x * w), int(lm[9].y * h)
                index_y = int(lm[8].y * h)

                if cx < w * 0.3: direction = "left"
                elif cx > w * 0.7: direction = "right"
                elif index_y < h * 0.3: direction = "forward"
                elif index_y > h * 0.7: direction = "back"
                else: direction = "center"

                gripper = "close" if is_pinch(lm) else "open"

        if hand_count == 2:
            wrist = "up"
        else:
            wrist = "stop"

    # Send commands to ESP
    if direction != prev_direction:
        send_command(direction)
        prev_direction = direction

    if gripper and gripper != prev_gripper:
        send_command(gripper)
        prev_gripper = gripper

    if wrist and wrist != prev_wrist:
        send_command(wrist)
        prev_wrist = wrist

    # Display on screen
    cv2.putText(frame, f"Direction: {direction.upper()}", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    if gripper:
        cv2.putText(frame, f"Gripper: {gripper.upper()}", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    if wrist:
        cv2.putText(frame, f"Wrist: {wrist.upper()}", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(frame, f"Hands Detected: {hand_count}", (10, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

    cv2.imshow("Robotic Hand Controller", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
