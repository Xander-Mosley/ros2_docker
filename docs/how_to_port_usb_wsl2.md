# Connect USB to WSL2 for hardware connection
- Download usbid-win by opening powershell as admin and enter the following command
```bash
winget install --interactive --exact dorssel.usbipd-win
```
- Connect pixhawk to laptop and then enter the following command to see the ports
```
usbipd list
```
- Find the Cube's BUSID for example 1-3 then share it by entering the following command
```
winget install --interactive --exact dorssel.usbipd-win
```
- Switch back to WSL2 and see if you see something like
```
- /dev/ttyACM0
- /dev/ttyACM1
```
