# Real-Time OCR Text Extractor

An Artificial Intelligence coursework project: a desktop app that reads printed text from a live webcam feed and exports it to PDF.

## How it works

- Frames are converted to grayscale, denoised and thresholded before OCR
- Tesseract runs on a background thread so the video stays responsive
- Recognised text appears beside the camera feed; press **S** to save it as a timestamped PDF

## Run it

1. Install [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)
2. If it is not in `C:\Program Files\Tesseract-OCR`, update the path at the top of `text_extractor.py`
3. Install the packages and start the app:

```bash
pip install -r requirements.txt
python text_extractor.py
```

Recognised text is also appended to `results.txt` in the folder you run it from.

**Built with:** Python, OpenCV, Tesseract, Tkinter, ReportLab. Code was written with AI assistance (DeepSeek through OpenCode).
