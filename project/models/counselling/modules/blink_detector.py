import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[4]))

import cv2
import threading
import time
from collections import deque
from datetime import datetime

from project.config import BASE_DIR

class ContinuousBlinkDetector:
    """
    Continuous blink detection running in background thread.
    Tracks blink rate over time and provides statistics.
    """
    
    def __init__(self, blink_window_size=10, camera_index=0):
        """
        Initialize blink detector.
        
        Args:
            blink_window_size: Time window (seconds) to calculate blink rate
            camera_index: Index of camera to use (0=built-in, 1=external USB, etc.)
        """
        self.blink_window_size = blink_window_size
        self.camera_index = camera_index
        self.is_running = False
        self.thread = None
        
        # Blink tracking
        self.blink_count = 0
        self.eyes_closed_frames = 0
        self.eyes_closed_threshold = 3  # frames needed to detect a blink
        
        # Historical data (timestamp, blink_count, blink_rate)
        self.blink_history = deque()
        self.last_blink_time = time.time()
        self.session_start_time = time.time()
        
        # Lock for thread safety
        self.lock = threading.Lock()
        
        # Cascade classifiers
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            str(BASE_DIR / "project/models/counselling/modules/haarcascade_eye.xml")
        )
    
    def start(self):
        """Start continuous blink detection in background thread"""
        if self.is_running:
            print("Blink detector already running")
            return
        
        self.is_running = True
        self.session_start_time = time.time()
        self.thread = threading.Thread(target=self._detect_blinks, daemon=True)
        self.thread.start()
        print("Blink detection started (running in background)")
    
    def stop(self):
        """Stop blink detection"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=2)
        cv2.destroyAllWindows()
        print("Blink detection stopped")
    
    def _detect_blinks(self):
        """Main blink detection loop (runs in background thread)"""
        cap = cv2.VideoCapture(self.camera_index)
        
        if not cap.isOpened():
            print(f"Error: Could not open camera {self.camera_index} for blink detection")
            self.is_running = False
            return
        
        frame_count = 0
        
        while self.is_running:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            frame_count += 1
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            blink_detected = False
            
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
                
                roi_gray = gray[y:y + h, x:x + w]
                roi_color = frame[y:y + h, x:x + w]
                
                # Detect eyes
                eyes = self.eye_cascade.detectMultiScale(roi_gray)
                
                if len(eyes) >= 2:
                    # Eyes open
                    self.eyes_closed_frames = 0
                    for (ex, ey, ew, eh) in eyes:
                        cv2.rectangle(roi_color, (ex, ey), (ex + ew, ey + eh), (0, 255, 0), 2)
                else:
                    # Eyes closed or not visible
                    self.eyes_closed_frames += 1
                    if self.eyes_closed_frames > self.eyes_closed_threshold:
                        with self.lock:
                            self.blink_count += 1
                        self.eyes_closed_frames = 0
                        blink_detected = True
            
            # Display info on frame
            with self.lock:
                elapsed = time.time() - self.session_start_time
                blink_rate = self._calculate_current_blink_rate()
                cv2.putText(frame, f"Blinks: {self.blink_count}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f"Rate: {blink_rate:.1f} blinks/min", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f"Time: {elapsed:.1f}s", (10, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow('Blink Detection (Press Q to hide)', frame)
            
            # Press 'q' to hide window (but continue detection)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                cv2.destroyAllWindows()
        
        cap.release()
        cv2.destroyAllWindows()
    
    def _calculate_current_blink_rate(self):
        """Calculate blinks per minute"""
        elapsed = time.time() - self.session_start_time
        if elapsed < 1:
            return 0
        blinks_per_second = self.blink_count / elapsed
        return blinks_per_second * 60  # Convert to per minute
    
    def get_blink_rate(self):
        """Get current blink rate (blinks per minute)"""
        with self.lock:
            return self._calculate_current_blink_rate()
    
    def get_blink_count(self):
        """Get total blink count so far"""
        with self.lock:
            return self.blink_count
    
    def get_session_duration(self):
        """Get elapsed session time in seconds"""
        return time.time() - self.session_start_time
    
    def get_blink_stats(self):
        """Get comprehensive blink statistics"""
        with self.lock:
            elapsed = time.time() - self.session_start_time
            blink_rate = self._calculate_current_blink_rate()
            
            return {
                "total_blinks": self.blink_count,
                "blink_rate_per_minute": round(blink_rate, 2),
                "session_duration_seconds": round(elapsed, 2),
                "timestamp": datetime.now().isoformat()
            }
    
    def reset(self):
        """Reset blink counter (use with caution)"""
        with self.lock:
            self.blink_count = 0
            self.session_start_time = time.time()
            self.blink_history.clear()


# Global detector instance
_detector = None


def initialize_blink_detector(camera_index=0):
    """Initialize the global blink detector"""
    global _detector
    _detector = ContinuousBlinkDetector(camera_index=camera_index)
    return _detector


def start_blink_detection(camera_index=0):
    """Start continuous blink detection"""
    global _detector
    if _detector is None:
        _detector = ContinuousBlinkDetector(camera_index=camera_index)
    _detector.start()


def stop_blink_detection():
    """Stop blink detection"""
    global _detector
    if _detector:
        _detector.stop()


def get_blink_rate():
    """Get current blink rate"""
    global _detector
    if _detector:
        return _detector.get_blink_rate()
    return 0


def get_blink_count():
    """Get total blink count"""
    global _detector
    if _detector:
        return _detector.get_blink_count()
    return 0


def get_blink_stats():
    """Get comprehensive blink statistics"""
    global _detector
    if _detector:
        return _detector.get_blink_stats()
    return None


def set_camera_index(camera_index):
    """
    Change the camera index to use for blink detection.
    Must be called before starting detection.
    """
    global _detector
    if _detector and _detector.is_running:
        print("Error: Cannot change camera while detection is running. Stop detection first.")
        return False
    
    _detector = ContinuousBlinkDetector(camera_index=camera_index)
    print(f"Camera index set to: {camera_index}")
    return True
