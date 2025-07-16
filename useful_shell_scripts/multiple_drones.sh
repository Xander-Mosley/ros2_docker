#!/usr/bin/env bash
#
# run_plane.sh: Launch ArduPlane SITL and broadcast telemetry to a single GCS.
#
# Usage: ./run_plane.sh [instance] [sysid] [gcs_ip] [gcs_base_port]
#   instance      SITL instance number (default: 0)
#   sysid         MAVLink system ID        (default: 1)
#   gcs_ip        Ground station IP        (default: 192.168.1.107)
#   gcs_base_port Base port for telemetry  (default: 14551)
#
# Each instance will then use ports:
#   gcs_base_port + instance*2
#   gcs_base_port + instance*2 + 1

INSTANCE=${1:-0}
SYSID=${2:-1}
GCS_IP=${3:-192.168.1.107}
GCS_BASE_PORT=${4:-14551}

# home location (Richter's Airfield)
latitude=38.69625
longitude=-94.2581944
altitude=0
heading_degree=180
LOCAL_BASE_PORT=${5:-14550}

# compute the two ports for this instance
PORT1=$(( GCS_BASE_PORT + INSTANCE*2 ))
PORT2=$(( PORT1 + 1 ))
LOCAL_PORT1=$(( LOCAL_BASE_PORT + INSTANCE*3 ))
LOCAL_PORT2=$(( LOCAL_BASE_PORT + INSTANCE*3 + 1 ))
LOCAL_PORT3=$(( LOCAL_BASE_PORT + INSTANCE*3 + 2 ))
LOCAL_PORT4=$(( LOCAL_BASE_PORT + INSTANCE*3 + 3 ))

# go to the ArduPlane directory
cd /home/justin/coding_projects/ros2_trajectory_docker/ardupilot/ArduPlane

# launch SITL
../Tools/autotest/sim_vehicle.py \
    -I $INSTANCE \
    --sysid $SYSID \
    -l${latitude},${longitude},${altitude},${heading_degree} \
    --map --console \
    --out $GCS_IP:$PORT1 \
    --out $GCS_IP:$PORT2 \
    --out 127.0.0.1:${LOCAL_PORT1} \
    --out 127.0.0.1:${LOCAL_PORT2} \
    --out 127.0.0.1:${LOCAL_PORT3} \
    --out 127.0.0.1:${LOCAL_PORT4}
