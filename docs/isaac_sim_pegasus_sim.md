# Isaac Sim + Pegasus / isaac-uav + ArduPilot WSL2 Setup Notes

This guide documents the working setup for running the `isaac-uav` / Pegasus fixed-wing ArduPilot example on Windows with Isaac Sim, while running ArduPilot inside WSL2.

## Target Architecture

```text
Windows 11
├── Isaac Sim standalone 5.1.0
├── isaac-uav repo cloned on Windows
├── Pegasus / isaac-uav extension installed into Isaac Sim Python
└── Runs examples/12_ardupilot_fixedwing.py

WSL2 Ubuntu
├── ArduPilot source tree
├── ArduPlane SITL
└── Communicates with Isaac/Pegasus over UDP
```

## Important Paths Used

```powershell
Isaac Sim:
C:\isaac-sim-standalone-5.1.0-windows-x86_64

isaac-uav repo:
C:\Users\Justin\coding_projects\isaac-uav

PegasusSimulator repo, if using official Pegasus examples:
C:\Users\Justin\coding_projects\PegasusSimulator
```

For the fixed-wing example, use the `isaac-uav` repo, not the official `PegasusSimulator` repo.

---

# 1. Set Isaac Sim Environment Variable

Pegasus install needs `ISAACSIM_PATH`.

In PowerShell:

```powershell
$env:ISAACSIM_PATH = "C:\isaac-sim-standalone-5.1.0-windows-x86_64"
```

To make it permanent:

```powershell
setx ISAACSIM_PATH "C:\isaac-sim-standalone-5.1.0-windows-x86_64"
```

After using `setx`, close and reopen PowerShell.

---

# 2. Clone / Use the Correct Repo

For the fixed-wing ArduPilot example:

```powershell
cd C:\Users\Justin\coding_projects
git clone https://github.com/AhmedZeer/isaac-uav.git
cd isaac-uav
```

The fixed-wing example is:

```text
C:\Users\Justin\coding_projects\isaac-uav\examples\12_ardupilot_fixedwing.py
```

---

# 3. Link the App to Isaac Sim

From the `isaac-uav` repo root:

```powershell
cd C:\Users\Justin\coding_projects\isaac-uav
.\link_app.bat --path "C:\isaac-sim-standalone-5.1.0-windows-x86_64"
```

If auto-detection fails with `127.0.0.1:33480`, ignore it and use the explicit `--path` form above.

---

# 4. Install the Pegasus / isaac-uav Extension as an Editable Python Package

Go into the extension directory:

```powershell
cd C:\Users\Justin\coding_projects\isaac-uav\extensions
```

Install using Isaac Sim's built-in Python:

```powershell
$env:ISAACSIM_PATH = "C:\isaac-sim-standalone-5.1.0-windows-x86_64"

& "C:\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" -m pip install --editable .\pegasus.simulator
```

## If the wrong Pegasus package is installed

If you previously installed the official PegasusSimulator package and now want to use the `isaac-uav` fork, uninstall first:

```powershell
& "C:\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" -m pip uninstall -y pegasus-simulator pegasus_simulator
```

Then reinstall from `isaac-uav\extensions` as shown above.

---

# 5. Test the Fixed-Wing Import

Run this from PowerShell:

```powershell
& "C:\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" -c "from isaacsim import SimulationApp; app=SimulationApp({'headless': True}); from pegasus.simulator.logic.vehicles.fixedwing import FixedWing; print('fixedwing import works'); app.close()"
```

Expected good output:

```text
fixedwing import works
```

If this works, the `isaac-uav` fixed-wing module is installed correctly.

---

# 6. ROS2 Environment Variables

The example may print ROS2 bridge warnings. For ArduPilot-only work, ROS2 is not required unless the script explicitly uses `ROS2Backend`.

Still, set these before launching Isaac Sim if you want the bundled ROS2 bridge to initialize better:

```powershell
env:ROS_DISTRO = "humble"
env:RMW_IMPLEMENTATION = "rmw_fastrtps_cpp"
env:PATH = "$env:PATH;C:\isaac-sim-standalone-5.1.0-windows-x86_64\exts\isaacsim.ros2.bridge\humble\lib"
```

If logs show:

```text
Attempting to load system rclpy
Could not import system rclpy: No module named 'rclpy'
Attempting to load internal rclpy for ROS Distro: humble
rclpy loaded
```

that is acceptable.

---

# 7. Edit the Fixed-Wing Example for Windows + WSL2

Open:

```text
C:\Users\Justin\coding_projects\isaac-uav\examples\12_ardupilot_fixedwing.py
```

Find the ArduPilot config and use this style:

```python
ardupilot_config = ArduPilotMavlinkBackendConfig({
    "vehicle_id": 0,

    "connection_type": "udpin",
    "connection_ip": "0.0.0.0",
    "connection_baseport": 14550,

    "ardupilot_autolaunch": False,
    "ardupilot_dir": "",
    "ardupilot_vehicle_model": "plane",
    "ardupilot_vehicle": "ArduPlane",
})
```

Important changes:

```python
"ardupilot_autolaunch": False
```

because ArduPilot runs in WSL2 and should be started manually.

```python
"ardupilot_vehicle_model": "plane"
"ardupilot_vehicle": "ArduPlane"
```

because this is the fixed-wing example, not the `gazebo-iris` multirotor example.

---

# 8. Optional: Patch Pegasus to Listen on All Interfaces

If Pegasus needs to receive UDP from WSL2, avoid binding only to localhost.

Look for the ArduPilot plugin/backend bind address. If you find:

```python
self.fdm_address = '127.0.0.1'
```

change it to:

```python
self.fdm_address = '0.0.0.0'
```

This lets the Windows-side Isaac/Pegasus process listen for packets from WSL2.

---

# 9. Open Windows Firewall Ports

Run PowerShell as Administrator:

```powershell
New-NetFirewallRule `
  -DisplayName "Isaac UAV ArduPilot JSON UDP 9002" `
  -Direction Inbound `
  -Protocol UDP `
  -LocalPort 9002 `
  -Action Allow
```

```powershell
New-NetFirewallRule `
  -DisplayName "Isaac UAV MAVLink UDP 14550" `
  -Direction Inbound `
  -Protocol UDP `
  -LocalPort 14550 `
  -Action Allow
```

Useful ports:

```text
9002  = ArduPilot JSON/FDM physics link
14550 = MAVLink telemetry/control link
```

---

# 10. Install / Build ArduPilot in WSL2

Inside WSL2 Ubuntu:

```bash
cd ~
git clone https://github.com/ArduPilot/ardupilot.git
cd ~/ardupilot
git submodule update --init --recursive
```

Install prerequisites:

```bash
cd ~/ardupilot
Tools/environment_install/install-prereqs-ubuntu.sh -y
. ~/.profile
```

Build ArduPlane SITL:

```bash
cd ~/ardupilot
./waf configure --board sitl
./waf plane
```

Smoke test ArduPlane:

```bash
cd ~/ardupilot
sim_vehicle.py -v ArduPlane --console --map
```

Exit with `Ctrl+C` or type `quit` in MAVProxy.

---

# 11. Get the Windows Host IP from WSL2

Inside WSL2:

```bash
WIN_HOST_IP=$(cat /etc/resolv.conf | awk '/nameserver/ {print $2; exit}')
echo $WIN_HOST_IP
```

Example output:

```text
172.29.192.1
```

Use this IP when launching ArduPilot so it sends UDP traffic to Windows Isaac/Pegasus.

---

# 12. Normal Run Order

## Terminal 1: Windows PowerShell

Run Isaac/Pegasus first:

```powershell
cd C:\Users\Justin\coding_projects\isaac-uav

$env:ISAACSIM_PATH = "C:\isaac-sim-standalone-5.1.0-windows-x86_64"
$env:ROS_DISTRO = "humble"
$env:RMW_IMPLEMENTATION = "rmw_fastrtps_cpp"
$env:PATH = "$env:PATH;C:\isaac-sim-standalone-5.1.0-windows-x86_64\exts\isaacsim.ros2.bridge\humble\lib"

& "C:\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" .\examples\12_ardupilot_fixedwing.py
```

Leave this running.

## Terminal 2: WSL2 Ubuntu

Launch ArduPlane and point it at Windows:

```bash
cd ~/ardupilot

WIN_HOST_IP=$(cat /etc/resolv.conf | awk '/nameserver/ {print $2; exit}')
echo $WIN_HOST_IP

sim_vehicle.py -v ArduPlane \
  -f JSON:$WIN_HOST_IP \
  --console \
  --map \
  -I0 \
  --sysid 1 \
  --out udp:$WIN_HOST_IP:14550
```

If `-f JSON:$WIN_HOST_IP` does not work, try:

```bash
sim_vehicle.py -v ArduPlane \
  --model JSON:$WIN_HOST_IP \
  --console \
  --map \
  -I0 \
  --sysid 1 \
  --out udp:$WIN_HOST_IP:14550
```

---

# 13. Common Errors and Fixes

## Error: `ISAACSIM_PATH is not set`

Fix:

```powershell
$env:ISAACSIM_PATH = "C:\isaac-sim-standalone-5.1.0-windows-x86_64"
```

Then rerun pip install.

## Error: `ModuleNotFoundError: No module named 'pegasus'`

Install the extension as editable:

```powershell
cd C:\Users\Justin\coding_projects\isaac-uav\extensions
& "C:\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" -m pip install --editable .\pegasus.simulator
```

## Error: `No module named 'pegasus.simulator.logic.vehicles.fixedwing'`

You are likely using the official Pegasus package instead of the `isaac-uav` fork.

Fix:

```powershell
& "C:\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" -m pip uninstall -y pegasus-simulator pegasus_simulator

cd C:\Users\Justin\coding_projects\isaac-uav\extensions
& "C:\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" -m pip install --editable .\pegasus.simulator
```

## Error / Warning: ROS2 Bridge startup failed

For ArduPilot-only testing, this is usually not fatal.

Set these before running Isaac:

```powershell
$env:ROS_DISTRO = "humble"
$env:RMW_IMPLEMENTATION = "rmw_fastrtps_cpp"
$env:PATH = "$env:PATH;C:\isaac-sim-standalone-5.1.0-windows-x86_64\exts\isaacsim.ros2.bridge\humble\lib"
```

If the script imports or creates `ROS2Backend`, remove/comment that part unless you need ROS2.

## Isaac starts, prints `fixedwing import works`, then closes

That means you ran the import test command, not the actual example.

Run this instead:

```powershell
cd C:\Users\Justin\coding_projects\isaac-uav
& "C:\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat" .\examples\12_ardupilot_fixedwing.py
```

## Config shows wrong path like `/home/azeer/git/ardupilot`

That is from the repo author's machine. For Windows + WSL2, set:

```python
"ardupilot_autolaunch": False,
"ardupilot_dir": "",
```

Then manually launch ArduPilot from WSL2.

---

# 14. Notes for Official Pegasus Multi-Vehicle Example

If using official Pegasus instead of `isaac-uav`, use:

```text
C:\Users\Justin\coding_projects\PegasusSimulator\examples\11_ardupilot_multi_vehicle.py
```

That example is for multirotor Iris drones, not fixed-wing.

It usually uses:

```python
"ardupilot_vehicle_model": "gazebo-iris"
```

For WSL2, start with one drone and disable autolaunch:

```python
backend_config = ArduPilotMavlinkBackendConfig({
    "vehicle_id": vehicle_id,
    "connection_type": "udpin",
    "connection_ip": "0.0.0.0",
    "connection_baseport": 14550,
    "ardupilot_autolaunch": False,
    "ardupilot_dir": "",
    "ardupilot_vehicle_model": "gazebo-iris",
})
```

In WSL2, launch ArduCopter:

```bash
cd ~/ardupilot
WIN_HOST_IP=$(cat /etc/resolv.conf | awk '/nameserver/ {print $2; exit}')

sim_vehicle.py -v ArduCopter \
  -f gazebo-iris \
  --console \
  --map \
  -I0 \
  --sysid 1 \
  --out udp:$WIN_HOST_IP:14550
```

If ROS2 causes a crash in the multi-vehicle example, comment out:

```python
from pegasus.simulator.logic.backends.ros2_backend import ROS2Backend
```

and remove:

```python
ROS2Backend(vehicle_id)
```

from the backend list.

---

# 15. Quick Success Checklist

- [ ] Isaac Sim launches from `C:\isaac-sim-standalone-5.1.0-windows-x86_64\python.bat`
- [ ] `ISAACSIM_PATH` points to the Isaac Sim folder
- [ ] `isaac-uav` extension installed with `pip install --editable`
- [ ] `fixedwing import works` test passes
- [ ] `12_ardupilot_fixedwing.py` uses `ardupilot_autolaunch=False`
- [ ] `ardupilot_vehicle_model` is `plane`
- [ ] `ardupilot_vehicle` is `ArduPlane`
- [ ] Windows firewall allows UDP `9002` and `14550`
- [ ] ArduPilot is built in WSL2
- [ ] ArduPlane is launched from WSL2 with `JSON:$WIN_HOST_IP`
- [ ] Isaac/Pegasus starts before ArduPilot

