import threading
import tkinter as tk
from datetime import datetime
from tkinter import scrolledtext

import cv2
import pytesseract
from PIL import Image, ImageTk
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas as pdf_canvas

# ── Tesseract path (Windows) ─────────────────────────────────────────────────
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# ── Frame update interval (ms) ───────────────────────────────────────────────
FRAME_INTERVAL_MS = 30   # ~33 fps display refresh
OCR_INTERVAL_MS   = 800  # run OCR every 800 ms to avoid CPU overload


# ─────────────────────────────────────────────────────────────────────────────
def preprocess(frame):
    """Grayscale → Denoise → Adaptive Threshold."""
    gray     = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, h=10)
    thresh   = cv2.adaptiveThreshold(
        denoised,
        maxValue=255,
        adaptiveMethod=cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        thresholdType=cv2.THRESH_BINARY,
        blockSize=31,
        C=15,
    )
    return thresh


# ─────────────────────────────────────────────────────────────────────────────
class TextExtractorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Text Extractor")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(False, False)

        self.cap         = None
        self.running     = False
        self._ocr_busy   = False          # prevent overlapping OCR calls
        self._last_frame = None           # shared between display and OCR threads
        self._cam_photo  = None           # PhotoImage reference (prevents GC)
        self._cam_img_id = None           # Canvas image item id

        self._build_ui()

    # ── UI construction ───────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Title bar ────────────────────────────────────────────────────────
        title = tk.Label(
            self.root,
            text="📷  Real-Time Text Extractor",
            font=("Segoe UI", 16, "bold"),
            bg="#1e1e2e",
            fg="#cdd6f4",
            pady=10,
        )
        title.pack(fill="x")

        # ── Main content row ─────────────────────────────────────────────────
        content = tk.Frame(self.root, bg="#1e1e2e", padx=12, pady=4)
        content.pack(fill="both", expand=True)

        # Left — camera feed
        left = tk.Frame(content, bg="#1e1e2e")
        left.pack(side="left", padx=(0, 10))

        cam_label_text = tk.Label(
            left, text="Camera Feed",
            font=("Segoe UI", 10, "bold"),
            bg="#1e1e2e", fg="#89b4fa",
        )
        cam_label_text.pack(anchor="w")

        self.cam_canvas = tk.Canvas(
            left,
            width=480, height=360,
            bg="#11111b",
            highlightthickness=0,
        )
        self.cam_canvas.pack()

        # Right — extracted text
        right = tk.Frame(content, bg="#1e1e2e")
        right.pack(side="left", fill="both", expand=True)

        txt_label = tk.Label(
            right, text="Extracted Text",
            font=("Segoe UI", 10, "bold"),
            bg="#1e1e2e", fg="#89b4fa",
        )
        txt_label.pack(anchor="w")

        self.text_box = scrolledtext.ScrolledText(
            right,
            width=38, height=22,
            font=("Consolas", 11),
            bg="#181825",
            fg="#cdd6f4",
            insertbackground="#cdd6f4",
            relief="flat",
            wrap="word",
            state="disabled",
        )
        self.text_box.pack(fill="both", expand=True)

        # ── Bottom controls ───────────────────────────────────────────────────
        controls = tk.Frame(self.root, bg="#1e1e2e", pady=10)
        controls.pack()

        self.toggle_btn = tk.Button(
            controls,
            text="▶  Start",
            font=("Segoe UI", 11, "bold"),
            width=14,
            bg="#a6e3a1",
            fg="#1e1e2e",
            activebackground="#94d18f",
            relief="flat",
            cursor="hand2",
            command=self.toggle,
        )
        self.toggle_btn.pack(side="left", padx=6)

        clear_btn = tk.Button(
            controls,
            text="🗑  Clear",
            font=("Segoe UI", 11),
            width=14,
            bg="#313244",
            fg="#cdd6f4",
            activebackground="#45475a",
            relief="flat",
            cursor="hand2",
            command=self.clear_text,
        )
        clear_btn.pack(side="left", padx=6)

        # ── Status bar ────────────────────────────────────────────────────────
        self.status_var = tk.StringVar(value="Idle — press Start to begin.")
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Segoe UI", 9),
            bg="#181825",
            fg="#6c7086",
            anchor="w",
            padx=8,
            pady=4,
        )
        status_bar.pack(fill="x", side="bottom")

        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # ── Key bindings ──────────────────────────────────────────────────────
        # Press S (or s) to save extracted text to a timestamped PDF
        self.root.bind("<KeyPress-s>", lambda _: self._save_pdf())
        self.root.bind("<KeyPress-S>", lambda _: self._save_pdf())

    # ── Controls ──────────────────────────────────────────────────────────────
    def toggle(self):
        if self.running:
            self._stop()
        else:
            self._start()

    def _start(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.status_var.set("⚠  Could not open camera.")
            return
        self.running = True
        self.toggle_btn.config(text="⏹  Stop", bg="#f38ba8", activebackground="#d07090")
        self.status_var.set("Running — extracting text…")
        self._update_frame()
        self._schedule_ocr()

    def _stop(self):
        self.running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        self.cam_canvas.delete("all")     # clear the canvas
        self._cam_photo  = None
        self._cam_img_id = None
        self.toggle_btn.config(text="▶  Start", bg="#a6e3a1", activebackground="#94d18f")
        self.status_var.set("Stopped.")

    def clear_text(self):
        self.text_box.config(state="normal")
        self.text_box.delete("1.0", "end")
        self.text_box.config(state="disabled")

    # ── Frame display loop (runs on main thread via after()) ──────────────────
    def _update_frame(self):
        if not self.running:
            return
        ret, frame = self.cap.read()
        if ret:
            self._last_frame = frame.copy()
            rgb   = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img   = Image.fromarray(rgb).resize((480, 360))
            photo = ImageTk.PhotoImage(img)
            self._cam_photo = photo          # keep reference — prevents GC
            if self._cam_img_id is None:
                # First frame — create the image item
                self._cam_img_id = self.cam_canvas.create_image(
                    0, 0, anchor="nw", image=photo
                )
            else:
                # Subsequent frames — update in place (no flicker)
                self.cam_canvas.itemconfig(self._cam_img_id, image=photo)

        self.root.after(FRAME_INTERVAL_MS, self._update_frame)

    # ── OCR loop (heavy work in daemon thread) ────────────────────────────────
    def _schedule_ocr(self):
        if not self.running:
            return
        if not self._ocr_busy and self._last_frame is not None:
            self._ocr_busy = True
            t = threading.Thread(target=self._run_ocr, daemon=True)
            t.start()
        self.root.after(OCR_INTERVAL_MS, self._schedule_ocr)

    def _run_ocr(self):
        try:
            frame    = self._last_frame
            thresh   = preprocess(frame)
            pil_img  = Image.fromarray(thresh)
            text     = pytesseract.image_to_string(pil_img)
            if text.strip():
                self.root.after(0, lambda t=text: self._append_text(t))
                # Also save to file
                with open("results.txt", "a") as f:
                    f.write(text + "\n---\n")
        finally:
            self._ocr_busy = False

    def _append_text(self, text: str):
        self.text_box.config(state="normal")
        self.text_box.insert("end", text + "\n" + "─" * 36 + "\n")
        self.text_box.see("end")
        self.text_box.config(state="disabled")

    # ── PDF export ────────────────────────────────────────────────────────────
    def _save_pdf(self):
        """Save all text in the text box to a timestamped PDF (triggered by S key)."""
        content = self.text_box.get("1.0", "end").strip()
        if not content:
            self.status_var.set("⚠  No text to save — extract some text first.")
            return

        now      = datetime.now()
        filename = now.strftime("extracted_text_%Y%m%d_%H%M%S.pdf")
        ts_label = now.strftime("%Y-%m-%d  %H:%M:%S")

        try:
            page_w, page_h = A4
            c = pdf_canvas.Canvas(filename, pagesize=A4)

            # ── Header ───────────────────────────────────────────────────────
            c.setFillColorRGB(0.08, 0.08, 0.18)          # dark background bar
            c.rect(0, page_h - 2.4 * cm, page_w, 2.4 * cm, fill=1, stroke=0)

            c.setFillColorRGB(0.8, 0.85, 1.0)
            c.setFont("Helvetica-Bold", 15)
            c.drawString(1.8 * cm, page_h - 1.5 * cm, "Real-Time Text Extractor — Saved Output")

            c.setFillColorRGB(0.55, 0.6, 0.75)
            c.setFont("Helvetica", 9)
            c.drawString(1.8 * cm, page_h - 2.15 * cm, f"Saved at: {ts_label}")

            # ── Body text ────────────────────────────────────────────────────
            margin_x    = 1.8 * cm
            line_height = 0.48 * cm
            max_chars   = 95          # characters before wrapping
            y           = page_h - 3.2 * cm

            c.setFillColorRGB(0.12, 0.12, 0.22)
            c.setFont("Courier", 10)

            for raw_line in content.split("\n"):
                # Wrap long lines manually
                while len(raw_line) > max_chars:
                    chunk, raw_line = raw_line[:max_chars], raw_line[max_chars:]
                    if y < 1.8 * cm:
                        c.showPage()
                        y = page_h - 1.8 * cm
                        c.setFont("Courier", 10)
                        c.setFillColorRGB(0.12, 0.12, 0.22)
                    c.drawString(margin_x, y, chunk)
                    y -= line_height

                if y < 1.8 * cm:
                    c.showPage()
                    y = page_h - 1.8 * cm
                    c.setFont("Courier", 10)
                    c.setFillColorRGB(0.12, 0.12, 0.22)

                c.drawString(margin_x, y, raw_line)
                y -= line_height

            c.save()
            self.status_var.set(f"✅  PDF saved → {filename}")

        except Exception as exc:
            self.status_var.set(f"❌  PDF save failed: {exc}")

    # ── Cleanup ───────────────────────────────────────────────────────────────
    def on_close(self):
        self.running = False
        if self.cap:
            self.cap.release()
        self.root.destroy()


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = TextExtractorApp(root)
    root.mainloop()