import cv2
import numpy as np
import os
import sys

class VideoLoader:
    def __init__(self, params):
        self.params = params
        self.frames = []          # list of frames per camera
        self.num_frames = 0
        self.frame_rate = None
        self.height = None
        self.width = None
        self.current_index = 0    # for get_next_frame
        self.cap = None           # for live video
        self.is_live = False
        self.is_colab = 'google.colab' in sys.modules

    def load_video_sample(self):
        """Load real video if available, else generate synthetic video"""
        # Use first video path from list
        if self.params.use_sample_video and self.params.video_sample_paths:
            path = self.params.video_sample_paths[0]
            if os.path.exists(path):
                cap = cv2.VideoCapture(path)
                if not cap.isOpened():
                    print("WARNING: Could not open video, switching to synthetic data")
                    return self.create_synthetic_video_data()

                self.frame_rate = int(cap.get(cv2.CAP_PROP_FPS))
                self.width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                self.height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                self.num_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

                max_frames = min(100, self.num_frames)
                print(f"Reading {max_frames} frames from video: {path}")

                for i in range(max_frames):
                    ret, frame = cap.read()
                    if not ret:
                        break
                    self.frames.append(frame)
                    if i % 10 == 0:
                        print(f"Read frame {i}/{max_frames}")
                cap.release()
                self.num_frames = len(self.frames)
                print(f"Loaded video: {self.num_frames} frames, {self.width}x{self.height}")
            else:
                print(f"WARNING: Video not found at {path}, using synthetic video")
                self.create_synthetic_video_data()
        else:
            print("WARNING: Using synthetic video data.")
            self.create_synthetic_video_data()

    def load_live_video(self):
        """Initialize live video capture from the default camera."""
        if self.is_colab:
            print("INFO: Using Colab webcam widget for live image capture.")
            self.is_live = True
        else:
            self.cap = cv2.VideoCapture(0)
            # Set optimal resolution and frame rate for smooth live feed
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)   # Lower width for faster performance
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)  # Lower height for faster performance
            self.cap.set(cv2.CAP_PROP_FPS, 30)            # 30 FPS is usually smooth
            if not self.cap.isOpened():
                raise RuntimeError("Could not open camera.")
            self.is_live = True
            self.frame_rate = int(self.cap.get(cv2.CAP_PROP_FPS))
            self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            print(f"Live camera opened: {self.width}x{self.height} @ {self.frame_rate} FPS")

    def create_synthetic_video_data(self):
        """Generate synthetic football field video"""
        self.num_frames = 100
        self.frame_rate = 30
        self.height = 240
        self.width = 320
        self.frames = []

        print("Creating synthetic video data...")
        for i in range(self.num_frames):
            frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
            # Green field
            X, Y = np.meshgrid(np.arange(self.width), np.arange(self.height))
            frame[:, :, 1] = (150 + 50 * np.sin(X/20 + i/10)).astype(np.uint8)
            # White lines
            line_mask = (Y % 20 < 2) | (X % 30 < 2)
            frame[line_mask] = 255
            # Moving ball
            ball_x = int(self.width/2 + self.width/3 * np.sin(i/20))
            ball_y = int(self.height/2 + self.height/3 * np.cos(i/30))
            cv2.circle(frame, (ball_x, ball_y), 5, (255, 255, 255), -1)

            self.frames.append(frame)
            if i % 20 == 0:
                print(f"Created synthetic frame {i}/{self.num_frames}")

        print(f"Synthetic video created: {self.num_frames} frames, {self.width}x{self.height}")

    def get_next_frame(self):
        """Return the next video frame (cycling if needed)"""
        if self.is_live and self.cap:
            ret, frame = self.cap.read()
            if not ret or frame is None:
                print("WARNING: Failed to read frame from live camera.")
                return None  # Return None if frame not captured
            return {'cameras': [{'data': frame}]}
        elif self.is_colab and self.is_live:
            from colab_camera import capture_webcam_image
            filename = capture_webcam_image()
            frame = cv2.imread(filename)
            return {'cameras': [{'data': frame}]}
        else:
            if not self.frames:
                self.load_video_sample()  # fallback
            frame = self.frames[self.current_index]
            self.current_index = (self.current_index + 1) % self.num_frames
            return {'cameras': [{'data': frame}]}  # matches video_frame format

    def release(self):
        if self.cap:
            self.cap.release()
            self.cap = None
