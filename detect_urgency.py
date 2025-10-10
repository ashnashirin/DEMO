"""detect_urgency.py

Demo/stub detection module for Silent Comm HUD.

Notes and approach (how to implement real detection):
- The detection strategy used by the project is "tone delta" (change-in-tone).
  Compute a short-time spectral feature (for example, spectral centroid,
  spectral flux, or a Mel-frequency feature) over short frames (~20-50 ms).
  Compare the feature between consecutive frames (the "delta"). Large
  sudden deltas indicate an abrupt change in tone which can be used as a
  proxy for urgency (e.g., a raised voice, alarm tone, or shout).

- A full implementation would use PyAudio or sounddevice to capture audio
  frames, librosa or numpy/scipy to compute STFT/MFCC/centroid, then a
  simple threshold on the delta or a small classifier to decide urgency.

This file provides a safe demo fallback so the server runs without
audio dependencies. It exposes a single function:
    detect_urgency() -> str  # returns 'critical' or 'info'

Set environment variable DETECT_MODE=demo|random to control behaviour; in
real deployments replace this module with a proper implementation.
"""

import os
import random
import logging


def detect_urgency():
    """Return 'critical' or 'info'.

    Demo behaviour:
    - If DETECT_MODE=="demo" (default), return 'critical' ~10% of the time.
    - Otherwise return 'info'.

    Replace this stub with a real audio analysis implementation when ready.
    """
    mode = os.environ.get("DETECT_MODE", "demo")
    if mode == "demo":
        # Simulate an urgent event ~10% of the time
        return "critical" if random.random() < 0.1 else "info"

    # Placeholder for a real detector. Keep returning non-urgent to avoid
    # false alarms when not implemented.
    logging.debug("detect_urgency running in non-demo mode but no implementation is present")
    return "info"


if __name__ == "__main__":
    # Quick smoke test
    print([detect_urgency() for _ in range(10)])
