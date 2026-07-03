#!/usr/bin/env bash
set -euo pipefail

# Usage:
# ./run_mavlink_router_udp.sh \
#   [INPUT_BIND_IP] [INPUT_PORT] \
#   [IP1] [PORT1] \
#   [IP2] [PORT2] [PORT3] [PORT4] [PORT5] [PORT6]

# UDP MAVLink input.
# Upstream MAVLink sender should send to INPUT_BIND_IP:INPUT_PORT.
#
# Use 127.0.0.1 when the sender is on this same computer.
# Use 0.0.0.0 when another device on the network sends MAVLink here.
INPUT_BIND_IP=${1:-127.0.0.1}
INPUT_PORT=${2:-14560}

# Remote GCS / ATAK endpoint
IP1=${3:-192.168.253.143}
PORT1=${4:-14550}

# Local companion-computer endpoints
IP2=${5:-127.0.0.1}
PORT2=${6:-14550}   # Local GCS / companion consumer
PORT3=${7:-14551}   # drone.py
PORT4=${8:-14552}   # MAVROS
PORT5=${9:-14553}
PORT6=${10:-14554}

# Fixed network endpoints
IP3=${11:-10.223.2.2}
PORT7=${12:-14550}

IP4=${13:-10.223.0.2}
PORT8=${14:-14550}

IP5=${15:-10.223.0.1}
PORT9=${16:-14550}

if ! command -v mavlink-routerd >/dev/null 2>&1; then
    echo "ERROR: mavlink-routerd was not found in PATH."
    exit 1
fi

echo "Starting mavlink-routerd with UDP input:"
echo "UDP Input:  ${INPUT_BIND_IP}:${INPUT_PORT}"
echo "Endpoint 1: ${IP1}:${PORT1}"
echo "Endpoint 2: ${IP2}:${PORT2}"
echo "Endpoint 3: ${IP2}:${PORT3}"
echo "Endpoint 4: ${IP2}:${PORT4}"
echo "Endpoint 5: ${IP2}:${PORT5}"
echo "Endpoint 6: ${IP2}:${PORT6}"
echo "Endpoint 7: ${IP3}:${PORT7}"
echo "Endpoint 8: ${IP4}:${PORT8}"  
echo "Endpoint 9: ${IP5}:${PORT9}"

exec mavlink-routerd \
    -e "${IP1}:${PORT1}" \
    -e "${IP2}:${PORT2}" \
    -e "${IP2}:${PORT3}" \
    -e "${IP2}:${PORT4}" \
    -e "${IP2}:${PORT5}" \
    -e "${IP2}:${PORT6}" \
    -e "${IP3}:${PORT7}" \
    -e "${IP4}:${PORT8}" \
    -e "${IP5}:${PORT9}" \
    "${INPUT_BIND_IP}:${INPUT_PORT}"