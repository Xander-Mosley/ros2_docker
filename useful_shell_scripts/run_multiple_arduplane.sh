#!/usr/bin/env bash
set -euo pipefail

SESSION="multi_sitl"

cd ../
cd /home/justin/ardupilot/ArduPlane # change this to the directory of your ardupilot stuff  

# Create a new tmux session, detached, with window name "sitl"
tmux new-session -d -s $SESSION -n sitl

# In pane 0, launch Instance 0
tmux send-keys -t ${SESSION}:0.0 \
  "sim_vehicle.py -v ArduCopter -f quad --instance 0 --sysid 1 \
    --out udp:127.0.0.1:14551 --out 127.0.0.1:4560" C-m

# Split pane 0 horizontally to create pane 1, then launch Instance 1 there
tmux split-window -h -t ${SESSION}:0
tmux send-keys -t ${SESSION}:0.1 \
  "sim_vehicle.py -v ArduCopter -f quad --instance 1 --sysid 2 \
    --out udp:127.0.0.1:14552 --out 127.0.0.1:4561" C-m

# Optional: select the left pane
tmux select-pane -t ${SESSION}:0.0

# Finally, attach to the session
tmux attach -t $SESSION