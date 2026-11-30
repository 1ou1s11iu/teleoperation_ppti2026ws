#!/usr/bin/python3
"""
ROS 2 Teleoperation Data Recorder & Presentation Plotter for ppti_teleop.

Usage:
  1. Record live during a Gazebo + Falcon run (press Ctrl+C to stop & auto-plot):
       ros2 run ppti_teleop record_and_plot.py
     (Optionally specify output folder: `--out ~/Desktop/teleop_plots`)

  2. Re-plot an existing CSV file anytime (works with or without ROS 2):
       python3 record_and_plot.py --plot-only ~/Desktop/teleop_plots/teleop_log.csv
"""

import argparse
import csv
import os
import sys
import time
from collections import deque

import numpy as np


def compute_rolling_hz(timestamps: np.ndarray, window_s: float = 0.5):
    """Compute instantaneous rolling frequency [Hz] over a sliding time window."""
    if len(timestamps) < 5:
        return np.array([]), np.array([])
    t0 = timestamps[0]
    t_rel = timestamps - t0
    duration = t_rel[-1]
    if duration < window_s:
        return np.array([]), np.array([])

    grid = np.arange(window_s, duration, 0.1)
    hz_vals = np.zeros_like(grid)
    for i, tg in enumerate(grid):
        count = np.sum((t_rel > (tg - window_s)) & (t_rel <= tg))
        hz_vals[i] = count / window_s
    return grid, hz_vals


def generate_plots(out_dir: str, main_csv: str, freq_csv: str | None = None):
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        print('\n[!] matplotlib is not installed in this Python environment.')
        print(f'    Your data IS safely saved at:\n      {main_csv}')
        print('    To generate the PNG graphs, either:')
        print('      (A) Inside ros2_jazzy: sudo apt install -y python3-matplotlib')
        print(f'          python3 {os.path.abspath(__file__)} --plot-only {main_csv}')
        print('      (B) Or from your host Conda terminal:')
        print(f'          python3 {os.path.abspath(__file__)} --plot-only {main_csv}\n')
        return

    # Load main time-series CSV
    rows = []
    with open(main_csv, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({k: float(v) for k, v in r.items()})

    if len(rows) < 10:
        print(f'[!] Not enough samples in {main_csv} ({len(rows)} rows). Record for at least a few seconds.')
        return

    t = np.array([r['t'] for r in rows])
    ee_x = np.array([r['ee_x'] for r in rows])
    ee_y = np.array([r['ee_y'] for r in rows])
    ee_z = np.array([r['ee_z'] for r in rows])
    tgt_x = np.array([r['tgt_x'] for r in rows])
    tgt_y = np.array([r['tgt_y'] for r in rows])
    tgt_z = np.array([r['tgt_z'] for r in rows])
    ff_x = np.array([r['ff_x'] for r in rows])
    ff_y = np.array([r['ff_y'] for r in rows])
    ff_z = np.array([r['ff_z'] for r in rows])
    ft_x = np.array([r['ft_x'] for r in rows])
    ft_y = np.array([r['ft_y'] for r in rows])
    ft_z = np.array([r['ft_z'] for r in rows])
    clutch = np.array([r['clutch'] for r in rows]) > 0.5

    # Tare wrist F/T sensor using median of first 0.5 seconds (removes constant hand weight)
    init_mask = t <= (t[0] + 0.5)
    if np.sum(init_mask) < 5:
        init_mask = np.arange(min(20, len(t)))
    ft_bias = np.array([
        np.median(ft_x[init_mask]),
        np.median(ft_y[init_mask]),
        np.median(ft_z[init_mask]),
    ])
    ft_net = np.column_stack([ft_x - ft_bias[0], ft_y - ft_bias[1], ft_z - ft_bias[2]])
    ft_mag = np.linalg.norm(ft_net, axis=1)
    ff_mag = np.linalg.norm(np.column_stack([ff_x, ff_y, ff_z]), axis=1)

    err_x = tgt_x - ee_x
    err_y = tgt_y - ee_y
    err_z = tgt_z - ee_z
    err_3d = np.sqrt(err_x**2 + err_y**2 + err_z**2)

    rms_x = np.sqrt(np.mean(err_x**2)) * 1000.0
    rms_y = np.sqrt(np.mean(err_y**2)) * 1000.0
    rms_z = np.sqrt(np.mean(err_z**2)) * 1000.0
    rms_3d = np.sqrt(np.mean(err_3d**2)) * 1000.0

    plt.rcParams.update({
        'font.size': 11,
        'axes.grid': True,
        'grid.alpha': 0.3,
        'figure.facecolor': 'white',
    })

    def shade_clutch(ax):
        if np.any(clutch):
            ax.fill_between(
                t, 0, 1, where=clutch, color='gold', alpha=0.22,
                transform=ax.get_xaxis_transform(), label='Clutch Engaged'
            )

    # ------------------------------------------------------------------
    # Graph 1: Falcon Target vs Franka EE Position Over Time
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(3, 1, figsize=(11, 7.5), sharex=True)
    axes_data = [
        ('X (Forward / Back) [m]', tgt_x, ee_x, rms_x),
        ('Y (Left / Right) [m]', tgt_y, ee_y, rms_y),
        ('Z (Up / Down) [m]', tgt_z, ee_z, rms_z),
    ]
    for ax, (ylabel, tgt, ee, rms) in zip(axes, axes_data):
        shade_clutch(ax)
        ax.plot(t, tgt, '--', color='#1f77b4', lw=1.8, label='Falcon Commanded Target ($x_d$)')
        ax.plot(t, ee, '-', color='#d62728', lw=1.8, label='Franka FR3 Actual EE ($x$)')
        ax.set_ylabel(ylabel)
        ax.set_title(f'{ylabel.split("[")[0].strip()}  (RMS Error: {rms:.1f} mm)', fontsize=10, loc='right')

    axes[0].legend(loc='upper left', ncol=3, frameon=True)
    axes[-1].set_xlabel('Time [s]')
    fig.suptitle(f'Position Tracking: Novint Falcon Target vs. Franka FR3 End-Effector (3D RMS: {rms_3d:.1f} mm)',
                 fontsize=13, fontweight='bold')
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    p1 = os.path.join(out_dir, '1_position_tracking.png')
    fig.savefig(p1, dpi=220)
    plt.close(fig)

    # ------------------------------------------------------------------
    # Graph 2: Loop Frequency Trends Over Time
    # ------------------------------------------------------------------
    if freq_csv and os.path.exists(freq_csv):
        topic_ts = {'falcon': [], 'wrist_ft': [], 'effort': []}
        with open(freq_csv, 'r', newline='') as f:
            reader = csv.DictReader(f)
            for r in reader:
                topic_ts[r['topic']].append(float(r['t']))

        fig, ax = plt.subplots(figsize=(11, 4.8))
        styles = [
            ('falcon', 'Falcon USB Driver (/falcon1/position)', '#1f77b4', 1000.0),
            ('wrist_ft', 'Wrist F/T Sensor (/fr3/wrist_wrench)', '#2ca02c', 1000.0),
            ('effort', 'Impedance Controller (/effort_controller/commands)', '#ff7f0e', 200.0),
        ]
        for key, label, color, target_hz in styles:
            ts = np.array(topic_ts[key])
            gt, hz = compute_rolling_hz(ts, window_s=0.5)
            if len(gt) > 0:
                ax.plot(gt, hz, lw=2.0, color=color,
                        label=f'{label}  [mean: {np.mean(hz):.1f} ± {np.std(hz):.1f} Hz]')
        ax.axhline(1000.0, ls=':', color='gray', lw=1.2, label='1 kHz Haptic Standard')
        ax.axhline(200.0, ls='--', color='gray', lw=1.0, alpha=0.7, label='200 Hz Python Controller Target')
        ax.set_xlabel('Time [s]')
        ax.set_ylabel('Publishing Frequency [Hz]')
        ax.set_title('Real-Time Topic Frequency Trends (0.5 s Rolling Window)', fontsize=13, fontweight='bold')
        ax.legend(loc='best', frameon=True)
        fig.tight_layout()
        p2 = os.path.join(out_dir, '2_frequency_trends.png')
        fig.savefig(p2, dpi=220)
        plt.close(fig)
    else:
        p2 = None

    # ------------------------------------------------------------------
    # Graph 3: Position + Force Feedback & Wrist Contact Force (Block Knock-Over)
    # ------------------------------------------------------------------
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(11, 8.2), sharex=True)

    shade_clutch(ax1)
    ax1.plot(t, ee_x, lw=1.8, label='EE X [m]')
    ax1.plot(t, ee_y, lw=1.8, label='EE Y [m]')
    ax1.plot(t, ee_z, lw=1.8, label='EE Z [m]')
    ax1.set_ylabel('FR3 EE Position [m]')
    ax1.set_title('Franka FR3 End-Effector Position', fontsize=10, loc='right')
    ax1.legend(loc='upper left', ncol=4)

    shade_clutch(ax2)
    ax2.plot(t, ff_x, lw=1.4, label='Falcon Fx')
    ax2.plot(t, ff_y, lw=1.4, label='Falcon Fy')
    ax2.plot(t, ff_z, lw=1.4, label='Falcon Fz')
    ax2.plot(t, ff_mag, 'k--', lw=1.8, label='|F_falcon|')
    ax2.set_ylabel('Haptic Force [N]')
    ax2.set_title('Force Sent to Novint Falcon (/falcon1/force_feedback)', fontsize=10, loc='right')
    ax2.legend(loc='upper left', ncol=5)

    shade_clutch(ax3)
    ax3.plot(t, ft_mag, color='#9467bd', lw=2.0, label='Tared Wrist F/T |F_contact| [N]')
    ax3.axhline(1.0, ls='--', color='#d62728', lw=1.2, label='Contact Threshold (1.0 N)')
    contact_mask = ft_mag > 1.0
    if np.any(contact_mask):
        ax3.fill_between(t, 0, ft_mag, where=contact_mask, color='#d62728', alpha=0.2, label='Contact Detected')
    ax3.set_ylabel('Contact Force [N]')
    ax3.set_xlabel('Time [s]')
    ax3.set_title('Gazebo Wrist F/T Contact Force (/fr3/wrist_wrench, gravity-tared)', fontsize=10, loc='right')
    ax3.legend(loc='upper left', ncol=3)

    fig.suptitle('Teleoperation Contact Event: Position, Haptic Force Feedback & Wrist F/T Sensor',
                 fontsize=13, fontweight='bold')
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    p3 = os.path.join(out_dir, '3_position_and_force_feedback.png')
    fig.savefig(p3, dpi=220)
    plt.close(fig)

    # ------------------------------------------------------------------
    # Graph 4 (Bonus Presentation Visual): 3D Workspace Trajectory + Error vs Force
    # ------------------------------------------------------------------
    fig = plt.figure(figsize=(12.5, 5.2))
    ax3d = fig.add_subplot(1, 2, 1, projection='3d')
    ax3d.plot(tgt_x, tgt_y, tgt_z, '--', color='#1f77b4', alpha=0.65, lw=1.5, label='Falcon Target ($x_d$)')
    sc = ax3d.scatter(ee_x, ee_y, ee_z, c=ft_mag, cmap='inferno', s=10, label='FR3 EE Path (colored by |F_contact|)')
    ax3d.scatter([0.50], [0.0], [0.51], color='red', marker='s', s=90, label='Target Block Initial Pos')
    cbar = fig.colorbar(sc, ax=ax3d, shrink=0.65, pad=0.1)
    cbar.set_label('Contact Force [N]')
    ax3d.set_xlabel('X [m]')
    ax3d.set_ylabel('Y [m]')
    ax3d.set_zlabel('Z [m]')
    ax3d.set_title('3D Teleoperation Trajectory & Contact Hotspots', fontweight='bold')
    ax3d.legend(loc='upper left', fontsize=8)

    ax_err = fig.add_subplot(1, 2, 2)
    ax_err.plot(t, err_3d * 1000.0, color='#1f77b4', lw=1.8, label='3D Tracking Error ||x_d - x|| [mm]')
    ax_err.set_xlabel('Time [s]')
    ax_err.set_ylabel('Tracking Error [mm]', color='#1f77b4')
    ax_err.tick_params(axis='y', labelcolor='#1f77b4')
    ax_err_r = ax_err.twinx()
    ax_err_r.plot(t, ft_mag, color='#d62728', lw=1.5, alpha=0.8, label='Wrist Contact Force [N]')
    ax_err_r.set_ylabel('Wrist Contact Force [N]', color='#d62728')
    ax_err_r.tick_params(axis='y', labelcolor='#d62728')
    ax_err.set_title('Impedance Compliance: Error Grows During Contact', fontweight='bold')
    fig.tight_layout()
    p4 = os.path.join(out_dir, '4_3d_trajectory_and_error.png')
    fig.savefig(p4, dpi=220)
    plt.close(fig)

    print('\n=== Presentation Plots Generated ===')
    for p in [p1, p2, p3, p4]:
        if p:
            print(f'  -> {p}')


def run_recorder(out_dir: str):
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
    from geometry_msgs.msg import Point, Vector3, WrenchStamped
    from std_msgs.msg import Float64MultiArray, Int32

    os.makedirs(out_dir, exist_ok=True)
    main_csv = os.path.join(out_dir, 'teleop_log.csv')
    freq_csv = os.path.join(out_dir, 'topic_timestamps.csv')

    class TeleopRecorder(Node):
        def __init__(self):
            super().__init__('teleop_recorder')
            self.t0 = time.monotonic()

            self.ee = [0.0, 0.0, 0.0]
            self.tgt = [0.0, 0.0, 0.0]
            self.ff = [0.0, 0.0, 0.0]
            self.ft = [0.0, 0.0, 0.0]
            self.clutch = 0
            self.has_ee = False

            self.rows = []
            self.freq_events = []

            qos_fast = QoSProfile(
                reliability=ReliabilityPolicy.RELIABLE,
                history=HistoryPolicy.KEEP_LAST,
                depth=1,
            )

            self.create_subscription(Point, '/falcon1/position', self.cb_falcon, qos_fast)
            self.create_subscription(Int32, '/falcon1/buttons', self.cb_buttons, qos_fast)
            self.create_subscription(Vector3, '/falcon1/force_feedback', self.cb_ff, 10)
            self.create_subscription(Point, '/fr3/ee_position', self.cb_ee, 10)
            self.create_subscription(Point, '/fr3/ee_target', self.cb_tgt, 10)
            self.create_subscription(WrenchStamped, '/fr3/wrist_wrench', self.cb_ft, 10)
            self.create_subscription(Float64MultiArray, '/effort_controller/commands', self.cb_effort, 10)

            # Sample synchronized state row at 100 Hz for compact CSV + crisp plots
            self.create_timer(0.01, self.cb_log)
            self.get_logger().info(
                f'Recording started! Perform your demo (move, clutch, knock over the red block), '
                f'then press Ctrl+C to save CSV + plots in: {out_dir}'
            )

        def now_s(self):
            return time.monotonic() - self.t0

        def cb_falcon(self, _msg):
            self.freq_events.append(('falcon', self.now_s()))

        def cb_buttons(self, msg):
            self.clutch = 1 if (msg.data & 0x4) else 0

        def cb_ff(self, msg):
            self.ff = [msg.x, msg.y, msg.z]

        def cb_ee(self, msg):
            self.ee = [msg.x, msg.y, msg.z]
            self.has_ee = True

        def cb_tgt(self, msg):
            self.tgt = [msg.x, msg.y, msg.z]

        def cb_ft(self, msg):
            self.ft = [msg.wrench.force.x, msg.wrench.force.y, msg.wrench.force.z]
            self.freq_events.append(('wrist_ft', self.now_s()))

        def cb_effort(self, _msg):
            self.freq_events.append(('effort', self.now_s()))

        def cb_log(self):
            if not self.has_ee:
                return
            self.rows.append((
                self.now_s(),
                self.ee[0], self.ee[1], self.ee[2],
                self.tgt[0], self.tgt[1], self.tgt[2],
                self.ff[0], self.ff[1], self.ff[2],
                self.ft[0], self.ft[1], self.ft[2],
                self.clutch,
            ))

        def save(self):
            with open(main_csv, 'w', newline='') as f:
                w = csv.writer(f)
                w.writerow([
                    't', 'ee_x', 'ee_y', 'ee_z',
                    'tgt_x', 'tgt_y', 'tgt_z',
                    'ff_x', 'ff_y', 'ff_z',
                    'ft_x', 'ft_y', 'ft_z', 'clutch'
                ])
                w.writerows(self.rows)

            with open(freq_csv, 'w', newline='') as f:
                w = csv.writer(f)
                w.writerow(['topic', 't'])
                w.writerows(self.freq_events)

            self.get_logger().info(
                f'Saved {len(self.rows)} state rows and {len(self.freq_events)} frequency events.'
            )

    rclpy.init()
    node = TeleopRecorder()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.save()
        node.destroy_node()
        rclpy.shutdown()

    generate_plots(out_dir, main_csv, freq_csv)


def main():
    parser = argparse.ArgumentParser(description='Record and plot PPTI teleoperation runs.')
    parser.add_argument(
        '--out',
        default=os.path.expanduser('~/Desktop/teleop_plots'),
        help='Output directory for CSV logs and PNG plots (default: ~/Desktop/teleop_plots)',
    )
    parser.add_argument(
        '--plot-only',
        default=None,
        help='Path to an existing teleop_log.csv to re-generate plots without recording',
    )
    args, _unknown = parser.parse_known_args()

    if args.plot_only:
        csv_path = os.path.abspath(args.plot_only)
        out_dir = os.path.dirname(csv_path)
        freq_path = os.path.join(out_dir, 'topic_timestamps.csv')
        generate_plots(out_dir, csv_path, freq_path if os.path.exists(freq_path) else None)
    else:
        run_recorder(os.path.abspath(args.out))


if __name__ == '__main__':
    main()
