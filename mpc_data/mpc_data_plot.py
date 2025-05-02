#!/usr/bin/env python3
import pandas as pd
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.pyplot as plt
import numpy as np

def plot_cylinder(ax, center, radius, height, resolution=50):
    x0, y0, z0 = center
    
    # Side surface
    theta = np.linspace(0, 2 * np.pi, resolution)
    z = np.linspace(z0, z0 + height, resolution)
    theta_grid, z_grid = np.meshgrid(theta, z)
    x_grid = x0 + radius * np.cos(theta_grid)
    y_grid = y0 + radius * np.sin(theta_grid)
    ax.plot_surface(x_grid, y_grid, z_grid, alpha=0.7)
    
    # Top and bottom caps
    r = np.linspace(0, radius, resolution)
    theta2, r2 = np.meshgrid(theta, r)
    x2 = x0 + r2 * np.cos(theta2)
    y2 = y0 + r2 * np.sin(theta2)
    z_bottom = np.full_like(x2, z0)
    z_top = np.full_like(x2, z0 + height)
    ax.plot_surface(x2, y2, z_bottom, alpha=0.3)
    ax.plot_surface(x2, y2, z_top, alpha=0.3)


# ————————————————————————————————————————————————————————————
if __name__ == "__main__":

    # Configuration CHANGE THIS TO WHATEVER YOU WANT 
    topic_odom          = '/mavros/local_position/odom'
    topic_pursuer       = '/pursuer/odometry'
    output_csv          = '/home/justin/coding_projects/ros2_trajectory_docker/mpc_data/synced_details.csv'
    traj_csv         = '/home/justin/coding_projects/ros2_trajectory_docker/mpc_data/synced_trajectory.csv'
    target_location = [-150, 50, 60]
    
    # read csv file
    synced = pd.read_csv(output_csv)
    synched_traj = pd.read_csv(traj_csv)
    time = synced['timestamp']
    # 7) Plot
    # make a 3D plot of the odom and pursuer data
    fig = plt.figure()
    ax  = fig.add_subplot(111, projection='3d')
    ax.scatter(synced['x_odom'][0], synced['y_odom'][0], synced['z_odom'][0], label='Odom Start', color='blue')
    ax.plot(synced['x_odom'], synced['y_odom'], synced['z_odom'], label='Odom', color='blue')
    ax.scatter(target_location[0], target_location[1], target_location[2], label='Target', color='green')
    plot_cylinder(ax, target_location, 5, 5)    
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    
    ax.set_title('3D Plot of Odom and Pursuer Data')
    ax.legend()
    
    # Plot 2D trajectory
    fig, ax = plt.subplots(1, 1, figsize=(10, 5))
    ax.plot(synced['x_odom'], synced['y_odom'], label='Odom', color='blue')
    ax.scatter(target_location[0], target_location[1], label='Target', color='green')    
    # plot radius
    circle = plt.Circle((target_location[0], target_location[1]), 5, color='red', fill=False)
    ax.add_artist(circle)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_title('2D Plot of Odom and Target Data')
    synched_traj['yaw_cmd'] = synched_traj['yaw_cmd'] - synched_traj['yaw_deg']
    
    
    ## PLOT the trajectory
    # plot the roll pitch yaw airspeed
    fig, ax = plt.subplots(6, 1, figsize=(10, 10))
    labels = ['Roll', 'Pitch', 'Yaw', 'Airspeed', 'Z', 'Policy']
    ax[0].plot(time, synched_traj['roll_deg'], label='Roll Odom', color='blue')
    # roll command
    ax[0].plot(time, synched_traj['roll_cmd'], label='Roll Cmd', color='red')

    ax[1].plot(time, synched_traj['pitch_deg'], label='Pitch Odom', color='blue')
    ax[1].plot(time, synched_traj['pitch_cmd'], label='Pitch Cmd', color='red')
    
    ax[2].plot(time, synched_traj['yaw_deg'], label='Yaw Odom', color='blue')
    ax[2].plot(time, -synched_traj['yaw_cmd'], label='Yaw Cmd', color='red')
    
    ax[3].plot(time, synched_traj['airspeed'], label='Airspeed Odom', color='blue')
    
    ax[4].plot(time, synched_traj['z_odom'], label='Z Odom', color='blue')
    ax[4].plot(time, synched_traj['z_cmd']+synched_traj['z_odom'], label='Z Cmd', color='red')
        
    for i, a in enumerate(ax):
        a.set_xlabel('Time')
        a.set_ylabel(labels[i])
        a.grid()
        a.legend()
        
    # plot the lateral controls
    fig, ax = plt.subplots(2, 1, figsize=(10, 5))
    labels = ['Roll', 'Yaw']
    ax[0].plot(time, synched_traj['roll_deg'], label='Roll Odom', color='blue')
    ax[0].plot(time, synched_traj['roll_cmd'], label='Roll Cmd', color='red')
    ax[1].plot(time, synched_traj['yaw_deg'], label='Yaw Odom', color='blue')
    ax[1].plot(time, -synched_traj['yaw_cmd'], label='Yaw Cmd', color='red')
    
    for i , a in enumerate(ax):
        a.set_xlabel('Time')
        a.set_ylabel(labels[i])
        a.grid()
        a.legend()
        
    fig, ax = plt.subplots(3, 1, figsize=(10, 5))
    labels = ['Pitch', 'Z', 'Airspeed']
    ax[0].plot(time, synched_traj['pitch_deg'], label='Pitch Odom', color='blue')
    ax[0].plot(time, synched_traj['pitch_cmd'], label='Pitch Cmd', color='red')
    
    
    ax[1].plot(time, synched_traj['z_odom'], label='Z Odom', color='blue')
    ax[1].plot(time, synched_traj['z_cmd']+synched_traj['z_odom'], label='Z Cmd', color='red')
    
    ax[2].plot(time, synched_traj['airspeed'], label='Airspeed Odom', color='blue')
    
    for i, a in enumerate(ax):
        a.set_xlabel('Time')
        a.set_ylabel(labels[i])
        a.grid()
        a.legend()
    
    # Plot the euclidean distance between odom and each pursuer
    plt.tight_layout()
    plt.show()