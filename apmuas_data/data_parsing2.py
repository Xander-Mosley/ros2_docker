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
    bag_file            = '/develop_ws/apmuas_data/rosbag2_2025_05_09-17_40_13/rosbag2_2025_05_09-17_40_13_0.db3'
    topic_odom          = '/mavros/local_position/odom'
    topic_global        = '/mavros/global_position/global'
    # trajectory_topic    = '/trajectory'
    waypoints           = '/mavros/mission/waypoints'
    output_csv          = '/develop_ws/apmuas_data/output.csv'
    global_data_csv     = '/develop_ws/apmuas_data/global_data.csv'
    output_traj         =   '/develop_ws/apmuas_data/synced_trajectory.csv'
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

    
    # 4) Deserialize & build DataFrames with common origin

    
    # Read the trajectory topic
    # t_traj, raw_traj   = getAllMessagesInTopic(cursor, trajectory_topic, print_out=True)
    # msg_type_traj      = get_message(type_map[trajectory_topic])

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


    t_global, raw_global = getAllMessagesInTopic(cursor, topic_global, print_out=True)
    msg_type_global = get_message(type_map[topic_global])

    global_rows = []
    for ts, blob in zip(t_global, raw_global):
        rel_t = (ts - origin) / nano_seconds
        msg = deserialize_message(blob, msg_type_global)
        
        lat = msg.latitude
        lon = msg.longitude
        alt = msg.altitude
        eph = msg.eph if hasattr(msg, 'eph') else None
        epv = msg.epv if hasattr(msg, 'epv') else None

        global_rows.append({'timestamp': rel_t, 'latitude': lat, 'longitude': lon,
                            'altitude': alt, 'eph': eph, 'epv': epv})

    global_df = pd.DataFrame(global_rows)


    

    # # record the command trajectory
    # trajectory_rows = []
    # for t_traj, blob in zip(t_traj, raw_traj):
    #     rel_t = (t_traj - origin) / nano_seconds
    #     msg   = deserialize_message(blob, msg_type_traj)
    #     idx = msg.idx
    #     # x = msg.x[idx]
    #     # y = msg.y[idx]
    #     # z = msg.z[idx]
    #     roll_cmd = np.rad2deg(msg.roll[idx])
    #     pitch_cmd = -np.rad2deg(msg.pitch[idx])
    #     yaw_cmd = np.rad2deg(msg.yaw[idx])
    #     # dz_cmd = msg.z[idx]

    #     trajectory_rows.append({'timestamp': rel_t,
    #                             'roll_cmd': roll_cmd, 'pitch_cmd': pitch_cmd,
    #                             'yaw_cmd': yaw_cmd})

    # trajectory_df = pd.DataFrame(trajectory_rows)
    

 

    # save odom data to CSV
    odom_df.to_csv(output_csv, index=False)
    global_df.to_csv(global_data_csv, index=False)

    
    ## USE THIS TO SYNCH YOUR STUFF TO MAKE SURE IT REMOVES ANY GAPS
    # 5) Sync with pandas.merge_asof
    odom_df.sort_values('timestamp',  inplace=True)
    global_df.sort_values('timestamp', inplace=True)

   
    # Get waypoints messages
    t_waypoints, raw_waypoints = getAllMessagesInTopic(cursor, waypoints, print_out=True)

    # Get message type
    msg_type_waypoints = get_message(type_map[waypoints])

    # Print the first waypoint message (assuming it's a list of waypoints in one message)
    if raw_waypoints:
        msg = deserialize_message(raw_waypoints[0], msg_type_waypoints)

        # Most likely it's a list in msg.waypoints (depending on message type, typically mavros_msgs/msg/WaypointList)
        if hasattr(msg, 'waypoints'):
            for i, wp in enumerate(msg.waypoints):
                print(f"Waypoint {i}:")
                print(f"  Frame: {wp.frame}")
                print(f"  Command: {wp.command}")
                print(f"  Latitude: {wp.x_lat}")
                print(f"  Longitude: {wp.y_long}")
                print(f"  Altitude: {wp.z_alt}")
                print(f"  Autocontinue: {wp.autocontinue}")
        else:
            print("No 'waypoints' field in message.")
    else:
        print("No messages found on waypoint topic.")

    # trajectory_df.sort_values('timestamp', inplace=True)

    
    # synched_traj = pd.merge_asof(
    #     odom_df,
    #     trajectory_df,
    #     on='timestamp',
    #     direction='nearest',
    #     tolerance=tolerance_seconds
    # )



    # synched_traj.to_csv(output_traj, index=False)
    # # 6) Save to CSV
    
    # print(f"Synced data written to {output_csv}")

    # 7) Plot
    

    # close DB
    close(conn)