```python
class Service:
    def __init__(bla bla):
        self.interface = Interface()

class Interface:
    def __init__(bla, bla)
        something_that_knows_what_controller = self.__select_controller_private()
    
    def __select_controller_private() -> None:
        pass
    
    def get_commands() -> Any
        somethat_that_knows_what_controller.calculate_los() - 
        return somethat_that_knows_what_controller.calculate_los()

class LTCAdapter:
    def __init__(bla, bla)
        pass
    
    def calculate_los() -> Any
        return bla, bla

```
## Classes
- **Service (GuidanceAlgorithmService):**
In our situation, GuidanceAlgorithmService is the Client. It will depend on information given through the Client Interface (ControllerInterface), and will not interact with of the other underlying components.  

    **Waypoint Information**
    * keep_listening_for_mission_items
    * does_waypoints_exist
    * convert_waypoints_to_cartesian
    * mavros_state_callback
    * controller_state_machine
    * check_for_new_waypoints

- **ControllerInterface:**
In our situation, ControllerInterface is the Client Interface. It will define what the client expects. The client can work with any adapter that implements the interface. The Client Interface will allow us to add many adapters without changing the Client code. 
    
    **Data formatting, Current State, etc.**
    * current_state
    * target_state
    
- **LTCAdapter:**
In our situation, LTCAdapter will include all of the core LTC logic and will implement ControllerInterface, allowing us to easily slot it into the Client, GuidanceAlgorithmService.
    * calculate_line_of_sight
    * calculate_loiter_time
    * check_if_loiter_done (new) 