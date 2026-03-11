import cv2
import mediapipe as mp
import math
import os

# Initialize MediaPipe Hand Landmarker
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
mp_drawing = mp.solutions.drawing_utils

class GestureController:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        self.pinch_threshold = 33  # pixels - distance between thumb and index finger
        self.jump_triggered = False
        self.last_pinch_state = False
        
    def get_distance(self, point1, point2):
        """Calculate Euclidean distance between two points"""
        return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def detect_pinch(self, landmarks, frame_width, frame_height):
        """
        Detect pinch gesture between thumb and index finger
        Returns True if pinch is detected
        """
        if landmarks is None:
            return False
        
        # Thumb tip: landmark 4
        # Index finger tip: landmark 8
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        
        # Convert normalized coordinates to pixel coordinates
        thumb_x = int(thumb_tip.x * frame_width)
        thumb_y = int(thumb_tip.y * frame_height)
        index_x = int(index_tip.x * frame_width)
        index_y = int(index_tip.y * frame_height)
        
        # Calculate distance
        distance = self.get_distance(
            (thumb_x, thumb_y),
            (index_x, index_y)
        )
        
        return distance < self.pinch_threshold
    
    def detect_jump(self):
        """
        Detect jump gesture from camera
        Returns True when pinch gesture is detected (thumb + index finger touch)
        """
        ret, frame = self.cap.read()
        if not ret:
            return False
        
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape
        
        # Convert frame to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)
        
        jump = False
        
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            
            # Detect pinch
            pinch_detected = self.detect_pinch(hand_landmarks.landmark, w, h)
            
            # Trigger jump only on pinch transition (not while holding)
            if pinch_detected and not self.last_pinch_state:
                jump = True
            
            self.last_pinch_state = pinch_detected
            
            # Draw only thumb and index finger
            thumb_tip = hand_landmarks.landmark[4]
            index_tip = hand_landmarks.landmark[8]
            
            # Vẽ ngón cái
            thumb_x = int(thumb_tip.x * w)
            thumb_y = int(thumb_tip.y * h)
            cv2.circle(frame, (thumb_x, thumb_y), 8, (0, 255, 0), -1)
            cv2.putText(frame, 'Thumb', (thumb_x + 10, thumb_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Vẽ ngón trỏ
            index_x = int(index_tip.x * w)
            index_y = int(index_tip.y * h)
            cv2.circle(frame, (index_x, index_y), 8, (255, 0, 0), -1)
            cv2.putText(frame, 'Index', (index_x + 10, index_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
            
            # Vẽ đường nối giữa 2 ngón tay
            cv2.line(frame, (thumb_x, thumb_y), (index_x, index_y), (0, 255, 255), 2)
            
            # Hiển thị khoảng cách
            distance = self.get_distance((thumb_x, thumb_y), (index_x, index_y))
            cv2.putText(frame, f'Distance: {int(distance)}px', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f'Threshold: {self.pinch_threshold}px', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            
            # Hiển thị trạng thái pinch
            if pinch_detected:
                cv2.putText(frame, 'PINCH DETECTED!', (w//2 - 100, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        else:
            self.last_pinch_state = False
            cv2.putText(frame, 'No hand detected', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Show video feed with hand detection
        cv2.imshow('Hand Gesture Control - Thumb & Index Finger Pinch', frame)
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
    Detect jump gesture from hand pinch
    Call this function repeatedly in your game loop
    Returns True if jump gesture is detected
    """
    global _gesture_controller
    
    if _gesture_controller is None:
        _gesture_controller = GestureController()
    
    try:
        return _gesture_controller.detect_jump()
    except Exception as e:
        print(f"Hand gesture control error: {e}")
        return False


def close_gesture_control():
    """Clean up resources"""
    global _gesture_controller
    if _gesture_controller:
        _gesture_controller.release()
        _gesture_controller = None
