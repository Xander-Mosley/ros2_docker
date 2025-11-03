# Web Dev Flow

```mermaid
  graph LR;
      ROS2 --> Rosbridge;
      Rosbridge --> React;
```

## RosBridge
- Rosbridge allows us to port/communicate with other non-ROS programs via JSON, for this application we are using it to allow us to communicate to our React application to receive telemetry of our aircraft and send service commands to the system.

## React
The react/JS needs to have roslibjs installed, this allows the client machine to listen to ROS2 information without the need of installing ROS2 on the client side.


