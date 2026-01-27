# This plotter plots LTC Controller Loiter around Ideal Radius
# Includes waypoints, ideal radius, and actual radius/trajectory

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Waypoint coordinates
waypoint_coordinate = [(-269.93648481, 91.80636533, 176)]
waypoint_x = waypoint_coordinate[0][0]
waypoint_y = waypoint_coordinate[0][1]

waypoint_coordinate2 = [(269.11978285, -94.97889575, 176)]
waypoint2_x = waypoint_coordinate2[0][0]
waypoint2_y = waypoint_coordinate2[0][1]


rx, ry = 200, 100  
theta = np.linspace(0, 2*np.pi, 200)
x_oval = waypoint_x + rx * np.cos(theta)
y_oval = waypoint_y + ry * np.sin(theta)


actual = pd.read_csv("/develop_ws/bag_files/topic_data_files/odometry_data.csv")

# Convert to 1D numpy arrays in case of multi-dimensional indexing - ?
x_data = np.array(actual['x']).flatten()
y_data = np.array(actual['y']).flatten()

plt.figure(figsize=(10, 10))


plt.plot(x_data, y_data, color='green', label='Trajectory')


plt.scatter(waypoint_x, waypoint_y, color='red', s=100, label="Waypoint 1")
plt.scatter(waypoint2_x, waypoint2_y, color='red', s=100, label="Waypoint 2")

# Plot dotted loiter orbit
plt.plot(x_oval, y_oval, 'b--', label="Loiter Orbit")

plt.xlim(0, 500)
plt.ylim(0, 200)

plt.xlabel("X Position (m)")
plt.ylabel("Y Position (m)")
plt.title("LTC Controller Loiter and Odometry Trajectory")
plt.legend()
plt.grid(True)
plt.axis('equal') 

plt.show()

# actual_radius = pd.read_csv("/develop_ws/bag_files/topic_data_files/odometry_data.csv")

# altitude_250 = 204.78801107224794
# ideal_radius_250 = 143.3941090877615

# altitude_300 = 245.74561328669753
# ideal_radius_300 = 172.07293090531383

# altitude_350 = 286.70321550114716
# ideal_radius_350 = 200.75175272286612




# # Save figure
# plt.savefig("plot.png") 
# plt.show()
