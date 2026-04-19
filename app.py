import gradio as gr
import cv2
import numpy as np
from predictor import DrowsinessPredictor
import tempfile
import time

# =============================
# CONFIG
# =============================
last_alarm_time = 0
COOLDOWN = 0.5 # aman & jelas bunyi (boleh 0.3 kalau mau lebih cepat)

predictor = DrowsinessPredictor()
IMG_SIZE = (96, 96)

# =============================
# PREPROCESS
# =============================
def preprocess(frame):
    frame = cv2.resize(frame, IMG_SIZE)
    frame = frame.astype(np.float32) / 255.0
    return np.expand_dims(frame, axis=0)

# =============================
# DETECT
# =============================
def core_detect(frame):
    try:
        x = preprocess(frame)
        result = predictor.predict(x)
        label = result["class_name"]

        if label == "yawn":
            return "🚨 YAWN DETECTED", True
        elif label == "closed_eye":
            return "🚨 EYES CLOSED", True
        else:
            return "🟢 NORMAL", False

    except Exception as e:
        print("ERROR:", e)
        return "ERROR", False

# =============================
# AUDIO (STABIL TANPA TRIK)
# =============================
def get_audio(alarm):
    global last_alarm_time
    now = time.time()

    if alarm and (now - last_alarm_time > COOLDOWN):
        last_alarm_time = now
        return "assets/alaram.mp3"   # TANPA ?time, TANPA hack

    return None

# =============================
# WEBCAM
# =============================
def detect_webcam(frame):
    if frame is None:
        return None, "", "", None

    frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    status, alarm = core_detect(frame_bgr)

    color = (0,255,0)
    if alarm:
        color = (0,0,255)

    cv2.putText(frame_bgr, status, (20,40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

    alarm_text = "🚨 MENGANTUK !!!" if alarm else ""
    audio = get_audio(alarm)

    return frame_rgb, status, alarm_text, audio

# =============================
# IMAGE
# =============================
def detect_image(frame):
    if frame is None:
        return None, "", "", None

    status, alarm = core_detect(frame)

    if alarm:
        label = "🚨 MENGANTUK"
        color = (0,0,255)
    else:
        label = "🟢 TIDAK MENGANTUK"
        color = (0,255,0)

    cv2.putText(frame, status, (20,40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    cv2.putText(frame, label, (20,80),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    audio = get_audio(alarm)

    return frame, status, label, audio

# =============================
# VIDEO
# =============================
def detect_video(video):
    if video is None:
        return None

    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        return None

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 20

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    temp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    temp.close()

    out = cv2.VideoWriter(
        temp.name,
        cv2.VideoWriter_fourcc(*'mp4v'),
        fps,
        (width, height)
    )

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        status, alarm = core_detect(frame)

        color = (0,255,0)
        if alarm:
            color = (0,0,255)
            cv2.putText(frame, "!!! MENGANTUK !!!", (20,80),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

        cv2.putText(frame, status, (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

        out.write(frame)

    cap.release()
    out.release()

    return temp.name

# =============================
# UI
# =============================
with gr.Blocks() as demo:

    gr.Markdown("# 🚗 DRIVER DROWSINESS DETECTION (FINAL STABLE)")

    with gr.Row():
        cam = gr.Image(sources=["webcam"], streaming=True)
        out = gr.Image()

    status = gr.Textbox(label="Status")
    alarm = gr.Textbox(label="Alarm")

    alarm_audio = gr.Audio(type="filepath", autoplay=True)

    cam.stream(
        detect_webcam,
        cam,
        [out, status, alarm, alarm_audio]
    )

    gr.Markdown("## 📷 Upload Gambar")
    img = gr.Image()
    img_out = gr.Image()

    img.change(
        detect_image,
        img,
        [img_out, status, alarm, alarm_audio]
    )

    gr.Markdown("## 🎥 Upload Video")
    video = gr.Video()
    video_out = gr.Video()

    video.change(
        detect_video,
        video,
        video_out
    )

    # 🔥 tombol test audio (biar kamu yakin)
    def test_audio():
        return "assets/alaram.mp3"

    btn = gr.Button("TEST AUDIO")
    btn.click(test_audio, None, alarm_audio)

demo.launch()