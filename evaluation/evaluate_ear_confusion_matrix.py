from scipy.spatial import distance as dist
from imutils import face_utils, resize
import dlib
import cv2
import numpy as np
from sklearn.metrics import confusion_matrix, accuracy_score, classification_report, roc_auc_score
import time

# Function to calculate eye aspect ratio (EAR)
def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear

# Function to read tag annotations
def read_tag_annotations(annotation_file_path):
    with open(annotation_file_path, 'r') as file:
        lines = file.readlines()
    
    annotations = []
    current_blink_start = None
    consecutive_c_count = 0

    for line in lines:
        if line.startswith('#start'):
            continue
        
        parts = line.strip().split(':')
        
        if len(parts) > 5:
            time = float(parts[0])
            label = parts[3]
            additional_label = parts[5]
            # print(f"Time: {time}, Label: {label}, Additional Label: {additional_label}")
            
            # Check if any of the labels indicate a blink
            if label == 'C' or additional_label == 'C':
                if consecutive_c_count == 0:
                    current_blink_start = time
                consecutive_c_count += 1
            else:
                if consecutive_c_count >= EYE_AR_CONSEC_FRAMES:
                    # End of a blink sequence
                    annotations.append((current_blink_start, current_blink_start + (consecutive_c_count - 1)))
                consecutive_c_count = 0
                current_blink_start = None

    # Check for any remaining blink sequence at the end of the file
    if consecutive_c_count >= EYE_AR_CONSEC_FRAMES:
        annotations.append((current_blink_start, current_blink_start + (consecutive_c_count - 1)))
    
    return annotations

def get_ground_truth_blinks(annotation_file_path, fps):
    annotations = read_tag_annotations(annotation_file_path)
    ground_truth_blinks = [time for start_time, end_time in annotations for time in range(int(start_time), int(end_time) + 1)]
    ground_truth_blinks = [time / fps for time in ground_truth_blinks]
    return ground_truth_blinks

# Set your parameters here
EYE_AR_THRESH = 0.21
EYE_AR_CONSEC_FRAMES = 6
# print("EYE_AR_THRESH =", EYE_AR_THRESH, "#and EYE_AR_CONSEC_FRAMES =", EYE_AR_CONSEC_FRAMES)

# Initialize video capture to get total frame count and FPS
video_path = "withoutglasses_eyeblink8_video8.avi" # input video
video_capture = cv2.VideoCapture(video_path)
time.sleep(1.0)
fps = video_capture.get(cv2.CAP_PROP_FPS)

total_frames = int(video_capture.get(cv2.CAP_PROP_FRAME_COUNT))
video_capture.release()

# Read the ground truth blinks from the annotation file
annotation_file_path = "annotation_withoutglasses_eyeblink8_video8.tag" #input annotated file
ground_truth_blinks = get_ground_truth_blinks(annotation_file_path, fps)
# print(ground_truth_blinks)

# Initialize dlib's face detector (HOG-based) and facial landmark predictor
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

# Grab the indexes of the facial landmarks for the left and right eye
(lStart, lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
(rStart, rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]

# Store detected blinks
detected_blinks = []

# Loop over frames from the video
COUNTER = 0
TOTAL = 0
frame_count = 0
video_capture = cv2.VideoCapture(video_path)

while True:
    ret, frame = video_capture.read()
    if not ret:
        break

    frame = resize(frame, width=450)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    rects = detector(gray, 0)
    for rect in rects:
        shape = predictor(gray, rect)
        shape = face_utils.shape_to_np(shape)
        leftEye = shape[lStart:lEnd]
        rightEye = shape[rStart:rEnd]
        leftEAR = eye_aspect_ratio(leftEye)
        rightEAR = eye_aspect_ratio(rightEye)
        ear = (leftEAR + rightEAR) / 2.0

        # Print EAR values for debugging
        # print(f"Frame {frame_count}: leftEAR={leftEAR:.2f}, rightEAR={rightEAR:.2f}, EAR={ear:.2f}")

        if ear < EYE_AR_THRESH:
            COUNTER += 1
            # print(f"EAR below threshold, COUNTER incremented to {COUNTER}")
        else:
            if COUNTER >= EYE_AR_CONSEC_FRAMES:
                TOTAL += 1
                detected_blinks.append(frame_count / fps)
                # print(f"Blink detected at {frame_count / fps:.2f} seconds, ===TOTAL blinks={TOTAL}=====")
            COUNTER = 0

        cv2.putText(frame, "Blinks: {}".format(TOTAL), (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        cv2.putText(frame, "EAR: {:.2f}".format(ear), (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    cv2.imshow("Frame", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break

    frame_count += 1

video_capture.release()
cv2.destroyAllWindows()

print("EYE_AR_THRESH =", EYE_AR_THRESH, "#and EYE_AR_CONSEC_FRAMES =", EYE_AR_CONSEC_FRAMES)
# Convert ground truth and detected blinks to binary arrays for confusion matrix calculation
gt_blinks = np.zeros(total_frames)
det_blinks = np.zeros(total_frames)
# Debug print statements for initial binary arrays
print(f"Initial Ground Truth Blinks Array (gt_blinks): {gt_blinks}")
print(f"Initial Detected Blinks Array (det_blinks): {det_blinks}")

# Mark ground truth blinks
for blink in ground_truth_blinks:
    frame_idx = int(blink * fps)
    if frame_idx < total_frames:
        gt_blinks[frame_idx] = 1

# Mark detected blinks
for blink in detected_blinks:
    frame_idx = int(blink * fps)
    if frame_idx < total_frames:
        det_blinks[frame_idx] = 1
# Debug print statements after marking blinks
print(f"Ground Truth Blinks Array after marking (gt_blinks): {np.where(gt_blinks == 1)}")
print(f"Detected Blinks Array after marking (det_blinks): {np.where(det_blinks == 1)}")


# Initialize variables for TP, TN, FP, FN
tp = 0
tn = 0
fp = 0
fn = 0

# Calculate confusion matrix values
for i in range(total_frames):
    if gt_blinks[i] == 1 and det_blinks[i] == 1:
        tp += 1
    elif gt_blinks[i] == 1 and det_blinks[i] == 0:
        fn += 1
    elif gt_blinks[i] == 0 and det_blinks[i] == 0:
        tn += 1
    elif gt_blinks[i] == 0 and det_blinks[i] == 1:
        fp += 1

# Print confusion matrix values
print(f"True Positives (TP): {tp}")
print(f"False Negatives (FN): {fn}")
print(f"True Negatives (TN): {tn}")
print(f"False Positives (FP): {fp}")

# Calculate precision, recall, F1 score, and accuracy
precision = tp / (tp + fp) if (tp + fp) > 0 else 0
recall = tp / (tp + fn) if (tp + fn) > 0 else 0
f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
accuracy = (tp + tn) / (tp + tn + fp + fn)

print(f"Precision: {precision:.2f}")
print(f"Recall: {recall:.2f}")
print(f"F1 Score: {f1_score:.2f}")
print(f"Accuracy: {accuracy:.2f}")

# Additional metrics
acc_score = accuracy_score(gt_blinks, det_blinks)
roc_auc = roc_auc_score(gt_blinks, det_blinks)

print(f"Accuracy Score: {acc_score:.2f}")
print(f"ROC AUC Score: {roc_auc:.2f}")

# Classification report
target_names = ['Non-blink', 'Blink']
print(classification_report(gt_blinks, det_blinks, target_names=target_names))