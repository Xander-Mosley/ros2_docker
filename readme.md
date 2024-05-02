# ROS2 Trajectory Docker
This repository provides a dockerfile to integrate ROS2 humble with a raspberry pi for trajectory generation utilizing MAVROS protocol, the solver packages utilizing IPOPT are already integrated into the build system for your convenience.

## Initial Install Docker
- First check if you are raspberry pi is a 64 arm architecture if it is follow this link to install docker https://docs.docker.com/engine/install/debian/
- Otherwise use this link https://docs.docker.com/engine/install/raspberry-pi-os/

## Setup
First off make the shell scripts inside the docker directory executable do this by doing the following command
```
cd docker
chmod +x *.sh
ls #you should see the shell scripts green
```
After you have made the shell scripts executablethe build the docker images with the the following command
```
docker compose build
```

## Basic Usage
To run a docker container run the developer container 

```
docker compose up develop
```

Once that is running run a separate container using:
```
docker exec -it ros2_trajectory_docker-develop-1 bash
```
## Extending Volumes from your host
In the **docker-compose.yaml** to extend volumes from your host directory add the folder extension underneath the **volumes**
```yaml
 # develop image containing the example source code.
  # develop image containing the example source code.
  develop:
    extends: base
    image: ros2_pi:develop
    build:
      context: .
      dockerfile: docker/Dockerfile
      target: develop
    # Interactive shell
    stdin_open: true
    tty: true
    # Networking and IPC for ROS 2
    network_mode: host
    ipc: host
    #port access from the container to the host
    ports:
    - "10000:10000"
    environment:
    - DISPLAY=${DISPLAY}
    - QT_X11_NO_MITSHM=1
    - NVIDIA_DRIVER_CAPABILITIES=all
    volumes:
    # - ./drone_ros:/develop_ws/src/drone_ros:rw
    # - ./mpc_ros:/develop_ws/src/mpc_ros:rw
    # - ./drone_interfaces:/develop_ws/src/drone_interfaces:rw
    # - ./unity_robotics_demo:/develop_ws/src/unity_robotics_demo:rw
    # - ./unity_robotics_demo_msgs:/develop_ws/src/unity_robotics_demo_msgs:rw
    command: sleep infinity
    logging:
      options:
        max-size: 50m # maximum size of log file before rotation
```

## Helpful Shell Scripts/Commands
### Cleaning Dangling Containers
If you ever notice that you have a lot of dangling Docker containers run the following shell command
```
./clean_docker_out.sh
```
This will prune and remove any containers that have <None> tag

### GUI with Docker
```
xhost +local:docker 
```

 
