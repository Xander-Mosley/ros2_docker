# Commands to do
- ssh into PI make sure on the same network as the TXMOD
- update ros_mpc/mpc_config to one of the following:
    - SET EVERYTHING TO FALSE
    - USE_DESIRED_OBSTACLES 
    - USE_RANDOM
- docker exec -it ros2_trajectory_docker-develop-1 bash


# Flight Test Operations 
### Flight Test 1 
- First flight test manual flight:
    - See if we can trigger the mechanism and hear the buzzer
- Second flight test utilizing trajectory
    - Get into pi
    - Set to EVERYTHING TO FALSE
- Third flight test utilizing trajectory
    - Get into pi
    - Set DESIRED_OBSTACLES to true
- Fourth flight test utilizing trajectory
    - Get into pi
    - Set USE_RANDOM to true

