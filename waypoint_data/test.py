from pymavlink import mavutil

# Connect to vehicle
master = mavutil.mavlink_connection('udp:127.0.0.1:14550')
master.wait_heartbeat()

# Request the SID_TYPE parameter
master.mav.param_request_read_send(
    master.target_system,
    master.target_component,
    b"SID_TYPE",   # parameter name
    -1             # param_index (-1 means use the name)
)

# Wait for the PARAM_VALUE message
msg = master.recv_match(type='PARAM_VALUE', blocking=True)
print(f"{msg.param_id} = {msg.param_value}")

# write the service
# Set SID_TYPE to 5
master.mav.param_set_send(
    master.target_system,
    master.target_component,
    b"SID_TYPE",
    5.0,   # must be float
    mavutil.mavlink.MAV_PARAM_TYPE_REAL32
)

# Confirm it changed
msg = master.recv_match(type='PARAM_VALUE', blocking=True)
print(f"Updated {msg.param_id} = {msg.param_value}")
