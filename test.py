from pymavlink import mavutil
import time
# Set the IP address and port (typically 14550 for MAVLink)
IP_ADDRESS = '127.0.0.1'  # Replace with your UAV's IP
PORT = 14551
# Create connection string
connection_string = f'udp:{IP_ADDRESS}:{PORT}'

# Create MAVLink connection
try:
    print(f"Connecting to {connection_string}...")
    mav = mavutil.mavlink_connection(connection_string)

except Exception as e:
    print(f"Connection failed: {e}")
    exit()

# Wait for heartbeat with timeout (seconds)
heartbeat = mav.wait_heartbeat(timeout=5)

if heartbeat is not None:
    print(f"Heartbeat received from system (ID: {heartbeat.get_srcSystem()})")
else:
    print("No heartbeat received within timeout period")


# Get some information !
while True:
    try:
        print(mav.recv_match().to_dict())
    except:
        pass
    time.sleep(0.1)
