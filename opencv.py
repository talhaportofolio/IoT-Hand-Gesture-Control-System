import cv2
import mediapipe as mp
import paho.mqtt.client as mqtt
import time

# MQTT setup
broker = "broker.hivemq.com"
port = 1883
topic = "proyek/lampu"

client = mqtt.Client(client_id="PythonPublisher")  # ✅ kasih clientId unik
client.connect(broker, port, 60)

# Mediapipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# Fungsi hitung jari
def count_fingers(hand_landmarks, hand_label):
    finger_tips = [8, 12, 16, 20]   # ujung jari
    finger_pips = [6, 10, 14, 18]   # sendi bawah
    count = 0

    # cek jempol
    if hand_label == "Right":
        if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
            count += 1
    else:  # Left hand
        if hand_landmarks.landmark[4].x > hand_landmarks.landmark[3].x:
            count += 1

    # cek 4 jari lain
    for tip, pip in zip(finger_tips, finger_pips):
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[pip].y:
            count += 1

    return count

# Kamera
cap = cv2.VideoCapture(0)

# Variabel kontrol untuk publish
last_sent = None
last_time = 0

while cap.isOpened():
    success, image = cap.read()
    if not success:
        continue

    image = cv2.flip(image, 1)
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_image)

    finger_count = 0
    if results.multi_hand_landmarks:
        for hand_landmarks, hand_handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
            hand_label = hand_handedness.classification[0].label
            finger_count = count_fingers(hand_landmarks, hand_label)
            mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    # ✅ Kirim ke MQTT hanya jika berubah & jeda minimal 0.3 detik
    if finger_count != last_sent and time.time() - last_time > 0.3:
        client.publish(topic, str(finger_count))
        print(f"Jumlah jari: {finger_count} -> terkirim ke MQTT")
        last_sent = finger_count
        last_time = time.time()

    # Tampilan di layar
    cv2.putText(image, f"Fingers: {finger_count}", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    cv2.imshow("Hand Detection", image)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
