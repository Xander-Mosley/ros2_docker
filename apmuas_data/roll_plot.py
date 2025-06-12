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

# Truncate data to only use timestamps after 400

# Extract filtered data
timestamp = df['timestamp']

roll = df['roll_deg']
pitch = df['pitch_deg']
yaw = df['yaw_deg']


# tan_roll = np.rad2deg(roll)
# tan_pitch = np.rad2deg(pitch)
# tan_yaw = np.rad2deg(yaw)

# Plot Roll
plt.figure(figsize=(10, 4))
plt.plot(timestamp, roll, label='Roll (deg)', color='blue')
plt.title("Roll over Time")
plt.xlabel("Timestamp")
plt.ylabel("Roll (deg)")
plt.grid(True)
plt.tight_layout()
plt.show()

# Plot Pitch
plt.figure(figsize=(10, 4))
plt.plot(timestamp, pitch, label='Pitch (deg)', color='green')
plt.title("Pitch over Time")
plt.xlabel("Timestamp")
plt.ylabel("Pitch (deg)")
plt.grid(True)
plt.tight_layout()
plt.show()

# Plot Yaw
plt.figure(figsize=(10, 4))
plt.plot(timestamp, yaw, label='Yaw (deg)', color='red')
plt.title("Yaw over Time")
plt.xlabel("Timestamp")
plt.ylabel("Yaw (deg)")
plt.grid(True)
plt.tight_layout()
plt.show()


plt.tight_layout()
plt.show()