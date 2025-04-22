# Network set up
To be able to have different machines communicate with each other via ROS2 and Docker do the following

In your ~/.bashrc directory set the following environment variables where the machine_ip_address can be found via ipconfig
```
export ROS_DOMAIN_ID=0
export ROS_IP=<machine_ip_address>
```

# Mavrouter
- We're going to need to forward the USB port of the drone to an ip address to get information
- Need to forward it to Ip address as well

mavlink-routerd -e 127.0.0.1:14551 -e 127.0.0.1:14552 /dev/ttyACM0:115200