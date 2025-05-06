#!/usr/bin/env python3
import pandas as pd
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.pyplot as plt
import datetime

now = datetime.datetime.now()
now_str = now.strftime("%Y-%m-%d %H:%M:%S")
# ————————————————————————————————————————————————————————————
if __name__ == "__main__":

    # Configuration CHANGE THIS TO WHATEVER YOU WANT 
    bag_file            = '/develop_ws/rosbag2_2025_05_06-22_22_32/rosbag2_2025_05_06-22_22_32_0.db3'
    topic_odom          = '/mavros/local_position/odom'
    #topic_pursuer       = '/pursuer/odometry'
    output_csv          = 'waypoint_data/synced_details.csv'
    #traj_csv         = '/home/justin/coding_projects/ros2_trajectory_docker/rl_weights/synced_trajectory.csv'
    target_location = [-150, 150, 65]
    
    # read csv file
    synced = pd.read_csv(output_csv)
    #synched_traj = pd.read_csv(traj_csv)
    time = synced['timestamp'].to_numpy()
    # 7) Plot
    # make a 3D plot of the odom and pursuer data
    fig1 = plt.figure()
    ax  = fig1.add_subplot(111, projection='3d')
    ax.scatter(synced['x_odom'][0], synced['y_odom'][0], synced['z_odom'][0], label='Odom Start', color='blue')
    ax.plot(synced['x_odom'].to_numpy(), synced['y_odom'].to_numpy(), synced['z_odom'].to_numpy(), label='Odom', color='blue')
    fig1.savefig(f"waypoint_data/3d_ploy{now_str}.png")
    
    #ax.scatter(synced['x_purs'][0], synced['y_purs'][0], synced['z_purs'][0], label='Pursuer Start', color='red')
    #ax.plot(synced['x_purs'], synced['y_purs'], synced['z_purs'], label='Pursuer', color='red')
    
    #ax.plot(synced['x_purs_2'], synced['y_purs_2'], synced['z_purs_2'], label='Pursuer 2', color='orange')
    
    #ax.scatter(target_location[0], target_location[1], target_location[2], label='Target', color='green')

    #ax.set_xlabel('X')
    #ax.set_ylabel('Y')
    #ax.set_zlabel('Z')
    
    #ax.set_title('3D Plot of Odom and Pursuer Data')
    #ax.legend()
    
    ## PLOT the trajectory
    # plot the roll pitch yaw airspeed
    fig2, ax = plt.subplots(6, 1, figsize=(10, 10))
    labels = ['Roll', 'Pitch', 'Yaw', 'Airspeed', 'Z', 'Policy']
    ax[0].plot(time, synced['roll_deg'].to_numpy(), label='Roll Odom', color='blue')
    
    # roll command
    ax[0].plot(time, synced['roll_cmd'].to_numpy(), label='Roll Cmd', color='red')

    ax[1].plot(time, synced['pitch_deg'].to_numpy(), label='Pitch Odom', color='blue')
    ax[1].plot(time, synced['pitch_cmd'].to_numpy(), label='Pitch Cmd', color='red')
    
    ax[2].plot(time, synced['yaw_deg'].to_numpy(), label='Yaw Odom', color='blue')
    ax[2].plot(time, synced['yaw_cmd'].to_numpy(), label='Yaw Cmd', color='red')
    
    ax[3].plot(time, synced['airspeed'].to_numpy(), label='Airspeed Odom', color='blue')
    
    #ax[4].plot(time, synced['z_odom'].to_numpy(), label='Z Odom', color='blue')
    #ax[4].plot(time, synced['z_cmd'].to_numpy()+synced['z_odom'].to_numpy(), label='Z Cmd', color='red')
    
    #ax[5].plot(time, synced['policy'], label='Policy 0=Attack, 1=Avoid', color='blue')
    
    
    for i, a in enumerate(ax):
        a.set_xlabel('Time')
        a.set_ylabel(labels[i])
        a.grid()
        a.legend()
    fig2.savefig(f"waypoint_data/trajectory_plot{now_str}.png")
    
    # plot the lateral controls
    fig3, ax = plt.subplots(2, 1, figsize=(10, 5))
    labels = ['Roll', 'Yaw']
    ax[0].plot(time, synced['roll_deg'].to_numpy(), label='Roll Odom', color='blue')
    ax[0].plot(time, synced['roll_cmd'].to_numpy(), label='Roll Cmd', color='red')
    ax[1].plot(time, synced['yaw_deg'].to_numpy(), label='Yaw Odom', color='blue')
    ax[1].plot(time, synced['yaw_cmd'].to_numpy(), label='Yaw Cmd', color='red')
    
    for i , a in enumerate(ax):
        a.set_xlabel('Time')
        a.set_ylabel(labels[i])
        a.grid()
        a.legend()
    fig3.savefig(f"waypoint_data/lateral_controls{now_str}.png")
        
    fig4, ax = plt.subplots(3, 1, figsize=(10, 5))
    labels = ['Pitch', 'Z', 'Airspeed']
    ax[0].plot(time, synced['pitch_deg'].to_numpy(), label='Pitch Odom', color='blue')
    ax[0].plot(time, synced['pitch_cmd'].to_numpy(), label='Pitch Cmd', color='red')
    
    
    #ax[1].plot(time, synced['z_odom'].to_numpy(), label='Z Odom', color='blue')
    #ax[1].plot(time, synced['z_cmd'].to_numpy()+synced['z_odom'].to_numpy(), label='Z Cmd', color='red')
    
    ax[2].plot(time, synced ['airspeed'].to_numpy(), label='Airspeed Odom', color='blue')
    
    for i, a in enumerate(ax):
        a.set_xlabel('Time')
        a.set_ylabel(labels[i])
        a.grid()
        a.legend()
    fig4.savefig(f"waypoint_data/pitch_z_airspeed{now_str}.png")
    
    # Plot the euclidean distance between odom and each pursuer
    
    #distance_1 = ((synced['x_odom'] - synced['x_purs'])**2 + (synced['y_odom'] - synced['y_purs'])**2 + (synced['z_odom'] - synced['z_purs'])**2)**0.5
    #distance_2 = ((synced['x_odom'] - synced['x_purs_2'])**2 + (synced['y_odom'] - synced['y_purs_2'])**2 + (synced['z_odom'] - synced['z_purs_2'])**2)**0.5
    #distance_to_target = ((synced['x_odom'] - target_location[0])**2 + (synced['y_odom'] - target_location[1])**2 + (synced['z_odom'] - target_location[2])**2)**0.5
    
    #scale_factor: int = 100
    #fig, ax = plt.subplots(3, 1, figsize=(10, 5), sharex=True)
    #labels = ['Pursuer 1', 'Pursuer 2', 'Target']
    #policy = synched_traj['policy'] * scale_factor 
    #ax[0].plot(time, distance_1, label='Distance to Pursuer 1', color='blue')
    
    #ax[1].plot(time, distance_2, label='Distance to Pursuer 2', color='red')
    #ax[2].plot(time, distance_to_target, label='Distance to Target', color='green')
    #for i, a in enumerate(ax):
        #a.set_xlabel('Time')
        #a.plot(time, policy, label='Policy 0=attack, 1=avoid', color='black', linestyle='--')
        #a.set_ylabel(labels[i])
        #a.grid()
        #a.legend()
    
    
    plt.tight_layout()
    plt.show()