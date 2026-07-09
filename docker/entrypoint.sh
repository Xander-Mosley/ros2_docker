#!/usr/bin/env bash
set -e

echo "Sourcing ROS 2 Humble"
source /opt/ros/humble/setup.bash

# Source Micro-ROS Agent if installed
if [ -f /opt/micro_ros_agent_ws/install/setup.bash ]; then
  echo "Sourcing Micro-ROS Agent workspace"
  source /opt/micro_ros_agent_ws/install/setup.bash
fi

# Source base workspace if built
if [ -f /ros2_ws/install/setup.bash ]; then
  echo "Sourcing /ros2_ws workspace"
  source /ros2_ws/install/setup.bash
fi

# Source develop workspace if built
if [ -f /develop_ws/install/setup.bash ]; then
  echo "Sourcing /develop_ws workspace"
  source /develop_ws/install/setup.bash
fi

# Make interactive docker exec bash shells source the same workspaces.
# Avoid adding duplicate lines every time the container starts.
grep -qxF 'source /opt/ros/humble/setup.bash' /root/.bashrc || \
  echo 'source /opt/ros/humble/setup.bash' >> /root/.bashrc

grep -qxF 'if [ -f /opt/micro_ros_agent_ws/install/setup.bash ]; then source /opt/micro_ros_agent_ws/install/setup.bash; fi' /root/.bashrc || \
  echo 'if [ -f /opt/micro_ros_agent_ws/install/setup.bash ]; then source /opt/micro_ros_agent_ws/install/setup.bash; fi' >> /root/.bashrc

grep -qxF 'if [ -f /ros2_ws/install/setup.bash ]; then source /ros2_ws/install/setup.bash; fi' /root/.bashrc || \
  echo 'if [ -f /ros2_ws/install/setup.bash ]; then source /ros2_ws/install/setup.bash; fi' >> /root/.bashrc

grep -qxF 'if [ -f /develop_ws/install/setup.bash ]; then source /develop_ws/install/setup.bash; fi' /root/.bashrc || \
  echo 'if [ -f /develop_ws/install/setup.bash ]; then source /develop_ws/install/setup.bash; fi' >> /root/.bashrc

exec "$@"