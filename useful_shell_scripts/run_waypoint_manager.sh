#!/bin/bash

SESSION="WaypointManagerSession"
# 1) Start a new tmux session (detached), killing any old one with the same name
tmux has-session -t $SESSION 2>/dev/null && tmux kill-session -t $SESSION
tmux new-session -d -s $SESSION

# 2) Split the window into two panes (horizontally):
tmux split-window -h -t $SESSION

# 3) Send commmands to each pane:
# Pane 1 (index 0): run the waypoint manager publisher
tmux send-keys -t $SESSION:0.0 'ros2 run waypoint_manager waypoints.py' C-m &&  

# Pane 2 (index 1): run waypoint manager subscriber
tmux send-keys -t $SESSION:0.1 'ros2 run waypoint_manager guidance_publisher.py' C-m

# 4) Select pane 2 so you can see its output by default
tmux select-pane -t $SESSION:0.1
# 5) Attach to the session
tmux attach -t $SESSION

