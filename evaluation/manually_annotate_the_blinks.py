import cv2
import time

# Open the video file
video_path = "c:/RESEARCH PROPOSAL/python/datauji/videofromyoutube/3.mp4"
video_capture = cv2.VideoCapture(video_path)

fps = video_capture.get(cv2.CAP_PROP_FPS)
frame_count = int(video_capture.get(cv2.CAP_PROP_FRAME_COUNT))
duration = frame_count / fps

print(f"Video Duration: {duration} seconds")
print("Press 'b' to record a blink, 'q' to quit.")

blinks = []

while True:
    ret, frame = video_capture.read()
    if not ret:
        break

    frame_time = video_capture.get(cv2.CAP_PROP_POS_MSEC) / 1000.0  # Current time in seconds
    cv2.imshow("Video", frame)
    key = cv2.waitKey(int(1000 / fps)) & 0xFF

    if key == ord("b"):
        blinks.append(frame_time)
        print(f"Blink recorded at {frame_time:.2f} seconds")

    if key == ord("q"):
        break

video_capture.release()
cv2.destroyAllWindows()

print("Ground truth blinks:", blinks)
