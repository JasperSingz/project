class SystemParameters:
    def __init__(self):
        # Key Parameters
        self.buffer_size = 300   # seconds
        self.max_latency = 200   # ms
        self.frame_rate = 60     # fps
        self.num_screens = 4
        self.response_time = 2   # seconds

        # Stadium Setup
        self.field_size = (150 ,100) # meters
        self.screen_size = (20, 12)   # meters
        self.stadium_height = 15
        self.num_cameras = 4
        self.resolution = 1080        # 1080p

        # Targets
        self.latency_target = 200   # ms
        self.frame_rate_target = 60 # fps
        self.response_target = 1.1  # seconds

        # Simulation
        self.simulation_time = 20   # seconds
        self.dt = 1/60              # timestep
        self.display_update_every = 5  # update display every 5 frames

        # Video
        # List of video paths for cameras (can add multiple)
        self.video_sample_paths = [
            r"C:\Users\brook\OneDrive\Desktop\jasper\sample.mp4",
            r"C:\Users\brook\OneDrive\Desktop\jasper\sample1.mp4",
            r"C:\Users\brook\OneDrive\Desktop\jasper\sample2.mp4",
            r"C:\Users\brook\OneDrive\Desktop\jasper\sample3.mp4",
        ]
        self.use_sample_video = True

        # Image quality for video processing
        self.image_quality = 1.0  # 1.0 = original, 0.5 = half size, etc.

        print("=== FOOTBALL LIVE REPLAY SYSTEM INITIALIZED ===")
        print(f"Buffer Size: {self.buffer_size} sec")
        print(f"Max Latency: {self.max_latency} ms")
        print(f"Frame Rate: {self.frame_rate} fps")
        print(f"Screens: {self.num_screens}")
        print(f"Field Size: {self.field_size[0]}x{self.field_size[1]} m")
        print(f"Resolution: {self.resolution}p")
        print("================================================\n")
