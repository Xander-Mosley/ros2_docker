# Adding New Missions
- In `uas_interfaces/msg/MissionRequest.msg` add another int for the type of missiong
```txt
uint8 SURVEY_AREA=8
```
- In `uas_mission_input/constants.py` add 
```txt
MISSION_TYPES = {
    ...
    "SURVEY_AREA": 8,
}
```
this allows our JSON messages to accept msg formats such as 
```JSON
{
  "mission_id": "survey-001",
  "mission_type": "SURVEY_AREA",
  "desired_airspeed_mps": 22.0,
  "waypoints": [
    { "latitude_deg": 13.43, "longitude_deg": 144.64, "altitude_m": 120.0 },
    { "latitude_deg": 13.44, "longitude_deg": 144.65, "altitude_m": 120.0 }
  ]
}
```
- Then in 'uas_mission_manager/constants.py` make a new class that slots this in 
```python
class MissionType(IntEnum):
    ...
    SURVEY_AREA = 8
```
and include this in `validation.py`
if mission_type == int(MissionType.SURVEY_AREA):
    if len(waypoints) < 3:
        reasons.append("SURVEY_AREA requires at least three boundary points")
    