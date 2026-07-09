#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# ARDUPILOT_DIR="$SCRIPT_DIR/../ardupilot"
ARDUPILOT_DIR="/home/justin/ardupilot_plane463_dds"

latitude=38.8895
longitude=-94.7050
altitude=300
heading_degree=0

cd "$ARDUPILOT_DIR/ArduPlane"

../Tools/autotest/sim_vehicle.py \
  -v ArduPlane \
  -l "$latitude,$longitude,$altitude,$heading_degree" \
  --wipe \
  --console \
  --map \
  --enable-dds \
  --out 127.0.0.1:14551 \
  --out 127.0.0.1:14552 \
  --out 127.0.0.1:14553