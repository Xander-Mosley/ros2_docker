# Hardware Simulation Tutorial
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
- Run your docker container and do the following command to connect to mavros
