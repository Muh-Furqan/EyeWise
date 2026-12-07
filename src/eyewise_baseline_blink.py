import tkinter as tk
from tkinter import font as tkfont
import threading
import cv2
import dlib
from scipy.spatial import distance as dist
from imutils import face_utils
from datetime import datetime
import os
import csv
from PIL import Image, ImageTk
import time
import sys
import webbrowser

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class SampleApp(tk.Tk):

    def __init__(self, *args, **kwargs):
        tk.Tk.__init__(self, *args, **kwargs)
        self.title("Blink detection \n 瞬き検出")
        self.title_font = tkfont.Font(family='Helvetica', size=18, weight="bold", slant="italic")

        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (PageBlinkDetectionOnly,):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("PageBlinkDetectionOnly")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()


class PageBlinkDetectionOnly(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        label = tk.Label(self, text="Please enter your name before using the blink detection system \n 瞬き検出システムを使用する前に名前を入力してください。")
        label.pack(side="top", fill="x", pady=5)

        self.name_entry = tk.Entry(self)
        self.name_entry.pack(pady=(1, 0))

        qr_label = tk.Label(self, text="Scan the QR code to fill in the first quiestionare. \n QRコードを読み取り、最初の質問にお答えください。", font='Helvetica 12 bold')
        qr_label.pack(side="top", fill="x", pady=10)

        qr_img = Image.open(os.path.join(BASE_DIR, "assets", "eyewise_qrcode.png"))
        qr_img = qr_img.resize((250, 250), Image.LANCZOS)
        qr_photo = ImageTk.PhotoImage(qr_img)

        qr_code_label = tk.Label(self, image=qr_photo)
        qr_code_label.image = qr_photo
        qr_code_label.pack(side="top", fill="x", pady=10)

        # def open_url(event):
        #     webbrowser.open_new("YOUR_FORM_LINK_HERE")

        # url_label = tk.Label(self, text="link to fill out the questionnaire. \n アンケートへのリンク。", fg="blue", cursor="hand2", font='Helvetica 10 underline')
        # url_label.pack(pady=10)
        # url_label.bind("<Button-1>", open_url)

        self.start_button = tk.Button(self, text="Start \n スタート", command=self.start_blink_detection)
        self.start_button.pack(pady=(5, 5))

        self.stop_button = tk.Button(self, text="Stop \n ストップ", command=self.stop_blink_detection)
        self.stop_button.pack(pady=(5, 5))

        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor(os.path.join(BASE_DIR, "shape_predictor_68_face_landmarks.dat"))
        self.video_capture = cv2.VideoCapture(0, cv2.CAP_DSHOW) if sys.platform == "win32" else cv2.VideoCapture(0)
        self.EYE_AR_THRESH = 0.21
        self.EYE_AR_CONSEC_FRAMES = 6
        self.running = False
        self.thread = None
        self.blinks_per_interval = []
        self.start_time = time.time()
        self.interval_start_time = self.start_time
        self.current_date = datetime.now().strftime('%Y-%m-%d %H:%M')

    def start_blink_detection(self):
        input_name = self.name_entry.get()
        if input_name and not self.running:
            self.running = True
            self.thread = threading.Thread(target=self.process_frames, args=(input_name,))
            self.thread.start()

    def stop_blink_detection(self):
        self.running = False
        if self.thread is not None:
            self.thread.join()
        if self.video_capture.isOpened():
            self.video_capture.release()
        cv2.destroyAllWindows()
        input_name = self.name_entry.get()
        if input_name:
            self.save_to_csv_blink(input_name)
        sys.exit(0)

    def eye_aspect_ratio(self, eye):
        A = dist.euclidean(eye[1], eye[5])
        B = dist.euclidean(eye[2], eye[4])
        C = dist.euclidean(eye[0], eye[3])
        return (A + B) / (2.0 * C)

    def process_frames(self, input_name):
        COUNTER = 0
        TOTAL = 0
        vid_cod = cv2.VideoWriter_fourcc(*'mp4v')
        output_dir = 'videos'
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        output = cv2.VideoWriter(os.path.join(output_dir, f"OnlyBlink_{input_name}.mp4"), vid_cod, 30.0, (450, 300))
        
        while self.running:
            ret, frame = self.video_capture.read()
            if not ret:
                break
            frame = cv2.resize(frame, (450, 300))
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            rects = self.detector(gray, 0)
            output.write(frame)
            for rect in rects:
                shape = self.predictor(gray, rect)
                shape = face_utils.shape_to_np(shape)
                leftEye = shape[36:42]
                rightEye = shape[42:48]
                leftEAR = self.eye_aspect_ratio(leftEye)
                rightEAR = self.eye_aspect_ratio(rightEye)
                ear = (leftEAR + rightEAR) / 2.0

                if ear < self.EYE_AR_THRESH:
                    COUNTER += 1
                else:
                    if COUNTER >= self.EYE_AR_CONSEC_FRAMES:
                        TOTAL += 1
                    COUNTER = 0

                current_time = time.time()
                elapsed_time = current_time - self.interval_start_time
                if elapsed_time >= 60:
                    self.blinks_per_interval.append(TOTAL)
                    TOTAL = 0
                    self.interval_start_time = current_time

                # cv2.putText(frame, "Blinks: {}".format(TOTAL), (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                # cv2.putText(frame, "EAR: {:.2f}".format(ear), (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

            cv2.imshow("open initial windows and then press STOP\n 初期ウィンドウを開き、STOPを押す", frame)
        
            if cv2.waitKey(1) & 0xFF == ord(","):
                break
        output.release()
        cv2.destroyAllWindows()

    def save_to_csv_blink(self, input_name):
        directory = 'results'
        if not os.path.exists(directory):
            os.makedirs(directory)
        file_name = "OnlyBlink_" + f"{input_name}.csv"
        file_path = os.path.join(directory, file_name)

        with open(file_path, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Interval', 'Total Blinks', '[Date-Time]'])

            first_date = self.current_date
            for idx, bpm in enumerate(self.blinks_per_interval):
                if idx == 0:
                    current_date = first_date
                else:
                    current_date = ''
                writer.writerow([idx + 1, bpm, current_date])


if __name__ == "__main__":
    app = SampleApp()
    app.mainloop()
