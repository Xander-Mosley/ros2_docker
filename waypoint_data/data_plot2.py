#!/usr/bin/env python3
import pandas as pd
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.pyplot as plt

# ————————————————————————————————————————————————————————————

if __name__ == "__main__":
    # Configuration CHANGE THIS TO WHATEVER YOU WANT
    bag_file            = '/develop_ws/src/waypoint_manager/waypoint_manager/rosbag2_2025_04_28-19_07_19/rosbag2_2025_04_28-19_07_19_0.db3'
    topic_odom          = '/mavros/local_position/odom'
    # topic_pursuer       = '/pursuer/odometry'
    output_csv          = '/develop_ws/waypoint_data/synced_details.csv'
    
    # Read the CSV
    df = pd.read_csv(output_csv)
    
    df = df.astype(float)

    # Extract time and position
    time = df['timestamp'].to_numpy()
    x = df['x_odom'].to_numpy()
    y = df['y_odom'].to_numpy()
    z = df['z_odom'].to_numpy()
    # roll, pitch, yaw
    roll = df['roll_deg'].to_numpy()
    pitch = df['pitch_deg'].to_numpy()
    yaw = df['yaw_deg'].to_numpy()
    # airspeed
    airspeed = df['airspeed'].to_numpy()

    # Plot X, Y, Z over time
    fig, ax = plt.subplots(3, 1, figsize=(12, 8), sharex=True)

    ax[0].plot(time, x, label='X Position', color='blue')
    ax[0].set_ylabel('X (meters)')
    ax[0].legend()
    ax[0].grid()

    ax[1].plot(time, y, label='Y Position', color='green')
    ax[1].set_ylabel('Y (meters)')
    ax[1].legend()
    ax[1].grid()

    ax[2].plot(time, z, label='Z Position', color='red')
    ax[2].set_ylabel('Z (meters)')
    ax[2].set_xlabel('Time (seconds)')
    ax[2].legend()
    ax[2].grid()

    plt.suptitle('Drone Trajectory Over Time')
    plt.tight_layout()
    plt.show()