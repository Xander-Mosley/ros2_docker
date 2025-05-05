#!/usr/bin/env python3
import sqlite3
from rosidl_runtime_py.utilities import get_message
from rclpy.serialization import deserialize_message
from drone_ros.quaternion_tools import get_euler_from_quaternion
import pandas as pd
import numpy as np

# ————————————————————————————————————————————————————————————
def connect(sqlite_file):
    conn = sqlite3.connect(sqlite_file)
    c = conn.cursor()
    return conn, c

def close(conn):
    conn.close()

def countRows(cursor, table_name, print_out=False):
    """ Returns the total number of rows in the database. """
    cursor.execute('SELECT COUNT(*) FROM {}'.format(table_name))
    count = cursor.fetchall()
    if print_out:
        print('\nTotal rows: {}'.format(count[0][0]))
    return count[0][0]

def getHeaders(cursor, table_name, print_out=False):
    """ Returns a list of tuples with column informations:
    (id, name, type, notnull, default_value, primary_key)
    """
    cursor.execute('PRAGMA TABLE_INFO({})'.format(table_name))
    info = cursor.fetchall()
    if print_out:
        print("\nColumn Info:\nID, Name, Type, NotNull, DefaultVal, PrimaryKey")
        for col in info:
            print(col)
    return info

def getAllElements(cursor, table_name, print_out=False):
    """ Returns all rows from a table as a list of tuples. """
    cursor.execute('SELECT * from({})'.format(table_name))
    records = cursor.fetchall()
    if print_out:
        print(f"\nAll elements in {table_name}:")
        for row in records:
            print(row)
    return records

def isTopic(cursor, topic_name, print_out=False):
    """ Returns the topic row (id, name, type, ...) if it exists, else []. """
    records = getAllElements(cursor, 'topics', print_out=False)
    topicFound = []
    for row in records:
        if row[1] == topic_name:
            topicFound = row
    if print_out:
        if topicFound:
            print(f"\nTopic '{topicFound[1]}' exists with id {topicFound[0]}\n")
        else:
            print(f"\nTopic '{topic_name}' could not be found.\n")
    return topicFound

def getAllMessagesInTopic(cursor, topic_name, print_out=False):
    """
    Returns two lists for a given topic:
      - timestamps: list of int nanoseconds
      - messages:   list of raw BLOB data
    """
    topicFound = isTopic(cursor, topic_name, print_out=False)
    if not topicFound:
        print(f"Topic '{topic_name}' not found.")
        return [], []

    records = getAllElements(cursor, 'messages', print_out=False)
    timestamps = []
    messages   = []
    for row in records:
        if row[1] == topicFound[0]:
            timestamps.append(row[2])
            messages.append(row[3])
    if print_out:
        print(f"\nThere are {len(timestamps)} messages on '{topic_name}'")
    return timestamps, messages

def getAllTopicsNames(cursor, print_out=False):
    records = getAllElements(cursor, 'topics', print_out=False)
    names = [row[1] for row in records]
    if print_out:
        print("\nTopics names:", names)
    return names

def getAllMsgsTypes(cursor, print_out=False):
    records = getAllElements(cursor, 'topics', print_out=False)
    types = [row[2] for row in records]
    if print_out:
        print("\nMessage types:", types)
    return types

def getMsgType(cursor, topic_name, print_out=False):
    names = getAllTopicsNames(cursor, print_out=False)
    types = getAllMsgsTypes(cursor, print_out=False)
    msg_type = ""
    for i, n in enumerate(names):
        if n == topic_name:
            msg_type = types[i]
            break
    if print_out:
        print(f"\nMessage type for '{topic_name}' is {msg_type}")
    return msg_type

# ————————————————————————————————————————————————————————————
if __name__ == "__main__":

    # CHANGE THIS TO WHATEVER YOU WANT 
    bag_file            = '/develop_ws/rl_weights/rosbag2_2025_04_25-07_17_07/rosbag2_2025_04_25-07_17_07_0.db3'
    topic_odom          = '/mavros/local_position/odom'
    topic_pursuer       = '/pursuer/odometry'
    topic_pursuer_2       = '/pursuer_2/odometry'
    trajectory_topic    = '/trajectory'
    topic_policy        = '/policy'
    output_csv          = '/develop_ws/rl_weights/synced_details.csv'
    output_traj         =   '/develop_ws/rl_weights/synced_trajectory.csv'
    nano_seconds        = 1e9
    tolerance_seconds   = 0.02   # max allowed sync gap

    # 1) Open DB & build type map ADD ALL YOUR TOPICS HERE
    conn, cursor       = connect(bag_file)
    topic_names        = getAllTopicsNames(cursor, print_out=True)
    topic_types        = getAllMsgsTypes(cursor, print_out=False)
    type_map           = {topic_names[i]: topic_types[i] for i in range(len(topic_names))}

    # 2) Read raw odom messages
    t_odom, raw_odom   = getAllMessagesInTopic(cursor, topic_odom, print_out=True)
    msg_type_odom      = get_message(type_map[topic_odom])

    # 3) Read raw pursuer messages
    t_purs, raw_purs   = getAllMessagesInTopic(cursor, topic_pursuer, print_out=True)
    msg_type_purs      = get_message(type_map[topic_pursuer])
    
    t_purs_2, raw_purs_2   = getAllMessagesInTopic(cursor, topic_pursuer_2, print_out=True)
    msg_type_purs_2      = get_message(type_map[topic_pursuer_2])
    
    t_policy, raw_policy   = getAllMessagesInTopic(cursor, topic_policy, print_out=True)
    msg_type_policy      = get_message(type_map[topic_policy])
    
    
    # 4) Deserialize & build DataFrames with common origin
    if not t_odom or not t_purs:
        raise RuntimeError("One of the topics has no messages.")
    
    # Read the trajectory topic
    t_traj, raw_traj   = getAllMessagesInTopic(cursor, trajectory_topic, print_out=True)
    msg_type_traj      = get_message(type_map[trajectory_topic])

    origin = t_odom[0]
    odom_rows = []
    for ts, blob in zip(t_odom, raw_odom):
        rel_t = (ts - origin) / nano_seconds
        msg   = deserialize_message(blob, msg_type_odom)
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        z = msg.pose.pose.position.z
        qx = msg.pose.pose.orientation.x
        qy = msg.pose.pose.orientation.y
        qz = msg.pose.pose.orientation.z
        qw = msg.pose.pose.orientation.w
        r, p, yaw = get_euler_from_quaternion(qx, qy, qz, qw)  # Convert quaternion to Euler angles
        roll_deg = np.rad2deg(r)
        pitch_deg = np.rad2deg(p)
        yaw_deg = np.rad2deg(yaw)
        vx = msg.twist.twist.linear.x
        vy = msg.twist.twist.linear.y
        vz = msg.twist.twist.linear.z
        
        v_magnitude = np.sqrt(vx**2 + vy**2 + vz**2)
        
        # Convert quaternion to Euler angles    
        odom_rows.append({'timestamp': rel_t, 'x_odom': x, 'y_odom': y, 'z_odom': z,
                          'roll_deg': roll_deg, 'pitch_deg': pitch_deg, 'yaw_deg': yaw_deg,
                          "airspeed": v_magnitude})
    
    odom_df = pd.DataFrame(odom_rows)

    pursuer_rows = []
    for ts, blob in zip(t_purs, raw_purs):
        rel_t = (ts - origin) / nano_seconds
        msg   = deserialize_message(blob, msg_type_purs)
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        z = msg.pose.pose.position.z
        pursuer_rows.append({'timestamp': rel_t, 'x_purs': x, 'y_purs': y, 'z_purs': z})
    pursuer_df = pd.DataFrame(pursuer_rows)

    pursuer_rows_2 = []
    for ts, blob in zip(t_purs_2, raw_purs_2):
        rel_t = (ts - origin) / nano_seconds
        msg   = deserialize_message(blob, msg_type_purs_2)
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        z = msg.pose.pose.position.z
        pursuer_rows_2.append({'timestamp': rel_t, 'x_purs_2': x, 'y_purs_2': y, 'z_purs_2': z})
    pursuer_df_2 = pd.DataFrame(pursuer_rows_2)
    # join the two pursuer dataframes
    pursuer_df = pd.merge_asof(
        pursuer_df,
        pursuer_df_2,
        on='timestamp',
        direction='nearest',
        tolerance=tolerance_seconds
    )
    
    # # record the command trajectory
    # trajectory_rows = []
    # for t_traj, blob in zip(t_traj, raw_traj):
    #     rel_t = (t_traj - origin) / nano_seconds
    #     msg   = deserialize_message(blob, msg_type_traj)
    #     idx = msg.idx
    #     # x = msg.x[idx]
    #     # y = msg.y[idx]
    #     z = msg.z[idx]
    #     roll_cmd = np.rad2deg(msg.roll[idx])
    #     pitch_cmd = -np.rad2deg(msg.pitch[idx])
    #     yaw_cmd = np.rad2deg(msg.yaw[idx])
    #     dz_cmd = msg.z[idx]

    #     trajectory_rows.append({'timestamp': rel_t, 'z_cmd': z,
    #                             'roll_cmd': roll_cmd, 'pitch_cmd': pitch_cmd,
    #                             'yaw_cmd': yaw_cmd, 'dz_cmd': dz_cmd})

    # trajectory_df = pd.DataFrame(trajectory_rows)
    
    policy_trajectory_rows = []
    for t_policy, blob in zip(t_policy, raw_policy):
        rel_t = (t_policy - origin) / nano_seconds
        msg   = deserialize_message(blob, msg_type_policy)
        policy = msg.data
        
        policy_trajectory_rows.append({'timestamp': rel_t, 'policy': policy})
    
    policy_trajectory_df = pd.DataFrame(policy_trajectory_rows)
    # close DB
    close(conn)

    # save odom data to CSV
    odom_df.to_csv('/develop_ws/rl_weights/odom_data.csv', index=False)
    print(f"Saved odom data to /develop_ws/rl_weights/odom_data.csv")
    
    ## USE THIS TO SYNCH YOUR STUFF TO MAKE SURE IT REMOVES ANY GAPS
    # 5) Sync with pandas.merge_asof
    odom_df.sort_values('timestamp',  inplace=True)
    pursuer_df.sort_values('timestamp', inplace=True)
    policy_trajectory_df.sort_values('timestamp', inplace=True)
    #trajectory_df.sort_values('timestamp', inplace=True)
    
    synced = pd.merge_asof(
        odom_df,
        pursuer_df,
        on='timestamp',
        direction='nearest',
        tolerance=tolerance_seconds
    )
    
    synced.to_csv(output_csv, index=False)
    
    # synched_traj = pd.merge_asof(
    #     odom_df,
    #     trajectory_df,
    #     on='timestamp',
    #     direction='nearest',
    #     tolerance=tolerance_seconds
    # )

    synched_traj = pd.merge_asof(
        synced,
        policy_trajectory_df,
        on='timestamp',
        direction='nearest',
        tolerance=tolerance_seconds
    )

    synched_traj.to_csv(output_traj, index=False)
    # 6) Save to CSV
    
    # print(f"Synced data written to {output_csv}")

    # 7) Plot
    