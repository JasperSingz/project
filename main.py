from system_parameters import SystemParameters
from video_loader import VideoLoader
from simulation import run_simulation
from analysis import display_final_results  # <-- Import this

def main():
    params = SystemParameters()
    video_loader = VideoLoader(params)
    video_loader.load_live_video()    # use live video from camera 
    # Run simulation and get metrics
    metrics = run_simulation(params, video_loader)
    # Display result graphs after simulation
    display_final_results(metrics, params)

if __name__ == "__main__":
    main()