#!/bin/bash

# Assign the first argument to UDP_INPUT, default to 169.254.51.5:14551 if not provided
UDP_INPUT=${1:-169.254.192.56:14550}

# Assign the second argument to IP1, default to 192.168.253.143 if not provided
IP1=${2:-192.168.253.143}

# Assign the third argument to PORT1, default to 14550 if not provided
PORT1=${3:-14550}

# Assign the fourth argument to IP2, default to 127.0.0.1 if not provided
IP2=${4:-127.0.0.1}

# Assign the fifth argument to PORT2, default to 14550 if not provided
PORT2=${5:-14550}
PORT3=${6:-14551}
PORT4=${7:-14552}
PORT5=${8:-14553}
PORT6=${9:-14553}

# Echo the configuration for confirmation
echo "Starting MAVProxy with the following configuration:"
echo "UDP Input: $UDP_INPUT"
echo "Output 1: $IP1:$PORT1"
echo "Output 2: $IP2:$PORT2"
echo "Output 3: $IP2:$PORT3"
echo "Output 4: $IP2:$PORT4"
echo "Output 5: $IP2:$PORT5"
echo "Output 6: $IP2:$PORT6"

# Run MAVProxy with UDP input and multiple outputs
mavproxy.py \
    --master=udp:$UDP_INPUT \
    --map \
    --console \
    --out=udp:$IP1:$PORT1 \
    --out=udp:$IP2:$PORT2 \
    --out=udp:$IP2:$PORT3 \
    --out=udp:$IP2:$PORT4 \
    --out=udp:$IP2:$PORT5 \
    --out=udp:$IP2:$PORT6 \
    --out=udp:10.223.2.2:14550 \
    --out=udp:$IP2:14552 \
    --out=udp:10.223.0.2:14550 \
    --out=udp:10.223.0.1:14550
