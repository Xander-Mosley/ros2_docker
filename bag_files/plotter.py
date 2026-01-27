import pandas as pd
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # registers 3D projection


def plot_3D_trajectory(x, y, z):
    fig = plt.figure()
    ax = fig.add_subplot(111, projection="3d")
    ax.plot(x, y, z, color="steelblue", linewidth=0.8, label="Trajectory")
    ax.set_xlabel("X (meters)")
    ax.set_ylabel("Y (meters)")
    ax.set_zlabel("Z (meters)")
    ax.set_title("Engagement Attitude Tracking Performance")
    ax.legend()
    return fig, ax
    
# Load odometry data
actual = pd.read_csv("/develop_ws/bag_files/topic_data_files/odometry_data.csv")

# Ensure numeric arrays for 3D plotting
x = actual["x"].astype(float).to_numpy()
y = actual["y"].astype(float).to_numpy()
z = actual["z"].astype(float).to_numpy()


# Create 3D figure
fig = plt.figure()
ax = fig.add_subplot(111, projection="3d")

# Plot trajectory: thin blue line
ax.plot(x, y, z, color="steelblue", linewidth=0.8, label="Trajectory")

# Label axes
ax.set_xlabel("X (meters)")
ax.set_ylabel("Y (meters)")
ax.set_zlabel("Z (meters)")
ax.set_title("Engagement Attitude Tracking Performance")
ax.legend()

# Save figure
plt.savefig("plot.png") 
plt.show()
