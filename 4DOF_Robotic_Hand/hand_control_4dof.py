import cv2
import mediapipe as mp
import requests

ESP_IP = "http://192.168.181.94"

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1)

cap = cv2.VideoCapture(0)
prev_direction = ""
prev_gripper = ""

def send_command(cmd):
    try:
        requests.get(f"{ESP_IP}/move?dir={cmd}", timeout=0.3)
        print(f"📡 Sent to ESP: {cmd}")
    except:
        print("⚠️ Failed to send to ESP")

def finger_pinch(hand_landmarks):
    # Thumb tip = 4, Index finger tip = 8
    thumb_tip = hand_landmarks.landmark[4]
    index_tip = hand_landmarks.landmark[8]
    # Calculate Euclidean distance between thumb tip and index tip
    dist = ((thumb_tip.x - index_tip.x)**2 + (thumb_tip.y - index_tip.y)**2)**0.5
    # Threshold can be tuned (smaller means pinch closer)
    return dist < 0.04

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)
    h, w, _ = frame.shape
    direction = "center"
    gripper = None

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Calculate palm center (landmark 9)
            cx = int(hand_landmarks.landmark[9].x * w)
            cy = int(hand_landmarks.landmark[9].y * h)

            # Determine direction based on palm position
            if cx < w * 0.3:
                direction = "left"
            elif cx > w * 0.7:
                direction = "right"
            elif cy < h * 0.3:
                direction = "forward"
            elif cy > h * 0.7:
                direction = "back"
            else:
                direction = "center"

            cv2.circle(frame, (cx, cy), 10, (0, 255, 0), -1)

            # Detect pinch for gripper control
            if finger_pinch(hand_landmarks):
                gripper = "close"
            else:
                gripper = "open"

    # Send direction command if changed
    if direction != prev_direction:
        send_command(direction)
        prev_direction = direction

    # Send gripper command if changed and detected
    if gripper and gripper != prev_gripper:
        send_command(gripper)
        prev_gripper = gripper

    # Show current direction and gripper state on frame
    cv2.putText(frame, f"Direction: {direction.upper()}", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
    if gripper:
        cv2.putText(frame, f"Gripper: {gripper.upper()}", (10, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 0, 0), 3)

    cv2.imshow("4DOF Hand + Gripper Control", frame)

    key = cv2.waitKey(1) & 0xFF
    # Manual override keyboard commands
    if key == ord('w'):
        send_command("up")
    elif key == ord('s'):
        send_command("down")
    elif key == ord('o'):
        send_command("open")
        prev_gripper = "open"
    elif key == ord('c'):
        send_command("close")
        prev_gripper = "close"
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
