import cv2
import mediapipe as mp
import math

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    static_image_mode=False,
    model_complexity=1,
    smooth_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
mp_drawing = mp.solutions.drawing_utils

class PoseController:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        self.raise_hand_threshold = 0.4  # Y-coordinate threshold for hand raise detection
        
        # Landmarks indices
        self.LEFT_SHOULDER = 11
        self.RIGHT_SHOULDER = 12
        self.LEFT_WRIST = 9
        self.RIGHT_WRIST = 10
    
    def detect_hand_raise(self, landmarks):
        """
        Detect if either hand is raised above threshold
        Returns True if hand is raised past threshold
        """
        left_wrist = landmarks[self.LEFT_WRIST]
        right_wrist = landmarks[self.RIGHT_WRIST]
        left_shoulder = landmarks[self.LEFT_SHOULDER]
        right_shoulder = landmarks[self.RIGHT_SHOULDER]
        
        # Check if either hand is above shoulder (y-coordinate is lower in screen coordinates)
        left_hand_raised = left_wrist.y < (left_shoulder.y - self.raise_hand_threshold)
        right_hand_raised = right_wrist.y < (right_shoulder.y - self.raise_hand_threshold)
        
        return left_hand_raised or right_hand_raised
    
    def detect_jump(self):
        """
        Detect jump gesture from pose
        Returns True when hand is raised above threshold
        """
        ret, frame = self.cap.read()
        if not ret:
            return False
        
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape
        
        # Convert frame to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb_frame)
        
        jump = False
        
        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            
            # Detect hand raise - jump when hand is raised above threshold
            jump = self.detect_hand_raise(landmarks)
            
            # Draw pose landmarks
            mp_drawing.draw_landmarks(
                frame,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
            )
            
            # Draw key points with labels
            left_wrist = landmarks[self.LEFT_WRIST]
            right_wrist = landmarks[self.RIGHT_WRIST]
            left_shoulder = landmarks[self.LEFT_SHOULDER]
            right_shoulder = landmarks[self.RIGHT_SHOULDER]
            
            # Left hand
            cv2.circle(frame, (int(left_wrist.x * w), int(left_wrist.y * h)), 8, (0, 255, 0), -1)
            cv2.putText(frame, 'L-Wrist', (int(left_wrist.x * w) - 40, int(left_wrist.y * h) - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Left shoulder
            cv2.circle(frame, (int(left_shoulder.x * w), int(left_shoulder.y * h)), 8, (255, 255, 0), -1)
            cv2.putText(frame, 'L-Shoulder', (int(left_shoulder.x * w) - 50, int(left_shoulder.y * h) - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            
            # Right hand
            cv2.circle(frame, (int(right_wrist.x * w), int(right_wrist.y * h)), 8, (255, 0, 0), -1)
            cv2.putText(frame, 'R-Wrist', (int(right_wrist.x * w) + 10, int(right_wrist.y * h) - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
            
            # Right shoulder
            cv2.circle(frame, (int(right_shoulder.x * w), int(right_shoulder.y * h)), 8, (255, 255, 0), -1)
            cv2.putText(frame, 'R-Shoulder', (int(right_shoulder.x * w) + 10, int(right_shoulder.y * h) - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            
            # Draw threshold line
            threshold_y = int((left_shoulder.y - self.raise_hand_threshold) * h)
            cv2.line(frame, (0, threshold_y), (w, threshold_y), (0, 0, 255), 3)
            cv2.putText(frame, 'Raise Hand Above This Line To Jump', (10, threshold_y - 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Display status
            if jump:
                cv2.putText(frame, 'JUMP!', (w//2 - 60, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
            else:
                cv2.putText(frame, 'Raise your hands', (w//2 - 110, 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
        else:
            cv2.putText(frame, 'No pose detected', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Show video feed
        cv2.imshow('Pose Detection Control - Raise Your Hands', frame)
        cv2.waitKey(1)
        
        return jump
    
    def release(self):
        """Release camera resources"""
        self.cap.release()
        cv2.destroyAllWindows()


# Simple function for direct import
_pose_controller = None

def detect_jump():
    """
    Detect pose-based jump gesture
    Raise hand above threshold = Jump instantly
    Call this function repeatedly in your game loop
    """
    global _pose_controller
    
    if _pose_controller is None:
        _pose_controller = PoseController()
    
    try:
        return _pose_controller.detect_jump()
    except Exception as e:
        print(f"Pose detection error: {e}")
        return False


def close_gesture_control():
    """Clean up resources"""
    global _pose_controller
    if _pose_controller:
        _pose_controller.release()
        _pose_controller = None
