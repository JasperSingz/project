# components.py
import numpy as np
import cv2
import random
import time

# ---------------- Video Input Component ----------------
class VideoInputComponent:
    def __init__(self, params, video_loader):
        self.params = params
        self.video_loader = video_loader

    def capture_frame(self, t):
        raw_dict = self.video_loader.get_next_frame()
        if raw_dict is None or 'cameras' not in raw_dict or not raw_dict['cameras']:
            return None  # Return None if no frame is available
        raw = raw_dict['cameras'][0]['data']  # get actual frame
        h, w = raw.shape[:2]

        frame = {'timestamp': t, 'cameras': []}

        for i in range(self.params.num_cameras):
           cam = {'id': i+1, 'angle': i*90}
           if i == 0:
            cam_frame = raw.copy()
           elif i == 1:
            crop = raw[h//4:h//4+h//2, w//4:w//4+w//2]
            cam_frame = cv2.resize(crop, (w, h))
           elif i == 2:
            cam_frame = raw.copy()
            cam_frame[:, :, 2] = (cam_frame[:, :, 2]*0.8).astype(cam_frame.dtype)
           else:
            cam_frame = cv2.flip(raw, 1)

        cam['data'] = cam_frame
        cam['quality'] = 0.7 + 0.3*random.random()
        frame['cameras'].append(cam)

        return frame


# ---------------- Event Trigger Component ----------------
class EventTriggerComponent:
    def __init__(self):
        pass

    def check_event(self, t):
        # Higher probability during first 5s of each 30s window
        if (t % 30.0) < 5.0:
            return random.random() < 0.3
        else:
            return random.random() < 0.05

# ---------------- Buffer Selector (keeps buffer and selects best camera) ----------------
class BufferSelectorComponent:
    def __init__(self, params):
        self.params = params
        self.buffer = []  # stores recent frames if needed

    def select_best_angle(self, frame):
        # choose camera with highest quality
        qualities = [c['quality'] for c in frame['cameras']]
        best_idx = int(np.argmax(qualities))
        selected = frame['cameras'][best_idx].copy()
        selected['selectionReason'] = f"Best quality: {qualities[best_idx]:.2f}"
        return selected

# ---------------- Replay Speed Component ----------------
class ReplaySpeedComponent:
    def __init__(self):
        pass

    def process_replay(self, frame, t):
        if frame is None:
            return None
        replay = {
            'frame': frame,
            'speed': 0.5,  # slow motion
            'timestamp': t,
            'duration': 10.0
        }
        return replay

# ---------------- Stadium Model ----------------
class StadiumModelComponent:
    def __init__(self, params):
        self.params = params

    def update_model(self, t):
        field_len, field_w = self.params.field_size
        positions = [
            (-field_len/2, 0, self.params.stadium_height),
            (field_len/2, 0, self.params.stadium_height),
            (0, -field_w/2, self.params.stadium_height),
            (0, field_w/2, self.params.stadium_height)
        ]
        return {'fieldDimensions': self.params.field_size,
                'screenPositions': positions,
                'timestamp': t}

# ---------------- Screen Controller ----------------
class ScreenControllerComponent:
    def __init__(self, params):
        self.params = params

    def update_screens(self, replay_data, stadium_data):
        brightness = 0.8 + 0.2 * np.sin(stadium_data['timestamp'] * 0.1)
        return {
            'numScreens': self.params.num_screens,
            'brightness': brightness,
            'content': replay_data,
            'positions': stadium_data['screenPositions']
        }

# ---------------- Stadium Screens (display integration point) ----------------
class StadiumScreensComponent:
    def __init__(self):
        pass

    def display_content(self, screen_data):
        # Placeholder — actual display handled in visualization module
        return

# ---------------- Latency Monitor ----------------
class LatencyMonitorComponent:
    def __init__(self):
        pass

    def measure_latency(self, frame_time_ms):
        processing_delay = 50 + 30 * random.random()
        network_delay = 20 + 10 * random.random()
        display_delay = 30 + 20 * random.random()
        latency = frame_time_ms + processing_delay + network_delay + display_delay
        return latency

# ---------------- Response Monitor ----------------
class ResponseMonitorComponent:
    def __init__(self):
        self._last_event_time = -1e9

    def measure_response(self, event_triggered, current_time):
        if event_triggered:
            self._last_event_time = current_time
            return 0.0
        else:
            if (current_time - self._last_event_time) < 5.0:
                return (current_time - self._last_event_time) * 1000.0
            else:
                return float('nan')

# ---------------- Frame Rate Monitor ----------------
class FrameRateMonitorComponent:
    def __init__(self, params):
        self.params = params
        self._frame_times = []

    def measure_frame_rate(self, frame_time_ms):
        self._frame_times.append(frame_time_ms)
        if len(self._frame_times) > 60:
            self._frame_times = self._frame_times[-60:]
        if len(self._frame_times) > 0:
            avg_frame_time = sum(self._frame_times) / len(self._frame_times)
            frame_rate = 1000.0 / avg_frame_time if avg_frame_time > 0 else self.params.frame_rate
            return frame_rate
        return self.params.frame_rate

# ---------------- System Status ----------------
class SystemStatusComponent:
    def __init__(self):
        pass

    def update_status(self):
        return {
            'operational': True,
            'quality': 'HD Ready',
            'network': '2.1 Gbps',
            'screens': '4/4 Active'
        }
