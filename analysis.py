# analysis.py
import matplotlib.pyplot as plt
import numpy as np

def display_final_results(metrics, params):
    print("\n=== FINAL SIMULATION RESULTS ===")
    if metrics is None:
        print("No metrics data collected.")
        return
    if metrics['time']:
        duration = max(metrics['time'])
    else:
        duration = 0.0
    print(f"Simulation Duration: {duration:.1f} seconds")
    print(f"Total Frames Processed: {len(metrics['time'])}")
    print(f"Events Detected: {len(metrics['eventTimes'])}")

    if metrics['latency']:
        avg_latency = float(np.mean(metrics['latency']))
        max_latency = float(np.max(metrics['latency']))
        success_latency = float(np.sum(np.array(metrics['latency']) <= params.latency_target) / len(metrics['latency']) * 100.0)
        avg_fps = float(np.mean(metrics['frameRate']))
        min_fps = float(np.min(metrics['frameRate']))
        success_fps = float(np.sum(np.array(metrics['frameRate']) >= params.frame_rate_target * 0.95) / len(metrics['frameRate']) * 100.0)

        print("\nLatency Performance:")
        print(f"  Average: {avg_latency:.2f} ms")
        print(f"  Maximum: {max_latency:.2f} ms")
        print(f"  Target: <{params.latency_target} ms")
        print(f"  Success Rate: {success_latency:.1f}%")

        print("\nFrame Rate Performance:")
        print(f"  Average: {avg_fps:.2f} fps")
        print(f"  Minimum: {min_fps:.2f} fps")
        print(f"  Target: {params.frame_rate_target} fps")
        print(f"  Success Rate: {success_fps:.1f}%")

        if metrics['responseTime']:
            avg_resp = float(np.mean(metrics['responseTime']))
            max_resp = float(np.max(metrics['responseTime']))
            resp_success = float(np.sum(np.array(metrics['responseTime']) <= params.response_target*1000.0) / len(metrics['responseTime']) * 100.0)
            print("\nResponse Time Performance:")
            print(f"  Average: {avg_resp:.2f} ms")
            print(f"  Maximum: {max_resp:.2f} ms")
            print(f"  Target: <{params.response_target:.2f} s ({params.response_target*1000:.0f} ms)")
            print(f"  Success Rate: {resp_success:.1f}%")
        else:
            print("\nNo response time events collected.")

        # Plot summary charts
        fig, axs = plt.subplots(2, 2, figsize=(10, 8))
        axs = axs.flatten()

        axs[0].bar(['Average', 'Maximum', 'Target'], [avg_latency, max_latency, params.latency_target])
        axs[0].set_ylabel('Latency (ms)')
        axs[0].set_title('Latency Performance')

        axs[1].bar(['Average', 'Minimum', 'Target'], [avg_fps, min_fps, params.frame_rate_target])
        axs[1].set_ylabel('Frame Rate (fps)')
        axs[1].set_title('Frame Rate Performance')

        if metrics['responseTime']:
            axs[2].bar(['Average', 'Maximum', 'Target (ms)'], [avg_resp, max_resp, params.response_target*1000])
            axs[2].set_ylabel('Response Time (ms)')
            axs[2].set_title('Response Time Performance')
        else:
            axs[2].text(0.5, 0.5, 'No response time data', ha='center', va='center')
            axs[2].set_title('Response Time Performance')

        # Success rates
        if metrics['responseTime']:
            succ = [success_latency, success_fps, resp_success]
            labels = ['Latency', 'Frame Rate', 'Response']
        else:
            succ = [success_latency, success_fps]
            labels = ['Latency', 'Frame Rate']
        axs[3].bar(labels, succ)
        axs[3].set_ylim(0, 100)
        axs[3].set_ylabel('Success Rate (%)')
        axs[3].set_title('Performance Success Rates')

        plt.tight_layout()
        plt.show(block=True)  # <-- This keeps the graphs open until you close them

    else:
        print("No performance data collected.")
