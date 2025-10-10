# Silent Comm HUD

Project: Silent Comm HUD — a real-time alert and communication system that detects urgent sounds (using change-in-tone / tone-delta) and displays them on a web-based HUD.

## Summary

Silent Comm HUD uses a Python Flask backend with Socket.IO to send structured alerts to a browser-based HUD. The detection logic is based on a change-in-tone (tone delta) approach: short-time audio features are monitored and sudden deltas indicate potential urgency (raised voice, alarm, shout). This repo contains a lightweight demo server and a stub `detect_urgency.py` you can replace with a real audio capture + analysis implementation.

## Structure

- `app.py` or `app.py.txt` — Flask + Socket.IO server that emits `new_alert` events.
- `detect_urgency.py` — detection stub. Replace with a real implementation using PyAudio/sounddevice and librosa or similar.
- `requirements.txt` — required Python packages for the demo server.
Note: this repo no longer includes a frontend; use your existing HUD frontend. The server emits Socket.IO `new_alert` events with payload { message: string, type: 'info'|'critical'|string }.

## Tone-delta urgency

The detection approach used for urgency is a "tone delta" or change-in-tone model. In practice:

- capture short frames (~20-50 ms)
- compute a spectral feature (e.g., spectral centroid or MFCC)
- compute the difference (delta) between consecutive frames
- if the delta exceeds a threshold or matches a learned pattern, mark as `critical`

This method is simple and lightweight. For production, consider adding noise-robust preprocessing, smoothing, and a small classifier to reduce false positives.

## Run locally

1. Create a virtualenv and install requirements:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Start the server:

```powershell
python app.py
```

3. Connect your frontend to the server and listen for `new_alert` events to display alerts.

## Deployment & running like a public site

If you want this to run publicly (like Google/YouTube), use a production setup:

- Containerize with the provided `Dockerfile` and run behind a reverse proxy (Nginx) that handles HTTPS and routing.
- Use `gunicorn` with the `eventlet` worker for Socket.IO support (Procfile and Dockerfile are provided).
- For horizontal scaling across multiple processes or machines, configure a message queue (Redis) and update `SocketIO` to use Redis as the message queue backend. This lets multiple Gunicorn workers and instances broadcast events to all connected clients.

Typical stack:

1. Build Docker image and run with a process manager or in Kubernetes.
2. Put Nginx in front to terminate TLS (Let's Encrypt), forward WebSocket/HTTP traffic to your app, and serve static assets.
3. Use Redis for Socket.IO message queue to scale across processes/hosts.

Security and performance notes:

- Always use HTTPS in production. Use Let's Encrypt certificates and automatic renewal.
- Protect port 5000 with a firewall; only allow the reverse proxy to talk to the app.
- Add rate limiting and authentication on the REST endpoints if required.

