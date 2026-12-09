import math
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk


CAM_W, CAM_H = 640, 480


def count_fingers(hand_landmarks):
    tips = [4, 8, 12, 16, 20]
    pips = [3, 6, 10, 14, 18]
    fingers = 0
    if hand_landmarks.landmark[tips[0]].x < hand_landmarks.landmark[pips[0]].x:
        fingers += 1
    for i in range(1, 5):
        if hand_landmarks.landmark[tips[i]].y < hand_landmarks.landmark[pips[i]].y:
            fingers += 1
    return fingers


def run_hand_mouse(config, stop_event, status_callback):
    import cv2
    import mediapipe as mp
    import numpy as np
    import pyautogui

    pyautogui.FAILSAFE = False
    pyautogui.PAUSE = 0
    screen_w, screen_h = pyautogui.size()
    margin = config["margin"]
    smoothing = config["smoothing"]
    pinch_active = False
    prev_x, prev_y = 0, 0
    canvas = None
    current_gesture = "NO HAND"
    last_scroll_time = 0
    last_reported_gesture = None
    scroll_interval = 0.05

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )
    mp_draw = mp.solutions.drawing_utils
    cap = cv2.VideoCapture(config["camera"], cv2.CAP_MSMF)
    try:
        if not cap.isOpened():
            raise RuntimeError(
                f"Could not open {config['camera_name']}. Check that it is connected "
                "and not being used by another app."
            )
        cap.set(3, CAM_W)
        cap.set(4, CAM_H)
        status_callback("Camera ready. Show your hand to begin.")
        t0 = cv2.getTickCount()

        while not stop_event.is_set():
            ok, frame = cap.read()
            if not ok:
                if stop_event.is_set():
                    break
                raise RuntimeError("The camera stopped sending video frames.")

            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            if canvas is None:
                canvas = np.zeros_like(frame)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            if results.multi_hand_landmarks:
                hand = results.multi_hand_landmarks[0]
                mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

                ix = int(hand.landmark[8].x * w)
                iy = int(hand.landmark[8].y * h)
                tx = int(hand.landmark[4].x * w)
                ty = int(hand.landmark[4].y * h)
                fingers = count_fingers(hand)
                distance = math.hypot(ix - tx, iy - ty)

                if config["drawing"] and fingers == 4:
                    cv2.circle(canvas, (ix, iy), 8, (0, 255, 255), -1)
                    current_gesture = "DRAW"
                elif config["clearing"] and fingers == 5:
                    canvas = np.zeros_like(frame)
                    current_gesture = "CLEAR"
                elif config["scrolling"] and fingers == 3:
                    now = time.time()
                    if now - last_scroll_time > scroll_interval:
                        if iy < h // 2 - 30:
                            pyautogui.scroll(80)
                            current_gesture = "SCROLL UP"
                        elif iy > h // 2 + 30:
                            pyautogui.scroll(-80)
                            current_gesture = "SCROLL DOWN"
                        else:
                            current_gesture = "SCROLL"
                        last_scroll_time = now
                elif config["right_click"] and fingers == 2:
                    if not pinch_active:
                        pyautogui.rightClick()
                        pinch_active = True
                    current_gesture = "RIGHT CLICK"
                else:
                    current_gesture = "MOVE"
                    cx = np.clip(ix, margin, w - margin)
                    cy = np.clip(iy, margin, h - margin)
                    screen_x = np.interp(cx, (margin, w - margin), (0, screen_w))
                    screen_y = np.interp(cy, (margin, h - margin), (0, screen_h))
                    curr_x = prev_x + (screen_x - prev_x) / smoothing
                    curr_y = prev_y + (screen_y - prev_y) / smoothing
                    pyautogui.moveTo(curr_x, curr_y)
                    prev_x, prev_y = curr_x, curr_y

                    if distance < config["click_threshold"]:
                        if not pinch_active:
                            pyautogui.click()
                            pinch_active = True
                        current_gesture = "LEFT CLICK"
                    else:
                        pinch_active = False

                cv2.circle(frame, (ix, iy), 10, (0, 255, 0), -1)
                cv2.circle(frame, (tx, ty), 10, (0, 0, 255), -1)
            else:
                current_gesture = "NO HAND"
                cv2.putText(
                    frame,
                    "Show your hand",
                    (w // 2 - 100, h // 2),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    2,
                )

            if current_gesture != last_reported_gesture:
                status_callback(f"Running - {current_gesture}")
                last_reported_gesture = current_gesture

            frame = cv2.addWeighted(frame, 1, canvas, 1, 0)
            cv2.rectangle(frame, (0, 0), (w, 60), (30, 30, 30), -1)
            fps = 1.0 / max(
                1e-6, (cv2.getTickCount() - t0) / cv2.getTickFrequency()
            )
            t0 = cv2.getTickCount()
            cv2.putText(
                frame,
                f"FPS: {int(fps)}",
                (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )
            cv2.putText(
                frame,
                f"Gesture: {current_gesture}",
                (150, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2,
            )
            cv2.rectangle(
                frame,
                (margin, margin),
                (w - margin, h - margin),
                (255, 200, 0),
                2,
            )
            cv2.imshow("PandaMouse - press Q to quit", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        hands.close()
        cv2.destroyAllWindows()


class PandaMouseSettings:
    def __init__(self, root):
        self.root = root
        self.root.title("PandaMouse | Motion Control")
        self.root.geometry("600x700")
        self.root.minsize(560, 660)
        self.root.configure(background="#0a1020")
        self.events = queue.Queue()
        self.worker_thread = None
        self.stop_event = None
        self.closing = False
        self.last_error = False

        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#0a1020")
        style.configure("Card.TFrame", background="#111a2e")
        style.configure("Title.TLabel", background="#0a1020", foreground="#f2f7ff",
                        font=("Segoe UI", 27, "bold"))
        style.configure("Eyebrow.TLabel", background="#0a1020", foreground="#61e7ff",
                        font=("Segoe UI", 9, "bold"))
        style.configure("Hint.TLabel", background="#0a1020", foreground="#9aabc7",
                        font=("Segoe UI", 10))
        style.configure("CardHint.TLabel", background="#111a2e", foreground="#90a2c2",
                        font=("Segoe UI", 9))
        style.configure("Section.TLabelframe", background="#111a2e",
                        bordercolor="#263653", relief="solid", borderwidth=1)
        style.configure("Section.TLabelframe.Label", background="#111a2e",
                        foreground="#61e7ff", font=("Segoe UI", 10, "bold"))
        style.configure("TLabel", background="#111a2e", foreground="#dce7fa",
                        font=("Segoe UI", 10))
        style.configure("TCheckbutton", background="#111a2e", foreground="#dce7fa",
                        font=("Segoe UI", 10), focuscolor="#111a2e")
        style.map("TCheckbutton",
                  background=[("active", "#111a2e")],
                  foreground=[("disabled", "#64748b")])
        style.configure("TCombobox", fieldbackground="#0b1427", background="#1a2942",
                        foreground="#e9f4ff", arrowcolor="#61e7ff",
                        bordercolor="#304363", lightcolor="#304363", darkcolor="#304363",
                        padding=7)
        style.map("TCombobox",
                  fieldbackground=[("readonly", "#0b1427")],
                  foreground=[("readonly", "#e9f4ff")],
                  selectbackground=[("readonly", "#17334a")],
                  selectforeground=[("readonly", "#e9f4ff")])
        style.configure("TSpinbox", fieldbackground="#0b1427", background="#1a2942",
                        foreground="#e9f4ff", arrowcolor="#61e7ff",
                        bordercolor="#304363", lightcolor="#304363", darkcolor="#304363",
                        padding=5)
        style.configure("TButton", background="#1a2942", foreground="#dce7fa",
                        bordercolor="#304363", padding=(14, 10),
                        font=("Segoe UI", 10, "bold"))
        style.map("TButton",
                  background=[("disabled", "#172238"), ("active", "#263a5b")],
                  foreground=[("disabled", "#64748b")])
        style.configure("Accent.TButton", background="#61e7ff", foreground="#07111f",
                        bordercolor="#61e7ff", padding=(14, 11),
                        font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton",
                  background=[("disabled", "#233d50"), ("active", "#a0f2ff")],
                  foreground=[("disabled", "#718397")])
        style.configure("Status.TLabel", background="#111a2e", foreground="#61e7ff",
                        font=("Segoe UI", 10, "bold"))
        style.configure("Error.TLabel", background="#111a2e", foreground="#ff7c89",
                        font=("Segoe UI", 10, "bold"))

        content = ttk.Frame(root, padding=(26, 22), style="App.TFrame")
        content.grid(row=0, column=0, sticky="nsew")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        content.columnconfigure(0, weight=1)

        ttk.Label(content, text="MOTION INPUT  /  CONTROL DECK",
                  style="Eyebrow.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(content, text="PandaMouse", style="Title.TLabel").grid(
            row=1, column=0, sticky="w", pady=(3, 0)
        )
        ttk.Label(
            content,
            text="Your hands, your cursor. Let’s get you moving.",
            style="Hint.TLabel",
        ).grid(row=2, column=0, sticky="w", pady=(2, 18))

        settings = ttk.LabelFrame(content, text="  CAMERA & POINTER  ", padding=16,
                                  style="Section.TLabelframe")
        settings.grid(row=3, column=0, sticky="ew")
        self.camera = tk.StringVar()
        self.camera_indices = {}
        self.smoothing = tk.StringVar(value="2")
        self.margin = tk.StringVar(value="100")
        self.click_threshold = tk.StringVar(value="40")
        ttk.Label(settings, text="CAMERA").grid(
            row=0, column=0, sticky="w", padx=(0, 14), pady=7
        )
        self.camera_selector = ttk.Combobox(
            settings, textvariable=self.camera, state="readonly", width=28,
            font=("Segoe UI", 10)
        )
        self.camera_selector.grid(row=0, column=1, sticky="ew", pady=6)
        self.camera_refresh = ttk.Button(
            settings, text="SCAN", command=self.refresh_cameras
        )
        self.camera_refresh.grid(row=0, column=2, padx=(9, 0))
        self._add_setting(
            settings, "Pointer smoothing (lower = faster)", self.smoothing, 1, 1, 15
        )
        self._add_setting(settings, "Movement boundary", self.margin, 2, 20, 220)
        self._add_setting(
            settings, "Pinch click distance", self.click_threshold, 3, 10, 100
        )
        settings.columnconfigure(1, weight=1)

        gestures = ttk.LabelFrame(content, text="  GESTURE SHORTCUTS  ", padding=16,
                                  style="Section.TLabelframe")
        gestures.grid(row=4, column=0, sticky="ew", pady=(14, 0))
        self.drawing = tk.BooleanVar(value=True)
        self.clearing = tk.BooleanVar(value=True)
        self.scrolling = tk.BooleanVar(value=True)
        self.right_click = tk.BooleanVar(value=True)
        for column, (text, variable) in enumerate(
            (
                ("Draw (4 fingers)", self.drawing),
                ("Clear (5 fingers)", self.clearing),
                ("Scroll (3 fingers)", self.scrolling),
                ("Right-click (2 fingers)", self.right_click),
            )
        ):
            ttk.Checkbutton(gestures, text=text, variable=variable).grid(
                row=column // 2, column=column % 2, sticky="w",
                padx=(0, 12), pady=6
            )

        ttk.Label(
            content,
            text="Changes are applied next time you start the controller.",
            style="Hint.TLabel",
        ).grid(row=5, column=0, sticky="w", pady=(12, 9))

        actions = ttk.Frame(content, style="App.TFrame")
        actions.grid(row=6, column=0, sticky="ew")
        actions.columnconfigure(0, weight=2)
        actions.columnconfigure(1, weight=1)
        self.start_button = ttk.Button(
            actions, text=">>  START CONTROLS", command=self.start,
            style="Accent.TButton"
        )
        self.start_button.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.stop_button = ttk.Button(
            actions, text="[]  STOP", command=self.stop, state="disabled"
        )
        self.stop_button.grid(row=0, column=1, sticky="ew", padx=(5, 0))

        status_panel = ttk.Frame(content, padding=(13, 11), style="Card.TFrame")
        status_panel.grid(row=7, column=0, sticky="ew", pady=(16, 0))
        status_panel.columnconfigure(1, weight=1)
        self.status_dot = ttk.Label(status_panel, text="*", style="Status.TLabel")
        self.status_dot.grid(row=0, column=0, padx=(0, 9))
        self.status = ttk.Label(
            status_panel, text="Ready when you are.", style="Status.TLabel"
        )
        self.status.grid(row=0, column=1, sticky="w")
        ttk.Label(
            content,
            text="TIP  Start DroidCam on your phone and PC before scanning.",
            style="Hint.TLabel",
            font=("Segoe UI", 9),
        ).grid(row=8, column=0, sticky="w", pady=(12, 0))

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(100, self.poll_events)
        self.root.after(150, self.refresh_cameras)

    @staticmethod
    def _add_setting(parent, label, variable, row, minimum, maximum):
        ttk.Label(parent, text=label).grid(
            row=row, column=0, sticky="w", padx=(0, 18), pady=4
        )
        ttk.Spinbox(
            parent,
            from_=minimum,
            to=maximum,
            textvariable=variable,
            width=8,
        ).grid(row=row, column=1, sticky="e", pady=4)

    def start(self):
        camera_name = self.camera.get()
        camera_index = self.camera_indices.get(camera_name)
        if camera_index is None:
            self.status.configure(
                text="Select a detected camera first. Use Detect to rescan.",
                style="Error.TLabel",
            )
            return

        try:
            config = {
                "camera": camera_index,
                "camera_name": camera_name,
                "smoothing": int(self.smoothing.get()),
                "margin": int(self.margin.get()),
                "click_threshold": int(self.click_threshold.get()),
                "drawing": self.drawing.get(),
                "clearing": self.clearing.get(),
                "scrolling": self.scrolling.get(),
                "right_click": self.right_click.get(),
            }
        except ValueError:
            self.status.configure(
                text="Enter whole numbers for the camera and control settings.",
                style="Error.TLabel",
            )
            return

        limits = {
            "smoothing": (1, 15),
            "margin": (20, 220),
            "click_threshold": (10, 100),
        }
        for setting, (minimum, maximum) in limits.items():
            if not minimum <= config[setting] <= maximum:
                self.status.configure(
                    text=f"{setting.replace('_', ' ').title()} must be between "
                    f"{minimum} and {maximum}.",
                    style="Error.TLabel",
                )
                return

        self.stop_event = threading.Event()
        self.last_error = False
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.status.configure(text="Starting camera...", style="Status.TLabel")
        self.worker_thread = threading.Thread(
            target=self._run_controller,
            args=(config, self.stop_event),
            daemon=True,
        )
        self.worker_thread.start()

    def _run_controller(self, config, stop_event):
        try:
            import cv2

            run_hand_mouse(config, stop_event, self._post_status)
        except ImportError as exc:
            self.events.put(
                (
                    "error",
                    f"Missing dependency ({exc}). Install packages with: "
                    "python -m pip install -r requirements.txt",
                )
            )
        except (cv2.error, OSError, RuntimeError, ValueError) as exc:
            self.events.put(("error", str(exc)))
        finally:
            self.events.put(("stopped", ""))

    def _post_status(self, message):
        self.events.put(("status", message))

    def refresh_cameras(self):
        self.camera_refresh.configure(state="disabled")
        self.status.configure(text="Detecting cameras...", style="Status.TLabel")
        threading.Thread(target=self._detect_cameras, daemon=True).start()

    def _detect_cameras(self):
        try:
            import cv2
            from pygrabber.dshow_graph import FilterGraph

            camera_names = FilterGraph().get_input_devices()
            cameras = []
            for index, name in enumerate(camera_names):
                capture = cv2.VideoCapture(index, cv2.CAP_MSMF)
                try:
                    if capture.isOpened():
                        cameras.append((index, name))
                finally:
                    capture.release()
            self.events.put(("cameras", cameras))
        except ImportError as exc:
            self.events.put(
                (
                    "camera_error",
                    f"Missing camera dependency ({exc}). Install packages with: "
                    "python -m pip install -r requirements.txt",
                )
            )
        except (cv2.error, OSError, RuntimeError) as exc:
            self.events.put(("camera_error", f"Could not detect cameras: {exc}"))

    def stop(self):
        if self.stop_event is not None:
            self.stop_event.set()
            self.stop_button.configure(state="disabled")
            self.status.configure(text="Stopping camera...", style="Status.TLabel")

    def poll_events(self):
        while True:
            try:
                event, message = self.events.get_nowait()
            except queue.Empty:
                break

            if event == "status":
                self.status.configure(text=message, style="Status.TLabel")
            elif event == "error":
                self.last_error = True
                self.status.configure(text=message, style="Error.TLabel")
            elif event == "cameras":
                previous_camera = self.camera.get()
                self.camera_indices = {
                    f"{index}: {name}": index for index, name in message
                }
                choices = list(self.camera_indices)
                self.camera_selector.configure(values=choices)
                self.camera_refresh.configure(state="normal")
                if previous_camera in self.camera_indices:
                    self.camera.set(previous_camera)
                elif choices:
                    preferred_camera = next(
                        (choice for choice in choices if "droidcam" in choice.lower()),
                        choices[0],
                    )
                    self.camera.set(preferred_camera)
                else:
                    self.camera.set("")
                    self.status.configure(
                        text="No camera found. Connect a webcam or start DroidCam, then Detect.",
                        style="Error.TLabel",
                    )
                if choices:
                    self.status.configure(
                        text=f"Found {len(choices)} camera(s). Select one and start.",
                        style="Status.TLabel",
                    )
            elif event == "camera_error":
                self.camera_refresh.configure(state="normal")
                self.status.configure(text=message, style="Error.TLabel")

        if self.worker_thread is not None and not self.worker_thread.is_alive():
            self.worker_thread = None
            self.start_button.configure(state="normal")
            self.stop_button.configure(state="disabled")
            if not self.last_error and not self.closing:
                self.status.configure(text="Stopped. Ready to start again.", style="Status.TLabel")

        if self.closing and self.worker_thread is None:
            self.root.destroy()
            return
        self.root.after(100, self.poll_events)

    def close(self):
        self.closing = True
        if self.worker_thread is not None:
            self.stop()
        else:
            self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    PandaMouseSettings(root)
    root.mainloop()
