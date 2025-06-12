#!/usr/bin/env python3
import pandas as pd
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.pyplot as plt


# ————————————————————————————————————————————————————————————
if __name__ == "__main__":

    # Configuration CHANGE THIS TO WHATEVER YOU WANT 
    bag_file            = '/develop_ws/rl_weights/rosbag2_2025_04_23-03_46_29/rosbag2_2025_04_23-03_46_29_0.db3'
    topic_odom          = '/mavros/local_position/odom'
    topic_pursuer       = '/pursuer/odometry'
    output_csv          = '/home/justin/coding_projects/ros2_trajectory_docker/rl_weights/synced_details.csv'
    traj_csv         = '/home/justin/coding_projects/ros2_trajectory_docker/rl_weights/synced_trajectory.csv'
    target_location = [-150, 150, 65]
    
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
    
    ax.scatter(synced['x_purs'][0], synced['y_purs'][0], synced['z_purs'][0], label='Pursuer Start', color='red')
    ax.plot(synced['x_purs'], synced['y_purs'], synced['z_purs'], label='Pursuer', color='red')
    
    ax.scatter(target_location[0], target_location[1], target_location[2], label='Target', color='green')

    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    
    ax.set_title('3D Plot of Odom and Pursuer Data')
    ax.legend()
    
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
    ax[2].plot(time, synched_traj['yaw_cmd'], label='Yaw Cmd', color='red')
    
    ax[3].plot(time, synched_traj['airspeed'], label='Airspeed Odom', color='blue')
    
    ax[4].plot(time, synched_traj['z_odom'], label='Z Odom', color='blue')
    ax[4].plot(time, synched_traj['z_cmd']+synched_traj['z_odom'], label='Z Cmd', color='red')
    
    ax[5].plot(time, synched_traj['policy'], label='Policy 0=Attack, 1=Avoid', color='blue')
    
    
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
    ax[1].plot(time, synched_traj['yaw_cmd'], label='Yaw Cmd', color='red')
    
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
    plt.tight_layout()
    plt.show()