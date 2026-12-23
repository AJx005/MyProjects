# Real-Time Fire Detection

An Artificial Intelligence coursework project that watches a webcam for fire-like colours, then shows a warning, sounds an alarm and logs the time.

## How it works

1. Convert each frame to HSV and keep red, orange and yellow pixels
2. Clean up noise with morphological operations
3. Draw boxes around regions larger than 500 pixels
4. Trigger after 3 consecutive detections and clear after 15 clean frames, so the alarm does not flicker

## Run it

```bash
pip install -r requirements.txt
python fire_detection.py
```

Press **Q** to quit. The alarm is synthesised in code; add your own `siren.mp3` to replace it.

## Limitations

It detects colour, not fire, so orange clothing or warm lighting can set it off. It is a learning project and **not a safety device**. A trained object detection model would be the next step.

**Built with:** Python, OpenCV, NumPy, pygame. Code was written with AI assistance (DeepSeek through OpenCode).
