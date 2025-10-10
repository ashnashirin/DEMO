import socketio
import tkinter as tk
from PIL import Image, ImageTk
import threading
import os
from detect_urgency import detect_urgency  # make sure this exists

# --- Socket.IO client setup ---
sio = socketio.Client()

# --- GUI Setup ---
root = tk.Tk()
root.title("Silent Comm HUD")
root.geometry("500x400")
root.configure(bg="#101010")

# Alert text
alert_label = tk.Label(root, text="Waiting for alerts...", fg="white", bg="#101010", font=("Arial", 16))
alert_label.pack(pady=10)

# GIF display container
gif_container = tk.Frame(root, bg="#101010")
gif_container.pack(pady=10)

# --- Keyword -> GIF mapping ---
keywords_to_gif = {
    "evacuate": "gifs/evacuate.gif",
    "zone": "gifs/zone.gif",
    "intruder": "gifs/intruder.gif",
    "medical": "gifs/medical.gif",
    "caution": "gifs/caution.gif",
}

# --- Load GIF frames ---
gif_frames = {}
for keyword, path in keywords_to_gif.items():
    if os.path.exists(path):
        try:
            gif = Image.open(path)
            frames = []
            while True:
                frames.append(ImageTk.PhotoImage(gif.copy()))
                gif.seek(len(frames))
        except EOFError:
            pass
        gif_frames[keyword] = frames

# --- Animate GIFs ---
def animate_gifs(frames_list, labels):
    for i, frames in enumerate(frames_list):
        if frames:
            frame_idx = labels[i].frame_idx % len(frames)
            labels[i].config(image=frames[frame_idx])
            labels[i].frame_idx += 1
    root.after(150, lambda: animate_gifs(frames_list, labels))

# --- Pulse effect for critical alerts ---
pulse_state = 0
def pulse_background():
    global pulse_state
    if getattr(root, "critical", False):
        color = "#ff6666" if pulse_state % 2 == 0 else "#ff3333"
        gif_container.config(bg=color)
        alert_label.config(bg=color)
        pulse_state += 1
    else:
        gif_container.config(bg="#101010")
        alert_label.config(bg="#ffffff")
    root.after(500, pulse_background)

# --- Parse alert text into keywords ---
def parse_alert(text):
    text_clean = text.lower().replace("!", "").replace(".", "")
    words = text_clean.split()
    return [w for w in words if w in gif_frames]

# --- Display alert in HUD ---
def display_alert(message, alert_type):
    words = parse_alert(message)

    # Clear previous GIFs
    for widget in gif_container.winfo_children():
        widget.destroy()

    frames_list = []
    labels = []

    for word in words:
        label = tk.Label(gif_container, bg="#101010")
        label.pack(side=tk.LEFT, padx=5)
        label.frame_idx = 0
        labels.append(label)
        frames_list.append(gif_frames[word])

    if frames_list:
        animate_gifs(frames_list, labels)

    # Update alert text
    alert_label.config(text=message)

    # Set critical flag for pulse
    root.critical = alert_type == "critical"

# --- Socket.IO events ---
@sio.event
def connect():
    print("✅ Connected to backend")

@sio.event
def disconnect():
    print("❌ Disconnected from backend")

@sio.on("new_alert")
def on_new_alert(data):
    print("📢 Alert received:", data)
    message = data.get("message", "No message")
    alert_type = data.get("type", "info")
    display_alert(message, alert_type)

# --- Run Socket.IO client in separate thread ---
import socketio

sio = socketio.Client()

@sio.event
def connect():
    print("✅ Connected to backend")

@sio.event
def disconnect():
    print("❌ Disconnected from backend")

@sio.on("new_alert")
def on_new_alert(data):
    print("📢 Alert received:", data)

try:
    sio.connect("http://127.0.0.1:5000")
    sio.wait()
except Exception as e:
    print("❌ Socket.IO connection failed:", e)

threading.Thread(target=run_socket, daemon=True).start()

# --- Start pulse effect ---
pulse_background()

# --- Audio listener for live mic detection ---
def audio_listener():
    while True:
        try:
            alert_type = detect_urgency()
            message = "Simulated Announcement!"
            display_alert(message, alert_type)
        except Exception as e:
            print("Audio listener error:", e)

threading.Thread(target=audio_listener, daemon=True).start()

# --- Start GUI ---
root.mainloop()
