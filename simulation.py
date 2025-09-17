# simulation.py
import time
from components import (
    VideoInputComponent, EventTriggerComponent, BufferSelectorComponent,
    ReplaySpeedComponent, StadiumModelComponent, ScreenControllerComponent,
    StadiumScreensComponent, LatencyMonitorComponent, ResponseMonitorComponent,
    FrameRateMonitorComponent, SystemStatusComponent
)
from visualization import setup_display_figure, update_display
from analysis import display_final_results

# ------------------ System Components ------------------
def create_system_components(params, video_loader):
    system = {}
    system['videoInput'] = VideoInputComponent(params, video_loader)
    system['eventTrigger'] = EventTriggerComponent()
    system['bufferSelector'] = BufferSelectorComponent(params)
    system['replaySpeed'] = ReplaySpeedComponent()
    system['stadiumModel'] = StadiumModelComponent(params)
    system['screenController'] = ScreenControllerComponent(params)
    system['stadiumScreens'] = StadiumScreensComponent()
    system['latencyMonitor'] = LatencyMonitorComponent()
    system['responseMonitor'] = ResponseMonitorComponent()
    system['frameRateMonitor'] = FrameRateMonitorComponent(params)
    system['status'] = SystemStatusComponent()
    return system

# ------------------ Metrics ------------------
def initialize_metrics():
    return {
        'time': [],
        'latency': [],
        'frameRate': [],
        'responseTime': [],
        'events': [],
        'eventTimes': []
    }

def update_metrics(metrics, latency, responseTime, frameRate, t, eventTriggered):
    metrics['time'].append(t)
    metrics['latency'].append(latency)
    metrics['frameRate'].append(frameRate)
    if eventTriggered:
        metrics['eventTimes'].append(t)
    if responseTime == responseTime:  # not NaN
        metrics['responseTime'].append(responseTime)
    return metrics

# ------------------ Main Simulation Loop ------------------
def run_simulation(params, video_loader):
    system = create_system_components(params, video_loader)
    fig, axes = setup_display_figure(params)
    metrics = initialize_metrics()
    t = 0.0
    frame_count = 0

    print("Starting simulation...")
    try:
        while t < params.simulation_time:
            frame_start = time.time()

            # Capture video frames from all cameras
            video_frame = system['videoInput'].capture_frame(t)
            if video_frame is None:
                print("No frame received. Skipping this iteration.")
                t += params.dt
                continue

            event_triggered = system['eventTrigger'].check_event(t)

            # Replay processing if event triggered
            selected_frame = None
            replay_data = None
            if event_triggered:
                selected_frame = system['bufferSelector'].select_best_angle(video_frame)
                replay_data = system['replaySpeed'].process_replay(selected_frame, t)

            # Update stadium model and screens
            stadium_data = system['stadiumModel'].update_model(t)
            screen_data = system['screenController'].update_screens(replay_data, stadium_data)
            system['stadiumScreens'].display_content(screen_data)

            # Measure timing metrics
            frame_time_ms = (time.time() - frame_start) * 1000.0
            latency = system['latencyMonitor'].measure_latency(frame_time_ms)
            response_time = system['responseMonitor'].measure_response(event_triggered, t)
            actual_fps = system['frameRateMonitor'].measure_frame_rate(frame_time_ms)

            metrics = update_metrics(metrics, latency, response_time, actual_fps, t, event_triggered)

            # Update visualization every N frames
            if hasattr(params, 'display_update_every') and frame_count % params.display_update_every == 0:
                update_display(fig, axes, params, metrics, t, video_frame, replay_data)

            frame_count += 1
            t += params.dt

            # Remove excessive sleep, only sleep if needed to maintain real-time rate
            elapsed = time.time() - frame_start
            sleep_time = params.dt - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)
            # If sleep_time <= 0, skip sleeping to avoid unnecessary delay
    finally:
        video_loader.release()
        print("Simulation finished. Preparing final analysis...")
        display_final_results(metrics, params)
    return metrics
