import tkinter as tk
from tkinter import ttk, font as tkfont
import threading
import cv2
import dlib
from scipy.spatial import distance as dist
from imutils import face_utils
from imutils.video import VideoStream
from datetime import datetime
import os
import csv
import firebase_admin
from firebase_admin import credentials, db
from PIL import Image, ImageTk
# import screen_brightness_control as screen
import time
import sys
import numpy as np
import webbrowser

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class SampleApp(tk.Tk):
    def __init__(self, *args, **kwargs):
        tk.Tk.__init__(self, *args, **kwargs)
        self.title("Blinking Regurally (レギュラリー点滅)")  # Set the title to "EYEWISE"
        self.title_font = tk.font.Font(family='Helvetica', size=18, weight="bold", slant="italic")

        # the container is where we'll stack a bunch of frames
        # on top of each other, then the one we want visible
        # will be raised above the others
        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (StartPage, PageEyewiseSetting):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame

            # put all of the pages in the same location;
            # the one on the top of the stacking order
            # will be the one that is visible.
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("StartPage")

    def show_frame(self, page_name):
        '''Show a frame for the given page name'''
        frame = self.frames[page_name]
        frame.tkraise()

class StartPage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        # Create a smaller font for the Japanese text
        smaller_font = tkfont.Font(family=controller.title_font.cget("family"), size=controller.title_font.cget("size")-6)

        # Configure the main frame
        self.pack(fill="both", expand=True)

        # Title label
        label = tk.Label(self, text="EYEWISE", font=controller.title_font)
        label.pack(side="top", fill="x", pady=5)

        # Information labels
        label1_text = "You are automatically enrolled in the system to help maintain your eye health\n眼科医療システムに自動的に登録されます"
        label1 = tk.Label(self, text=label1_text, font=smaller_font)
        label1.pack(side="top", fill="x", pady=2)

        label2_text = "You can opt out anytime in the settings\n設定でいつでもオプトアウトできます。"
        label2 = tk.Label(self, text=label2_text, font=smaller_font)
        label2.pack(side="top", fill="x", pady=2)

        label3_text = "Blink reminders are sent to the user's smartwatch, smartphone and displayed in the top-left corner of the monitor\nまばたきのリマインダーは、ユーザーのスマートウォッチ、スマートフォン、およびモニターの左上に表示されます。"
        label3 = tk.Label(self, text=label3_text, font=smaller_font)
        label3.pack(side="top", fill="x", pady=2)

        # Load the image using the PIL module
        img = Image.open(os.path.join(BASE_DIR, "assets", "eyewise_icon.jpeg"))
        img = img.resize((400, 400), Image.LANCZOS)
        self.photo_img = ImageTk.PhotoImage(img)
        image_label = tk.Label(self, image=self.photo_img)
        image_label.pack(pady=10)

        # Buttons with English and Japanese text combined
        button1_text = "SETTING\n設定"
        button1 = tk.Button(self, text=button1_text, command=lambda: controller.show_frame("PageEyewiseSetting"), font=("Helvetica", 14), width=20, height=2)
        button1.pack(pady=(10, 0))

        button2_text = "close\n閉じる"
        button2 = tk.Button(self, text=button2_text, command=self.close_system, font=("Helvetica", 10), width=8, height=2)
        button2.place(relx=1.0, rely=1.0, anchor='se', x=-10, y=-10)

        # Ensure to pack the frame to make it fill the window
        self.pack(fill="both", expand=True)

    def close_system(self):
        sys.exit(0)
        pass
                   
class PageEyewiseSetting(tk.Frame): 
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        smaller_font = tkfont.Font(family=controller.title_font.cget("family"), size=controller.title_font.cget("size")-6)
        smaller_title_font = tkfont.Font(family=controller.title_font.cget("family"), size=controller.title_font.cget("size")-9)
        label = tk.Label(self, text="-SYSTEM SETTING-", font=controller.title_font)
        label1 = tk.Label(self, text="The system is set to remind the user to blink every minute by default.\nシステムはデフォルトで毎分ユーザーにまばたきを促します", font=smaller_font)
        label2 = tk.Label(self, text="The user can adjust this in the settings if needed\n必要に応じて設定で調整できます。", font=smaller_font )
        label.pack(side="top", fill="x", pady=0)
        label1.pack(side="top", fill="x", pady=0)
        label2.pack(side="top", fill="x", pady=0) 
        labelName = tk.Label(self, text="Please enter your name before using the system \n ご利用の前にお名前を入力してください。")
        labelName.pack(side="top", fill="x", pady=5)
        self.name_entry = tk.Entry(self)
        self.name_entry.pack(pady=(1,0))      
        #INPUT
        self.reminder_label1 = tk.Label(self, text="===============================")
        self.reminder_label1.pack(pady=(0, 0))
        self.reminder_label = tk.Label(self, text="Reminder Interval (minutes): \n リマインダー間隔（分）:", font=smaller_title_font)
        self.reminder_label.pack(pady=(0, 0))

        # Define the options for reminder time in minutes
        reminder_options = [("1 minute (Recommended)\n1分（推奨）", 60), ("2 minutes\n2分", 120), ("3 minutes (Not Recommended)\n3分（推奨されない）", 180)]

        # Set the default value for reminder time
        default_reminder_value = 60 # Default reminder time in seconds
        self.reminder_time = tk.IntVar(value=default_reminder_value)  # Variable to hold the selected reminder time
        self.last_big_dialog_time = None

        # Create reminder time radio buttons
        for text, value in reminder_options:
            reminder_button = tk.Radiobutton(self, text=text, variable=self.reminder_time, value=value)
            reminder_button.pack(anchor="center", pady=(0, 0), fill=tk.BOTH)

        self.delay_label1 = tk.Label(self, text="===============================")
        self.delay_label1.pack(pady=(0, 0))
        self.delay_label = tk.Label(self, text="Reminder Duration (sec): \n リマインダー時間（秒: ")
        self.delay_label.pack(pady=(0, 0))

        # Define the options for delay time in seconds
        delay_options = [("2 seconds (Recommended)\n2秒（推奨）", 2000), ("4 seconds\n4秒", 4000), ("6 seconds\n6秒", 6000)]

        # Set the default value for delay time
        default_delay_value = 2000  # Default delay time in seconds
        self.delay_time = tk.IntVar(value=default_delay_value)  # Variable to hold the selected delay time

        # Create delay time radio buttons
        for text, value in delay_options:
            delay_button = tk.Radiobutton(self, text=text, variable=self.delay_time, value=value)
            delay_button.pack(anchor="center", pady=(0, 0), fill=tk.BOTH)

        self.big_dialog_label1 = tk.Label(self, text="===============================")
        self.big_dialog_label1.pack(pady=(0, 0))
        self.big_dialog_label = tk.Label(self, text="*Big Dialog Display Time (minutes): \n ビッグダイアログ表示時間（分: ")
        self.big_dialog_label.pack(pady=(0, 0))

        # Define the options for big dialog time in seconds
        big_dialog_options = [("Every 20 minutes (Recommended)\n20分ごと（推奨)", 1200), ("Every 40 minutes\n40分ごと", 2400), ("Every 60 minutes (Not Recommended)\n60分ごと（推奨されない）", 3600) ]

        # Set the default value for big dialog time
        default_big_dialog_value = 1200  # Default big dialog time in seconds
        self.big_dialog_time = tk.IntVar(value=default_big_dialog_value)  # Variable to hold the selected big dialog time

        # Create big dialog time radio buttons
        for text, value in big_dialog_options:
            big_dialog_button = tk.Radiobutton(self, text=text, variable=self.big_dialog_time, value=value)
            big_dialog_button.pack(anchor="center", pady=(0, 0), fill=tk.BOTH)

        # Button1: Bigger button with larger font, width, and height
        button1 = tk.Button(self, text="START EYEWISE \n 開始", command=self.start_eyewise, font=("Helvetica", 14), width=20, height=2)
        button1.pack(pady=(2, 0))  # Adds padding above the first button

        # Button2: Smaller button positioned at the bottom right corner
        button2 = tk.Button(self, text="STOP \n*停止", command=self.stop_eyewise, font=("Helvetica", 7), width=8, height=2)
        button2.place(relx=1.0, rely=1.0, anchor='se', x=-2, y=-2)  # Position button2 at the bottom right with some padding

        #EAR 
        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor(os.path.join(BASE_DIR, "shape_predictor_68_face_landmarks.dat"))
        self.video_capture = cv2.VideoCapture(0, cv2.CAP_DSHOW) if sys.platform == "win32" else cv2.VideoCapture(0) # for realtime video (camera)
        # self.video_capture = cv2.VideoCapture("videos/3-20.mp4") # for realtime video (camera)
        self.EYE_AR_THRESH = 0.2  # Threshold for eye aspect ratio to indicate blink
        self.EYE_AR_CONSEC_FRAMES = 3  # Consecutive frames the eye must be below the threshold
        # self.video_capture = cv2.VideoCapture("datauji/videofromyoutube/3.mp4") # for testing data video
        # self.EYE_AR_THRESH = 0.3  # for testing porpuse
        # self.EYE_AR_CONSEC_FRAMES = 3 #for testing porpuse
        self.running = False
        self.thread = None  # Thread reference

        # Additional attributes for recording blinks per minute
        self.blinks_per_interval = []
        self.start_time = time.time()
        self.interval_start_time = self.start_time

        # Record the date when the blink detection system first runs
        self.current_date = datetime.now().strftime('%Y-%m-%d %H:%M')
        self._local_blink_log = {}
        cred_path = os.environ.get("EYEWISE_FIREBASE_CRED", "firebase_config.json")
        db_url = os.environ.get("EYEWISE_FIREBASE_DB_URL", "")
        if os.path.exists(cred_path) and db_url:
            self.cred = credentials.Certificate(cred_path)
            if not firebase_admin._apps:
                firebase_admin.initialize_app(self.cred, {'databaseURL': db_url})
            self.db = db
        else:
            self.cred = None
            self.db = None
        # Clear data at start

    ###SHOW BAR###
    # Function to retrieve blinking data from Firebase
    def retrieve_blinking_data(self):
        if self.db is not None:
            ref = self.db.reference('/users')
            return ref.get() or {}
        return self._local_blink_log

    # Function to calculate the count of "Good" and "Do_Blink" occurrences
    def calculate_blink_counts(self, blinking_data):
        good_count = sum(1 for entry in blinking_data.values() if entry.get('pesan') == "Good")
        do_blink_count = sum(1 for entry in blinking_data.values() if entry.get('pesan') == "Do_blink")
        return good_count, do_blink_count

    # Function to update the bar animation
    def update_animation(self, canvas, good_count, do_blink_count):
        canvas.delete("all")  # Clear canvas
        # Set the scale factors for the bars
        bar_width_scale = 20
        bar_height = 40
         # Create larger Good bar
        canvas.create_rectangle(10, 10, 10 + good_count * bar_width_scale, 10 + bar_height, fill="lime")

        # Create larger Do Blink bar
        canvas.create_rectangle(10, 70, 10 + do_blink_count * bar_width_scale, 70 + bar_height, fill="red")

        # Define font for text
        font = tkfont.Font(family="Helvetica", size=18, weight="bold")
         # Adjust text positions accordingly
        canvas.create_text(10 + good_count * bar_width_scale / 2, 10 + bar_height / 2, text="Good", fill="black", font=font)
        canvas.create_text(10 + do_blink_count * bar_width_scale / 2, 70 + bar_height / 2, text="Do Blinks", fill="black", font=font)

    def create_transparent_window(self,message):
        # GET variabel
        selected_delay=self.delay_time.get()
        print("selected delay time is=",selected_delay)
        print("=================================")
        # Create Tkinter window
        root = tk.Tk() 
        root.attributes("-topmost", True)
        root.overrideredirect(True)
        root.wm_attributes("-transparentcolor", "white")  # Make white color transparent
        canvas = tk.Canvas(root, width=300, height=100, bg='white', highlightthickness=0)
        canvas.pack()
        # The animation will show in the upper right corner of the monitor
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        # print(screen_width, screen_height)  # Print screen size
        # Calculate position for upper right corner of the screen
        window_width = 300  # Adjust window width as needed
        window_height = 100  # Adjust window height as needed
        window_x = screen_width - window_width - 10  # Adjust offset from right edge
        window_y = 10  # Offset from top edge
        # root.geometry(f"{window_width}x{window_height}+{window_x}+{window_y}")
        blinking_data = self.retrieve_blinking_data()  # Add self here
        good_count, do_blink_count = self.calculate_blink_counts(blinking_data)  # Add self here
        self.update_animation(canvas, good_count, do_blink_count)  # Add self here

        # Schedule the destruction of the window after selected_delay milliseconds
        root.after(selected_delay, root.destroy)
        root.mainloop()
    ###END-SHOW BAR###

    def write_to_database(self, date, message):
        user_data = {'tanggal': str(date), 'pesan': str(message)}
        if self.db is not None:
            ref = self.db.reference('/users')
            ref.push(user_data)
        else:
            self._local_blink_log[str(len(self._local_blink_log))] = user_data

    def brightness(self, brightness_level):
        screen.set_brightness(brightness_level)

    def start_eyewise(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self.process_frames)
            self.thread.start()

    def show_qr_window(self, qr_path):
        # Create a Toplevel window
        qrcode_window = tk.Toplevel(self)
        qrcode_window.title("Participant Feedback (参加者のフィードバック)")
        qrcode_window.geometry("750x430")  # Adjust size as needed

        # Message about QR code
        label = tk.Label(qrcode_window, text="Make sure to provide feedback by scanning the QR code or clicking the blue link \n QRコードをスキャンするか、青いリンクをクリックして、フィードバックをお寄せください。", font='Helvetica 12 bold')
        label.pack(side="top", fill="x", pady=10)

        # Load the QR code image
        qr_img = Image.open(qr_path)
        qr_img = qr_img.resize((250, 250), Image.LANCZOS)
        qr_photo = ImageTk.PhotoImage(qr_img)

        # Label to display QR code
        qr_label = tk.Label(qrcode_window, image=qr_photo)
        qr_label.image = qr_photo  # Keep a reference!
        qr_label.pack(side="top", fill="x", pady=10)

        # # Button to close the QR window, Smaller button positioned at the bottom right corner
        button2 = tk.Button(qrcode_window, text="CLOSE \n 閉じる", command=self.close_system, font=("Helvetica", 7), width=8, height=2)
        button2.place(relx=1.0, rely=1.0, anchor='se', x=-2, y=-2)  # Position button2 at the bottom right with some padding

         # Function to open URL
        def open_url(event):
            webbrowser.open_new("https://docs.google.com/forms/d/e/1FAIpQLSelGQJQwAop___gZbEAp9cy1C0qHPE3NJ5bu_Ta56mqiHjtuA/viewform?usp=sf_link")  # Replace with your URL
        # Label to display URL
        url_label = tk.Label(qrcode_window, text="Link to provide feedback. \n フィードバックへのリンク。", fg="blue", cursor="hand2", font='Helvetica 10 underline')
        url_label.pack(pady=10)
        url_label.bind("<Button-1>", open_url)

    ##FUCTION FOR SHOW BIG DIALOG##
    def show_big_dialog(self, qr_path):
        def continue_button_callback():
            qr_window.destroy()
            self.continue_processing = True
        qr_window = tk.Toplevel()
        qr_window.title("ATTENTION!!")
        qr_window.geometry("500x400")  # Adjust size as needed

        label = tk.Label(qr_window, text="Your total blinks are low. Please blink regularly", font='Helvetica 12 bold')
        label.pack(side="top", fill="x", pady=5)
        label1 = tk.Label(qr_window, text="まばたきの回数が少ない。定期的に点滅してください。", font='Helvetica 12 bold')
        label1.pack(side="top", fill="x", pady=3)

        qr_img = Image.open(qr_path)
        qr_photo = ImageTk.PhotoImage(qr_img)
        qr_label = tk.Label(qr_window, image=qr_photo)
        qr_label.image = qr_photo  # Keep a reference!
        qr_label.pack()

        button1 = tk.Button(qr_window, text=">> CONTINUE<<", command=continue_button_callback, font=("Helvetica", 14), width=20, height=2)
        button1.pack(pady=(10, 0))  # Adds padding above the first button
        button2 = tk.Button(qr_window, text="*SKIP*", command=lambda: self.skip(qr_window), font=("Helvetica", 6), width=8, height=1)
        button2.place(relx=1.0, rely=1.0, anchor='se', x=-2, y=-2)  # Position button2 at the bottom right with some padding

    def skip(self,qr_window):
        qr_window.destroy()
        skip_window = tk.Toplevel()
        # skip_window.attributes("-topmost", True)
        # skip_window.overrideredirect(True)
        skip_window.title("PRE-ATTENTION!!")
        skip_window.geometry("600x170")  # Adjust size as needed
        label = tk.Label(skip_window, text="BLINKING REGULARLY WILL KEEP YOUR EYES HEALTHY", font='Helvetica 12 bold')
        label.pack(side="top", fill="x", pady=3)
        label1 = tk.Label(skip_window, text=" Are you sure you want to skip blinking? This could lead to eye health problem", font='Helvetica 12 bold')
        label1.pack(side="top", fill="x", pady=3)
        button1 = tk.Button(skip_window, text=">> CLOSE <<", font=("Helvetica", 14), width=20, height=2,  command=skip_window.destroy)
        button1.pack(pady=(10, 0))  # Adds padding above the first button
     ##END-FUNCTION FOR SHOW BIG DIALOG##
    
    def stop_eyewise(self):
        self.running = False  # Set the flag to stop the thread
        if self.thread is not None:
            self.thread.join()  # Wait for the thread to finish
        if self.video_capture.isOpened():
            self.video_capture.release()  # Release the video capture object
        # cv2.destroyAllWindows()  # Destroy all OpenCV windows
        # Save the video to a file
        input_name = self.name_entry.get()  # Get the input name
        if input_name:
            self.save_to_csv_eyewise(input_name)  # Pass the input name to save_to_csv
             # Show the QR code
        self.show_qr_window(os.path.join(BASE_DIR, "assets", "eyewise_qrcode.png"))
        
    def eye_aspect_ratio(self, eye):  # Make sure this is an instance method
        A = dist.euclidean(eye[1], eye[5])
        B = dist.euclidean(eye[2], eye[4])
        C = dist.euclidean(eye[0], eye[3])
        return (A + B) / (2.0 * C)

    # Function to display message asynchronously
    def display_message_async(self, message):
        t = threading.Thread(target=self.create_transparent_window, args=(message,))
        t.start()

    def process_frames(self):
        self.controller.iconify() #minimize controller(main) windows
        COUNTER = 0
        TOTAL = 0
        start_time = time.time()
        last_big_dialog_time = time.time()
        # brightness_level = 100  # Initial brightness level
        db.reference("/users").delete()  # Clear data at start
        x=[]

        #GET Variabel from input label
        selected_reminder=self.reminder_time.get()
        selected_big_dialog=self.big_dialog_time.get()

        while self.running:
            ret, frame = self.video_capture.read()
            if not ret:
                break
            frame = cv2.resize(frame, (450,300))  # Match the frame dimensions to the VideoWriter
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            rects = self.detector(gray, 0)
        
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
                # cv2.putText(frame, "Blinks: {}".format(TOTAL), (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                # cv2.putText(frame, "EAR: {:.2f}".format(ear), (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                #Show on the corner of monitor, write database
                minute_time = time.time() - start_time
                big_dialog_elapsed = time.time() - last_big_dialog_time

                # print(selected_reminder)
                if minute_time > selected_reminder:  # Check blink rate every 60 seconds #=> try to use smartwatch as well
                    blink_rate = TOTAL
                    # Store the total blinks for the interval
                    self.blinks_per_interval.append(TOTAL)
                    start_time = time.time()

                    #ADJUSTMENT FUNCTION BASED REMINDER SELECTED
                    if selected_reminder==60:
                        normal_blink=15
                    elif selected_reminder==120:
                        normal_blink=30
                    elif selected_reminder== 180:
                        normal_blink=45
                    print(normal_blink)

                    if blink_rate < normal_blink:
                        x.append(0)
                        now = datetime.now().strftime("%H:%M:%S")
                        self.write_to_database(now, 'Do_blink')
                        self.display_message_async("Blink more often")
                        # main() # SHOW BAR
                        print("Blink more often")
                        
                    elif blink_rate > normal_blink:
                        x.append(1)
                        now = datetime.now().strftime("%H:%M:%S")
                        self.write_to_database(now, 'Good')# be comment to smartwatch testing porpuse
                        self.display_message_async("Good job!")
                        # main() # SHOW BAR 
                        print("Good job!")
                    else:
                        x.append(0)
                    TOTAL = 0
                     #call show bar

                # Check if it's time to show the big dialog
                if big_dialog_elapsed >= selected_big_dialog:
                    print("selected big dialog time =", selected_big_dialog)
                    self.continue_processing = False
                    last_big_dialog_time = time.time()
                    self.show_big_dialog(os.path.join(BASE_DIR, "assets", "eyewise_icon.jpeg"))
                # # Simulate processing time (replace this with your actual processing)
                # time.sleep(0.9)

            cv2.imshow("open initial windows and than press STOP\n 初期ウィンドウを開き、STOPを押す", frame)
            if cv2.waitKey(1) & 0xFF == ord(","):
                break
        cv2.destroyAllWindows()

    def save_to_csv_eyewise(self, input_name):
        directory = 'results'
        if not os.path.exists(directory):
            os.makedirs(directory)  
        file_name = "Full_"+f"{input_name}.csv"
        file_path = os.path.join(directory, file_name)

        with open(file_path, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Interval', 'Total Blinks', '[Date-Time]'])

            # Record the date when the blink detection system first runs
            first_date = self.current_date
            for idx, bpm in enumerate(self.blinks_per_interval):
                if idx == 0:
                    current_date = first_date
                else:
                    current_date = ''  # Leave empty for subsequent entries
                writer.writerow([idx + 1, bpm, current_date])

    def close_system(self):
        sys.exit(0)
        pass

class Fillname:
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        label = tk.Label(self, text="EYEWISE", font=controller.title_font)
        label.pack(side="top", fill="x", pady=10)
        button = tk.Button(self, text="Go to the start page", command=lambda: controller.show_frame("StartPage"))
        button.pack()

if __name__ == "__main__":
    app = SampleApp()
    app.mainloop()
