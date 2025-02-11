# Things to improve on 
- Have conversion from lat/lon alt to local relative coordinate system to feed into MPC
    - So ie you can read waypoint commands -> convert to x,y,z target locations and then send to MPC
- Communication routing 
    - Right now I am using pymavutil and mavros together requires me to use mavros_node/router to broker out the information of the flight controller, would be nice to integrate it into one system
- Mathematical models:
    - Including wind in the code base would be a smart choice:
        - In the ros_mpc there is a file called Plane.py that defines a mathematical model of how a kinematic aircraft would move, you would update it to include some kind of wind information
        - Mapping/controlled velocity/airspeed is very hard and annoying right now the Drone.py does a linear mapping between throttle and velocity to avoid the TECS and L1 built in controller , can maybe do some SYSID modeling to map pitch and throttle to airspeed? This is going to be a big issue for the Tiguar since the simulation uses an X8 Skywalker 
- Code:
    - There is some optimization or uneccesary code that could be implemented
    - The obstacle avoidance works but could be improved upon the decisioin making for manuevering between right or left based on obstacle density is very greedy and based on v^2/r (that is with my current velocity how much leeway do I have to make a turn to avoid this upcoming obstacle?)
- ROS2 comms with GCS
    - Even though we have general information of the aircraft, we can't access the ROS2 topics or use any services of the flight controller and the MPC stuff
    - Either integrate information in to Ardupilot code base (which is a LOT of work and unmanageable)
    - Improve long distance communication between companion computer and ground computer-> Xbees? 

