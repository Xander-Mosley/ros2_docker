#!/bin/bash

SESSION="MavrosSession"

# 1) Start a new tmux session (detached), killing any old one with the same name
tmux has-session -t $SESSION 2>/dev/null && tmux kill-session -t $SESSION
tmux new-session -d -s $SESSION

# 2) Split the window into four panes:
#    - Split the original pane (0) horizontally into panes 0 & 1
tmux split-window -h -t $SESSION
#    - Split pane 0 vertically into panes 0 & 2
tmux split-window -v -t $SESSION:0.0
#    - Split pane 2 vertically into panes 2 & 3 (this is your pane 4)
tmux split-window -v -t $SESSION:0.2

# 3) Send commands to each pane:
# Pane 1 (index 0): run your router script
tmux send-keys -t $SESSION:0.0 './run_mavros_router.sh' C-m

# Pane 2 (index 1): launch mavros_node
tmux send-keys -t $SESSION:0.1 'ros2 run mavros mavros_node --ros-args --param fcu_url:=udp://:14552@127.0.0.1' C-m

# Pane 3 (index 2): run your Drone.py
tmux send-keys -t $SESSION:0.2 'ros2 launch uas_bringup sitl_stack.launch.py' C-m

# Pane 4 (index 3): set message intervals
# IMU streams
tmux send-keys -t $SESSION:0.3 \
  'ros2 service call /mavros/set_message_interval mavros_msgs/srv/MessageInterval "{message_id: 26, message_rate: 200.0}"' C-m
tmux send-keys -t $SESSION:0.3 \
  'ros2 service call /mavros/set_message_interval mavros_msgs/srv/MessageInterval "{message_id: 27, message_rate: 200.0}"' C-m
tmux send-keys -t $SESSION:0.3 \
  'ros2 service call /mavros/set_message_interval mavros_msgs/srv/MessageInterval "{message_id: 107, message_rate: 200.0}"' C-m
# RC-out (servo outputs)
tmux send-keys -t $SESSION:0.3 \
  'ros2 service call /mavros/set_message_interval mavros_msgs/srv/MessageInterval "{message_id: 36, message_rate: 200.0}"' C-m

# 4) Select pane 4 so you can see its output by default
tmux select-pane -t $SESSION:0.3
tmux send-keys -t $SESSION:0.3 'ros2 run uas_mission_input mission_request_cli   --mavlink udp:127.0.0.1:14551   --continuous   --save-json /develop_ws/latest_fc_mission.json' C-m

# 5) Attach to the session
tmux attach -t $SESSION
