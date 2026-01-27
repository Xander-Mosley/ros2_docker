# 2D Plot of Roll, Pitch, Yaw
import pandas as pd
import matplotlib.pyplot as plt

def plot_attitudes(timestamp, roll_deg, roll_cmd, pitch_deg, pitch_cmd, yaw_deg, yaw_cmd):
    fig, axs = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    # Roll
    axs[0].plot(time, roll, label="Roll", color="steelblue")
    axs[0].plot(time, rollref, label="Roll Reference", linestyle="--", color="orange")
    axs[0].set_ylabel("Roll (deg)")
    axs[0].set_xlabel("Time (s)")
    axs[0].legend()
    axs[0].grid(True)

    # Pitch
    axs[1].plot(time, pitch, label="Pitch", color="steelblue")
    axs[1].plot(time, pitchref, label="Pitch Reference", linestyle="--", color="orange")
    axs[1].set_ylabel("Pitch (deg)")
    axs[1].set_xlabel("Time (s)")
    axs[1].legend()
    axs[1].grid(True)

    # # Yaw
    # axs[2].plot(time, yaw, label="Yaw", color="steelblue")
    # axs[2].plot(time, yawref, label="Yaw Reference", linestyle="--", color="orange")
    # axs[2].set_ylabel("Yaw (deg)")
    # axs[2].set_xlabel("Time (s)")
    # axs[2].legend()
    # axs[2].grid(True)
    return fig, axs

def plot_3D_trajectory(x, y, z):
    fig = plt.figure(figsize=(12, 8))
    ax = fig.add_subplot(111, projection="3d")
    ax.plot(x, y, z, color="steelblue", linewidth=0.8, label="Trajectory")
    ax.set_xlabel("X (meters)")
    ax.set_ylabel("Y (meters)")
    ax.set_zlabel("Z (meters)")
    ax.set_zlim(0, 500)
    ax.set_title("Engagement Attitude Tracking Performance")
    ax.legend()
    return fig, ax

# Load CSVs
traj = pd.read_csv("/develop_ws/bag_files/topic_data_files/trajectory_data.csv")
actual = pd.read_csv("/develop_ws/bag_files/topic_data_files/odometry_data.csv")

# Ensure numeric arrays for 3D plotting
x = actual["x"].astype(float).to_numpy()
y = actual["y"].astype(float).to_numpy()
z = actual["z"].astype(float).to_numpy()

# Merge by nearest timestamp
df = pd.merge_asof(
    actual.sort_values("timestamp"),
    traj.sort_values("timestamp"),
    on="timestamp",
    direction="nearest"
)

# Convert to numpy arrays (guarantees 1D match)
time = df["timestamp"].to_numpy()

roll    = df["roll_deg"].to_numpy()
rollref = -df["pitch_cmd"].to_numpy()

pitch    = df["pitch_deg"].to_numpy()
pitchref = df["roll_cmd"].to_numpy()

yaw    = df["yaw_deg"].to_numpy()
yawref = df["yaw_cmd"].to_numpy()

# Debug check (all should be same length)
print("Shapes:", time.shape, roll.shape, rollref.shape)

fig, ax = plot_attitudes(time, roll, rollref, pitch, pitchref, yaw, yawref)
plt.suptitle("Enagagement Attitude Tracking: Roll & Pitch")
plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig("plot.png")
fig, ax = plot_3D_trajectory(x, y, z)
plt.show()
