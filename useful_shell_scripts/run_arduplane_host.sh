#!/bin/bash
## This shell script runs the arduplane simulation on the host machine.
# The output from the sitl must be set to match the ip address of your raspberry pi/co-comptuer and the port number 14551
cd ../
cd coding_projects/optimization/ardupilot/ArduPlane # change this to the directory of your ardupilot stuff  
../Tools/autotest/sim_vehicle.py --map --console --out 192.168.1.101:14550 --out 192.168.1.101:14551 #These ports will be snowflake stuff 

