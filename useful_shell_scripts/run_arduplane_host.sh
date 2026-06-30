#!/bin/bash
## This shell script runs the arduplane simulation on the host machine.
# The output from the sitl must be set to match the ip address of your raspberry pi/co-comptuer and the port number 14551

# Set home location
# Richter's Airfield
# latitude=38.6962
# longitude=-94.2581944
altitude=0
heading_degree=250

latitude=13.43744695
longitude=144.64058949

cd ../
cd /home/justin/coding_projects/ros2_trajectory_docker/ardupilot/ArduPlane # change this to the directory of your ardupilot stuff  
../Tools/autotest/sim_vehicle.py -l$latitude,$longitude,$altitude,$heading_degree --map --console --out 127.0.0.1:14551 --out 127.0.0.1:14552 --out 127.0.0.1:14553 --out 192.168.1.107:14551 --out 192.168.1.107:14552 #These ports will be snowflake stuff 
