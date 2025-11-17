import socket
import cv2
import numpy as np
import keyboard
import json


WORKER_IP = "127.0.0.1"  # ← replace with your worker (game PC) IP
VIDEO_PORT = 5000
CONTROL_PORT = 6000

video_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
video_socket.bind(('', VIDEO_PORT))

control_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

print("🎮 Cloud Game Stream started!")
print("⌨ Press arrow keys / space to play | ESC to quit")


def send_key(event_type, key):
    message = json.dumps({"type": event_type, "key": key}).encode()
    control_socket.sendto(message, (WORKER_IP, CONTROL_PORT))

pressed_keys = set()

while True:
    # Receive and display stream
    try:
        total_chunks, _ = video_socket.recvfrom(1024)
        total_chunks = int(total_chunks.decode())
        chunks = b''

        for _ in range(total_chunks):
            packet, _ = video_socket.recvfrom(65535)
            chunks += packet

        frame = cv2.imdecode(np.frombuffer(chunks, np.uint8), cv2.IMREAD_COLOR)
        cv2.imshow("🎮 Hill Climb Cloud Play", frame)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

    # Check keyboard input
    keys = ["up", "down", "left", "right", "space"]

    for key in keys:
        if keyboard.is_pressed(key):
            if key not in pressed_keys:
                send_key("press", key)
                pressed_keys.add(key)
        elif key in pressed_keys:
            send_key("release", key)
            pressed_keys.remove(key)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cv2.destroyAllWindows()
