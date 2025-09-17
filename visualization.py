# visualization.py
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import cv2

def setup_display_figure(params):
    import matplotlib.gridspec as gridspec
    import matplotlib.pyplot as plt
    plt.ion()
    fig = plt.figure(figsize=(18, 12))

    fig.canvas.manager.set_window_title("Football Live Replay System Monitor")

    # Use gridspec for flexible layout
    gs = gridspec.GridSpec(2, 4, width_ratios=[2, 2, 1, 1], height_ratios=[2, 1])

    # Camera 1 and replay view on the same row, same size
    axes = {
        'stadium3d': fig.add_subplot(gs[0, 0], projection='3d'),
        'cams': [fig.add_subplot(gs[0, 1]) if i == 0 else fig.add_subplot(gs[1, i+1]) for i in range(min(3, params.num_cameras))],
        'replay': fig.add_subplot(gs[0, 2]),  # Replay view now same size and row as camera 1
        'latency': fig.add_subplot(gs[1, 0]),
        'fps': fig.add_subplot(gs[1, 1]),
        'response': fig.add_subplot(gs[1, 2]),
        'status': fig.add_subplot(gs[1, 3])
    }

    return fig, axes

def update_display(fig, axes, params, metrics, current_time, video_frame, replay_data):
    """Update dashboard using pre-created axes."""
    
    # 3D stadium
    draw_3d_stadium_layout(axes['stadium3d'], params, current_time)

    # Camera feeds
    for idx, ax_cam in enumerate(axes['cams']):
        ax_cam.clear()
        if idx < len(video_frame.get('cameras', [])):
            frame_bgr = video_frame['cameras'][idx]['data']
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            ax_cam.imshow(frame_rgb)
            ax_cam.set_title(f"Camera {idx+1}")
        ax_cam.axis('off')

    # Replay display
    ax_replay = axes['replay']
    ax_replay.clear()
    if replay_data and 'frame' in replay_data and replay_data['frame'].get('data') is not None:
        rf = replay_data['frame']['data']
        ax_replay.imshow(cv2.cvtColor(rf, cv2.COLOR_BGR2RGB))
        ax_replay.set_title("Selected Replay View")
    else:
        ax_replay.text(0.5, 0.5, "No Active Replay", ha='center', va='center')
        ax_replay.set_title("Replay View")
    ax_replay.axis('off')

    # Latency plot
    ax_lat = axes['latency']
    ax_lat.clear()
    if metrics['time']:
        ax_lat.plot(metrics['time'], metrics['latency'], linewidth=2)
        ax_lat.axhline(y=params.latency_target, color='r', linestyle='--', linewidth=2)
        ax_lat.set_ylim(0, max(400, max(metrics['latency'])*1.1))
    ax_lat.set_title("System Latency (ms)")
    ax_lat.set_xlabel("Time (s)")
    ax_lat.set_ylabel("Latency (ms)")
    ax_lat.grid(True)

    # Frame rate plot
    ax_fps = axes['fps']
    ax_fps.clear()
    if metrics['time']:
        ax_fps.plot(metrics['time'], metrics['frameRate'], linewidth=2)
        ax_fps.axhline(y=params.frame_rate_target, color='r', linestyle='--', linewidth=2)
        ax_fps.set_ylim(0, 80)
    ax_fps.set_title("Frame Rate (fps)")
    ax_fps.set_xlabel("Time (s)")
    ax_fps.set_ylabel("FPS")
    ax_fps.grid(True)

    # Response time plot
    ax_resp = axes['response']
    ax_resp.clear()
    if metrics['responseTime']:
        ax_resp.plot(list(range(1, len(metrics['responseTime'])+1)),
                     metrics['responseTime'], 'm-o', linewidth=2)
        ax_resp.axhline(y=params.response_target*1000, color='r', linestyle='--', linewidth=2)
    ax_resp.set_title("Response Time (ms)")
    ax_resp.set_xlabel("Event Count")
    ax_resp.set_ylabel("Response (ms)")
    ax_resp.grid(True)

    # System status
    display_system_status(axes['status'], params, current_time, metrics)

    plt.tight_layout()
    plt.pause(0.01)  # slightly longer pause for stability

def draw_3d_stadium_layout(ax, params, current_time):
    ax.clear()
    field_len, field_w = params.field_size
    stand_height = 20
    stand_depth = 30
    tiers = 5
    colors = ['red', 'orange', 'yellow', 'blue', 'cyan']

    ax.set_title("3D Stadium Visualization")
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Y (m)")
    ax.set_zlabel("Z (m)")
    ax.set_box_aspect((field_len + 2*stand_depth, field_w + 2*stand_depth, stand_height+25))

    # Draw field (rectangle)
    field = [
        [(-field_len/2, -field_w/2, 0), (field_len/2, -field_w/2, 0),
         (field_len/2, field_w/2, 0), (-field_len/2, field_w/2, 0)]
    ]
    ax.add_collection3d(Poly3DCollection(field, facecolors='green', linewidths=1, edgecolors='white', alpha=0.8))

    # Field markings
    # Center circle
    theta = np.linspace(0, 2*np.pi, 100)
    cx, cy, r = 0, 0, 9.15
    ax.plot(cx + r*np.cos(theta), cy + r*np.sin(theta), zs=0.1, color='white', linewidth=2)
    # Halfway line
    ax.plot([0, 0], [-field_w/2, field_w/2], zs=0.1, color='white', linewidth=2)
    # Penalty boxes and goals
    for side in [-1, 1]:
        # Penalty box
        pb_len, pb_w = 16.5, 40.3
        x0 = side * (field_len/2 - pb_len)
        ax.plot([x0, x0], [-pb_w/2, pb_w/2], zs=0.1, color='white', linewidth=2)
        ax.plot([side*field_len/2, x0], [pb_w/2, pb_w/2], zs=0.1, color='white', linewidth=2)
        ax.plot([side*field_len/2, x0], [-pb_w/2, -pb_w/2], zs=0.1, color='white', linewidth=2)
        # Goal
        goal_w = 7.32
        ax.plot([side*field_len/2, side*field_len/2], [-goal_w/2, goal_w/2], zs=0.1, color='white', linewidth=4)

    # Draw curved stands with tiered colored seating (ellipse for each tier)
    for tier in range(tiers):
        z0 = tier * (stand_height / tiers)
        z1 = (tier + 1) * (stand_height / tiers)
        color = colors[tier % len(colors)]
        for angle in np.linspace(0, 2*np.pi, 5, endpoint=False):
            # Draw 4 main curved stands
            phi = np.linspace(angle, angle + 2*np.pi/5, 50)
            rx0 = field_len/2 + stand_depth * (tier/tiers)
            ry0 = field_w/2 + stand_depth * (tier/tiers)
            rx1 = field_len/2 + stand_depth * ((tier+1)/tiers)
            ry1 = field_w/2 + stand_depth * ((tier+1)/tiers)
            x0 = rx0 * np.cos(phi)
            y0 = ry0 * np.sin(phi)
            x1 = rx1 * np.cos(phi)
            y1 = ry1 * np.sin(phi)
            verts = []
            for i in range(len(phi)):
                verts.append((x0[i], y0[i], z0))
            for i in reversed(range(len(phi))):
                verts.append((x1[i], y1[i], z1))
            ax.add_collection3d(Poly3DCollection([verts], facecolors=color, linewidths=0.5, edgecolors='k', alpha=0.7))

    # Facade (front wall)
    facade_height = 8
    facade = [
        [(-field_len/2-stand_depth, -field_w/2-stand_depth, 0),
         (field_len/2+stand_depth, -field_w/2-stand_depth, 0),
         (field_len/2+stand_depth, -field_w/2-stand_depth, facade_height),
         (-field_len/2-stand_depth, -field_w/2-stand_depth, facade_height)]
    ]
    ax.add_collection3d(Poly3DCollection(facade, facecolors='orange', edgecolors='k', alpha=0.8))

    # Entrance (centered)
    ent_w, ent_h = 12, 6
    ent_z = 0
    ent_x0 = -ent_w/2
    ent_x1 = ent_w/2
    ent_y = -field_w/2-stand_depth-0.1
    ax.add_collection3d(Poly3DCollection([[
        (ent_x0, ent_y, ent_z),
        (ent_x1, ent_y, ent_z),
        (ent_x1, ent_y, ent_z+ent_h),
        (ent_x0, ent_y, ent_z+ent_h)
    ]], facecolors='tan', edgecolors='brown', alpha=1.0))

    # Lighting towers at each corner
    tower_height = stand_height + 15
    for x, y in [
        (field_len/2+stand_depth, field_w/2+stand_depth),
        (field_len/2+stand_depth, -field_w/2-stand_depth),
        (-field_len/2-stand_depth, field_w/2+stand_depth),
        (-field_len/2-stand_depth, -field_w/2-stand_depth)
    ]:
        ax.plot([x, x], [y, y], [0, tower_height], color='gray', linewidth=3)
        # Tower lights (cluster of bulbs)
        for dx in [-2, 0, 2]:
            for dy in [-2, 0, 2]:
                ax.scatter([x+dx], [y+dy], [tower_height], color='white', s=60, marker='o')

    # Scoreboard above main stand
    sb_w, sb_h = 18, 7
    sb_z = stand_height + 10
    sb_y = field_w/2 + stand_depth + 2
    scoreboard = [
        [(-sb_w/2, sb_y, sb_z),
         (sb_w/2, sb_y, sb_z),
         (sb_w/2, sb_y, sb_z+sb_h),
         (-sb_w/2, sb_y, sb_z+sb_h)]
    ]
    ax.add_collection3d(Poly3DCollection(scoreboard, facecolors='black', edgecolors='red', alpha=0.9))
    ax.text(0, sb_y, sb_z+sb_h/2, "SCOREBOARD", color='white', fontsize=10, ha='center', va='center')

    # LED banners (around the field)
    led_h = 1.2
    for side in [-1, 1]:
        # Side banners
        ax.add_collection3d(Poly3DCollection([[
            (-field_len/2, side*(field_w/2+0.5), led_h),
            (field_len/2, side*(field_w/2+0.5), led_h),
            (field_len/2, side*(field_w/2+0.5), led_h+0.5),
            (-field_len/2, side*(field_w/2+0.5), led_h+0.5)
        ]], facecolors='cyan', edgecolors='blue', alpha=0.7))
        # End banners
        ax.add_collection3d(Poly3DCollection([[
            (side*(field_len/2+0.5), -field_w/2, led_h),
            (side*(field_len/2+0.5), field_w/2, led_h),
            (side*(field_len/2+0.5), field_w/2, led_h+0.5),
            (side*(field_len/2+0.5), -field_w/2, led_h+0.5)
        ]], facecolors='cyan', edgecolors='blue', alpha=0.7))

    # Add a well-structured roof (rounded, translucent, above stands)
    roof_height = stand_height + 18
    phi = np.linspace(0, 2*np.pi, 100)
    rx = field_len/2 + stand_depth + 2
    ry = field_w/2 + stand_depth + 2
    roof_verts = [(rx*np.cos(a), ry*np.sin(a), roof_height) for a in phi]
    ax.add_collection3d(Poly3DCollection([roof_verts], facecolors='lightgray', edgecolors='k', alpha=0.25))

    # Crowd (random points in stands)
    num_points = 400
    for tier in range(tiers):
        z = (tier + 0.5) * (stand_height / tiers)
        rx = field_len/2 + stand_depth * ((tier+0.5)/tiers)
        ry = field_w/2 + stand_depth * ((tier+0.5)/tiers)
        theta = np.random.uniform(0, 2*np.pi, num_points//tiers)
        x = rx * np.cos(theta)
        y = ry * np.sin(theta)
        ax.scatter(x, y, z, c=np.random.choice(colors), s=8, alpha=0.8)

    # Stadium name on facade
    ax.text(0, -field_w/2-stand_depth-2, facade_height+2, "GRAND ARENA", color='white', fontsize=14, ha='center', va='center', fontweight='bold')

    ax.text(-field_len/2-stand_depth, -field_w/2-stand_depth, stand_height+2,
            f"Time: {current_time:.1f}s")

def display_system_status(ax, params, current_time, metrics):
    ax.clear()
    ax.set_title("System Status")
    ax.axis('off')

    lines = []
    if metrics['latency']:
        current_latency = metrics['latency'][-1]
        current_fps = metrics['frameRate'][-1]
        latency_ok = current_latency <= params.latency_target
        fps_ok = current_fps >= params.frame_rate_target * 0.95
        lines.append("=== SYSTEM STATUS ===")
        lines.append(f"Latency: {current_latency:.0f} ms {'OK' if latency_ok else 'WARN'}")
        lines.append(f"Frame Rate: {current_fps:.1f} fps {'OK' if fps_ok else 'WARN'}")
        lines.append(f"Events: {len(metrics['eventTimes'])}")
        lines.append(f"Quality: HD Ready")
        lines.append(f"Network: 2.1 Gbps")
        lines.append(f"Screens: {params.num_screens}/4 Active")
        lines.append("")
        lines.append("STATUS: OPERATIONAL")
        lines.append(f"Runtime: {current_time:.1f} sec")
    else:
        lines = [
            "=== SYSTEM STATUS ===",
            "Latency: Measuring...",
            "Frame Rate: Measuring...",
            "Events: 0",
            "Quality: HD Ready",
            "Network: 2.1 Gbps",
            f"Screens: {params.num_screens}/4 Active",
            "",
            "STATUS: OPERATIONAL",
            f"Runtime: {current_time:.1f} sec"
        ]

    y = 0.95
    for line in lines:
        ax.text(0.02, y, line, transform=ax.transAxes, fontsize=10, fontweight='bold')
        y -= 0.08
