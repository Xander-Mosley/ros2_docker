#!/bin/bash

# Assign the first argument to UDP_INPUT, default to 169.254.51.5:14551 if not provided
UDP_INPUT=${1:-169.254.51.5:14551}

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
echo "Starting mavlink-routerd with the following configuration:"
echo "UDP Input: $UDP_INPUT"
echo "Endpoint 1: $IP1:$PORT1"
echo "Endpoint 2: $IP2:$PORT2"
echo "Endpoint 3: $IP2:$PORT3"
echo "Endpoint 4: $IP2:$PORT4"
echo "Endpoint 5: $IP2:$PORT5"
echo "Endpoint 6: $IP2:$PORT6"

# Run mavlink-routerd with UDP input
mavlink-routerd \
    -e $IP1:$PORT1 \
    -e $IP2:$PORT2 \
    -e $IP2:$PORT3 \
    -e $IP2:$PORT4 \
    -e $IP2:$PORT5 \
    -e $IP2:$PORT6 \
    -e 10.223.2.2:14550 \
    -e $IP2:14552 \
    -e 10.223.0.2:14550 \
    -e 10.223.0.1:14550 \
    $UDP_INPUT
