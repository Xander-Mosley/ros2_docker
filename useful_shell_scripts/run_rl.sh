#!/bin/bash

# Start a new tmux session and window
tmux new-session -d -s RLSession

# Split the window into four horizontal panes
tmux split-window -h
tmux split-window -v -t 0
tmux split-window -v -t 2

# Navigate and run the script in pane 1
tmux send-keys -t 0 'ros2 run rl_ros pursuer.py' C-m

# Run mavros_node in pane 2
tmux send-keys -t 1 'ros2 run rl_ros pursuer_2.py' C-m

# Run Drone.py in pane 3
tmux send-keys -t 2 'ros2 run rl_ros evader.py' C-m

# Select pane 4
tmux select-pane -t 3

# Attach to the tmux session
tmux attach-session -d -t RLSession
