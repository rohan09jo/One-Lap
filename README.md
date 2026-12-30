# One Lap
Compares two F1 drivers' fastest laps and explains, braking zone by braking zone, where time is gained.

## Run
    pip install -r requirements.txt
    streamlit run app.py
    python -m pytest

## Method
- Braking zone: brake onset, then minimum speed, then return to 90%+ throttle.
- Delta: lap time interpolated onto a shared 5 m distance grid.

## Limitations
Public telemetry is low-rate and brake is only on/off. Distance is integrated from speed,
so it drifts between drivers. Treat small gaps as indicative, not exact.
