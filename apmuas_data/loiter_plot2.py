import pandas as pd
import matplotlib.pyplot as plt
import math
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import matplotlib
import seaborn as sns

#plt.switch_backend('Agg')  # Non-GUI backend for WSL2
# matplotlib.use('TkAgg')  # Alternative: 'Qt5Agg'

sns.set_palette("husl")

df = pd.read_csv("apmuas_data/output.csv")

timestamp = df['timestamp']

x = df['x_odom']
y = df['y_odom']
z = df['z_odom']

roll = df['roll_deg']
pitch = df['pitch_deg']
yaw = df['yaw_deg']
# vx = df['vx_hist']**2
# vy = df['vy_hist']**2
# vz = df['vz_hist']**2
airspeed = df['airspeed']

# tan_roll = np.rad2deg(roll)
# tan_pitch = np.rad2deg(pitch)
# tan_yaw = np.rad2deg(yaw)
# #print(tan_roll)
# vel_mag = np.sqrt(vx + vy + vz)

# Plotting x, y, z in 3D
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')

ax.scatter(x, y, z, label='Drone Path', color='blue')
ax.set_xlabel('X Position')
ax.set_ylabel('Y Position')
ax.set_zlabel('Z Position')
ax.set_title('3D Drone Trajectory')
ax.legend()

# fig, ax = plt.subplots(4, 1, figsize=(10, 10), sharex=True)
# ax[0].set_title("Data-Point v Roll (tan)")
# ax[0].set_xlabel("Data-Point") 
# ax[0].set_ylabel("Roll (tan)")
# ax[0].plot(tan_roll)

# ax[1].set_title("Data-Point v Pitch (tan)")
# ax[1].set_xlabel("Data-Point") 
# ax[1].set_ylabel("Pitch (tan)")
# ax[1].plot(tan_pitch)

# ax[2].set_title("Data-Point v Yaw (tan)")
# ax[2].set_xlabel("Data-Point") 
# ax[2].set_ylabel("Yaw (tan)")
# ax[2].plot(tan_yaw)

# ax[3].set_title("Data-Point v Velocity")
# ax[3].set_xlabel("Data-Point") 
# ax[3].set_ylabel("Velocity (m/s)")
# ax[3].plot(vel_mag)


plt.tight_layout()
plt.show()