import socket
import threading
import cv2
import numpy as np
import mss
import pyautogui
import math
import json

# 🔧 Configuration
VIDEO_PORT = 5000
CONTROL_PORT = 6000
CLIENT_IP = "127.0.0.1"   # ← replace with your client’s IP
CHUNK_SIZE = 60000

pyautogui.FAILSAFE = False

# 🎥 Screen streaming


def video_stream():
    sct = mss.mss()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print("🎥 Streaming video to client...")

    while True:
        frame = np.array(sct.grab(sct.monitors[1]))
        frame = cv2.resize(frame, (640, 360))
        _, encoded = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 40])
        data = encoded.tobytes()

        total_chunks = math.ceil(len(data) / CHUNK_SIZE)
        sock.sendto(str(total_chunks).encode(), (CLIENT_IP, VIDEO_PORT))

        for i in range(total_chunks):
            start = i * CHUNK_SIZE
            end = start + CHUNK_SIZE
            sock.sendto(data[start:end], (CLIENT_IP, VIDEO_PORT))

# 🎮 Control listener (keyboard control)


def control_listener():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("", CONTROL_PORT))
    print("🎮 Waiting for keyboard commands from client...")

    while True:
        data, _ = sock.recvfrom(1024)
        msg = json.loads(data.decode())

        event_type = msg.get("type")
        key = msg.get("key")

        try:
            if event_type == "press":
                pyautogui.keyDown(key)
            elif event_type == "release":
                pyautogui.keyUp(key)
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

# 🧵 Run threads
if __name__ == "__main__":
    threading.Thread(target=video_stream, daemon=True).start()
    control_listener()
