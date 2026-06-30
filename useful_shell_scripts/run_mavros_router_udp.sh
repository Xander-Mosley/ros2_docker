#!/usr/bin/env bash
set -euo pipefail

# Usage:
# ./run_mavlink_router_udp.sh \
#   [INPUT_BIND_IP] [INPUT_PORT] \
#   [GCS_IP] [GCS_PORT] \
#   [LOCAL_IP] [LOCAL_PORT_1] [LOCAL_PORT_2] \
#   [LOCAL_PORT_3] [LOCAL_PORT_4] [LOCAL_PORT_5]

# MAVLink UDP source that feeds this router.
# Your upstream sender must transmit MAVLink to <this-computer-ip>:INPUT_PORT.
INPUT_BIND_IP=${1:-0.0.0.0}
INPUT_PORT=${2:-14540}

# Remote GCS / ATAK endpoint
IP1=${3:-192.168.253.143}
PORT1=${4:-14550}

# Local companion-computer consumers
IP2=${5:-127.0.0.1}
PORT2=${6:-14550}  # GCS / local companion consumer
PORT3=${7:-14551}  # drone.py
PORT4=${8:-14552}  # MAVROS
PORT5=${9:-14553}
PORT6=${10:-14554}

# Other fixed network endpoints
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
echo "  Input listener: ${INPUT_BIND_IP}:${INPUT_PORT}"
echo "  Remote endpoint: ${IP1}:${PORT1}"
echo "  Local endpoints:"
echo "    ${IP2}:${PORT2}"
echo "    ${IP2}:${PORT3}"
echo "    ${IP2}:${PORT4}"
echo "    ${IP2}:${PORT5}"
echo "    ${IP2}:${PORT6}"
echo "  Fixed endpoints:"
echo "    ${IP3}:${PORT7}"
echo "    ${IP4}:${PORT8}"
echo "    ${IP5}:${PORT9}"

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