import cv2
import mediapipe as mp
import math
import os
import numpy as np

# Initialize MediaPipe Face Mesh for eye detection
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
mp_drawing = mp.solutions.drawing_utils

class GestureController:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        self.last_blink_state = False
        self.eye_aspect_ratio_threshold = 0.28  # Threshold để phát hiện blink
        
        # Điểm mốc mắt trái (trái từ góc nhìn của camera = phải của người)
        self.LEFT_EYE_LANDMARKS = [362, 385, 387, 263, 373, 380]
        # Điểm mốc mắt phải (phải từ góc nhìn của camera = trái của người)
        self.RIGHT_EYE_LANDMARKS = [33, 160, 158, 133, 153, 144]
    
    def calculate_eye_aspect_ratio(self, eye_landmarks):
        """
        Tính Eye Aspect Ratio (EAR)
        EAR thấp = mắt đóng, EAR cao = mắt mở
        """
        # Khoảng cách dọc
        vertical1 = math.dist(
            (eye_landmarks[1].x, eye_landmarks[1].y),
            (eye_landmarks[5].x, eye_landmarks[5].y)
        )
        vertical2 = math.dist(
            (eye_landmarks[2].x, eye_landmarks[2].y),
            (eye_landmarks[4].x, eye_landmarks[4].y)
        )
        
        # Khoảng cách ngang
        horizontal = math.dist(
            (eye_landmarks[0].x, eye_landmarks[0].y),
            (eye_landmarks[3].x, eye_landmarks[3].y)
        )
        
        # EAR = (V1 + V2) / (2 * H)
        ear = (vertical1 + vertical2) / (2 * horizontal) if horizontal > 0 else 0
        return ear
    
    def detect_blink(self, face_landmarks):
        """
        Phát hiện nhấp mắt (blink)
        """
        # Lấy landmarks của mắt trái và phải
        left_eye = [face_landmarks.landmark[i] for i in self.LEFT_EYE_LANDMARKS]
        right_eye = [face_landmarks.landmark[i] for i in self.RIGHT_EYE_LANDMARKS]
        
        # Tính EAR cho mắt trái và phải
        left_ear = self.calculate_eye_aspect_ratio(left_eye)
        right_ear = self.calculate_eye_aspect_ratio(right_eye)
        
        # Trung bình EAR của 2 mắt
        avg_ear = (left_ear + right_ear) / 2
        
        return avg_ear, left_ear, right_ear
    
    def detect_jump(self):
        """
        Phát hiện nhấp mắt để kích hoạt nhảy
        """
        ret, frame = self.cap.read()
        if not ret:
            return False
        
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape
        
        # Convert frame to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb_frame)
        
        jump = False
        
        if results.multi_face_landmarks:
            face_landmarks = results.multi_face_landmarks[0]
            
            # Phát hiện blink
            avg_ear, left_ear, right_ear = self.detect_blink(face_landmarks)
            
            # Phát hiện mắt đóng (blink)
            eyes_closed = avg_ear < self.eye_aspect_ratio_threshold
            
            # Trigger jump khi phát hiện blink (mắt từ mở sang đóng)
            if eyes_closed and not self.last_blink_state:
                jump = True
            
            self.last_blink_state = eyes_closed
            
            # Vẽ mắt
            # Mắt trái
            left_eye_points = [face_landmarks.landmark[i] for i in self.LEFT_EYE_LANDMARKS]
            for point in left_eye_points:
                x = int(point.x * w)
                y = int(point.y * h)
                cv2.circle(frame, (x, y), 4, (0, 255, 0), -1)
            
            # Vẽ khung quanh mắt trái
            left_pts = np.array([(int(p.x * w), int(p.y * h)) for p in left_eye_points], dtype=np.int32)
            cv2.polylines(frame, [left_pts], True, (0, 255, 0), 2)
            
            # Mắt phải
            right_eye_points = [face_landmarks.landmark[i] for i in self.RIGHT_EYE_LANDMARKS]
            for point in right_eye_points:
                x = int(point.x * w)
                y = int(point.y * h)
                cv2.circle(frame, (x, y), 4, (255, 0, 0), -1)
            
            # Vẽ khung quanh mắt phải
            right_pts = np.array([(int(p.x * w), int(p.y * h)) for p in right_eye_points], dtype=np.int32)
            cv2.polylines(frame, [right_pts], True, (255, 0, 0), 2)
            
            # Hiển thị EAR
            cv2.putText(frame, f'EAR: {avg_ear:.2f}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f'Left EAR: {left_ear:.2f}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            cv2.putText(frame, f'Right EAR: {right_ear:.2f}', (10, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
            cv2.putText(frame, f'Threshold: {self.eye_aspect_ratio_threshold:.2f}', (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            
            # Hiển thị trạng thái mắt
            if eyes_closed:
                cv2.putText(frame, 'EYES CLOSED - BLINK DETECTED!', (w//2 - 150, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            else:
                cv2.putText(frame, 'Eyes Open', (w//2 - 80, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        else:
            self.last_blink_state = False
            cv2.putText(frame, 'No face detected', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Show video feed with eye detection
        cv2.imshow('Eye Blink Detection - Flappy Bird Control', frame)
        cv2.waitKey(1)
        
        return jump
    
    def release(self):
        """Release camera resources"""
        self.cap.release()
        cv2.destroyAllWindows()


# Simple function for direct import
_gesture_controller = None

def detect_jump():
    """
    Phát hiện nhấp mắt để điều khiển
    Gọi hàm này liên tục trong vòng lặp game
    Trả về True khi phát hiện blink
    """
    global _gesture_controller
    
    if _gesture_controller is None:
        _gesture_controller = GestureController()
    
    try:
        return _gesture_controller.detect_jump()
    except Exception as e:
        print(f"Eye detection error: {e}")
        return False


def close_gesture_control():
    """Clean up resources"""
    global _gesture_controller
    if _gesture_controller:
        _gesture_controller.release()
        _gesture_controller = None

