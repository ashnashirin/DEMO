from flask import Flask, request, jsonify, send_from_directory
from flask_socketio import SocketIO
import threading
import time
import os
import logging

# Try to import the audio detection module; fall back to a demo stub
try:
    from detect_urgency import detect_urgency
except Exception as _exc:
    logging.warning("detect_urgency import failed (%s). Using demo fallback.", _exc)
    import random
    def detect_urgency():
        # Demo: return 'critical' occasionally
        return {"type": "critical" if random.random() < 0.12 else "info", "message": "Simulated event", "confidence": round(random.random(), 2)}


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

app = Flask(__name__, static_folder='static')
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")


@app.route('/')
def index():
    # Serve the frontend HUD
    return send_from_directory(app.static_folder, 'frontend.html')


@app.route('/send-alert', methods=['POST'])
def send_alert():
    data = request.get_json() or {}
    payload = {
        'message': data.get('message', 'No message'),
        'type': data.get('type', 'info'),
        'confidence': data.get('confidence'),
        'timestamp': time.time()
    }
    # emit to all connected clients (no 'broadcast' keyword)
    socketio.emit('new_alert', payload)
    logging.info('ALERT RECEIVED: %s', payload)
    return jsonify({'status': 'Alert sent!', 'payload': payload})


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'audio_loop_enabled': os.environ.get('AUDIO_LOOP_ENABLED', '1') == '1'})


def audio_alert_loop():
    interval = int(os.environ.get('ALERT_INTERVAL', '10'))
    logging.info('Audio alert loop starting (interval=%s seconds)', interval)
    while os.environ.get('AUDIO_LOOP_ENABLED', '1') == '1':
        try:
            result = detect_urgency()
            # normalize result into payload
            if isinstance(result, dict):
                payload = {
                    'message': result.get('message', 'Detected sound'),
                    'type': result.get('type', 'info'),
                    'confidence': result.get('confidence'),
                    'timestamp': time.time()
                }
            else:
                payload = {'message': str(result), 'type': 'info', 'timestamp': time.time()}

            # emit updates
            socketio.emit('new_alert', payload)
            logging.info('EMITTED alert: %s', payload)
        except Exception:
            logging.exception('Audio alert error')
        time.sleep(interval)


if __name__ == '__main__':
    if os.environ.get('AUDIO_LOOP_ENABLED', '1') == '1':
        threading.Thread(target=audio_alert_loop, daemon=True).start()

    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', '5000'))
    debug = os.environ.get('DEBUG', '0') == '1'
    logging.info('Starting server on %s:%s (debug=%s)', host, port, debug)
    socketio.run(app, host=host, port=port, debug=debug, use_reloader=False)
from flask import Flask, request, jsonify
from flask_socketio import SocketIO
import threading
import time
import os
import logging

# This file is a lightweight demo server for "Silent Comm HUD".
# It runs a Flask + Socket.IO backend which emits alerts to connected
# web frontends. The detection logic uses change-in-tone (tone delta)
# to declare urgency; see detect_urgency.py for the detection stub and
# notes about implementing real tone-change detection with PyAudio/librosa.

# --- Try to import the audio detection module; fall back to a demo stub ---
try:
    from detect_urgency import detect_urgency
except Exception as _exc:
    logging.warning("detect_urgency import failed (%s). Using demo fallback.", _exc)

# --- Logging and configuration ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

# --- Flask + SocketIO ---
app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

@app.route("/")
def index():
    """Root endpoint to show server is alive."""
    return """
    <html>
    <head><title>Silent Comm HUD Server</title></head>
    <body style="background-color:#101010; color:white; font-family:Arial; text-align:center; padding-top:50px;">
        <h1>🛰 Silent Comm HUD Server is Running</h1>
        <p>Backend active at <b>http://127.0.0.1:5000</b></p>
        <p>Send alerts to <code>/send-alert</code> using POST requests.</p>
        <p>Check system status at <code>/health</code>.</p>
    </body>
    </html>
    """

@app.route("/send-alert", methods=["POST"])
def send_alert():
    data = request.get_json() or {}
    message = data.get("message", "No message")
    alert_type = data.get("type", "info")
    socketio.emit("new_alert", {"message": message, "type": alert_type}, broadcast=True)
    logging.info("ALERT RECEIVED: %s %s", message, alert_type)
    return jsonify({"status": "Alert sent!"})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "audio_loop_enabled": os.environ.get("AUDIO_LOOP_ENABLED", "1") == "1",
    })


def audio_alert_loop():
    interval = int(os.environ.get("ALERT_INTERVAL", "10"))
    logging.info("Audio alert loop starting (interval=%s seconds)", interval)
    while os.environ.get("AUDIO_LOOP_ENABLED", "1") == "1":
        try:
            alert_type = detect_urgency()
            message = "Fire in Zone A!" if alert_type == "critical" else "All clear."
            socketio.emit("new_alert", {"message": message, "type": alert_type}, broadcast=True)
            logging.info("📢 Sent alert: %s, type: %s", message, alert_type)
            time.sleep(interval)
        except Exception:
            logging.exception("Audio alert error")
            time.sleep(5)


if __name__ == "__main__":
    if os.environ.get("AUDIO_LOOP_ENABLED", "1") == "1":
        threading.Thread(target=audio_alert_loop, daemon=True).start()

    # Bind to 0.0.0.0 by default so other devices on the local network can connect.
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("DEBUG", "0") == "1"

    logging.info("Starting server on %s:%s (debug=%s)", host, port, debug)
    socketio.run(app, host=host, port=port, debug=debug, use_reloader=False)
from flask import Flask, request, jsonify

app = Flask(__name__)

# Endpoint to receive alerts
@app.route("/send-alert", methods=["POST"])
def send_alert():
    data = request.get_json()  # This gets the data from the frontend or AI
    print("ALERT RECEIVED:", data)  # For now, just print it in console
    return jsonify({"status": "Alert received!"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)