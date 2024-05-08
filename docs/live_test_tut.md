# # Hardware Simulation Tutorial
- This document has instructions on how to set a hardware simulation with an embedded system and a host computer that runs Ardupilot SITL 
- Before you do that keep track of the ip address of your companion computer 

## On your Host Computer 
- In the useful_shell_scripts repo move the run_arduplane_host.sh script to your host computer that will be running the SITL
- Update the shell script and remap the out command with the ip address of your companion computer
- Once you have done that run the shell script

```
./run_arduplane_host.sh
```

## Companion Computer 
- Run your docker container by entering the following command

```
docker exec -it ros2_trajectory_docker-develop-1 bash 
```

Do the following command to connect to mavros, keep in mind this is the ip address of your companion computer for the fcu_url

```
cd useful_shell_scripts
./run_mavros_router.sh

ros2 run mavros mavros_node --ros-args --param fcu_url:=udp://:14550@192.168.135.143
```
- In another terminal use this command 
```
ros2 service call /mavros/set_message_interval mavros_msgs/srv/MessageInterval "{message_id: 32, message_rate: 50}"

ros2 service call /mavros/set_message_interval mavros_msgs/srv/MessageInterval "{message_id: 65, message_rate: 50}"

ros2 run drone_ros Drone.py
```
- In another terminal to run the Model Predictive Control Trajectory
```
ros2 run ros_mpc omni_traj.py
```
