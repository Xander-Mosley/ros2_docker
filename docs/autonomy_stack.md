# How it Works
```text
Mission manager
  Stores active mission.
  Watches flight mode.
  Derives READY / EXECUTING / PAUSED.

Planner
  Generates trajectory whenever mission is valid.
  Does not care whether vehicle is currently in GUIDED.

Guidance
  Publishes commands only while:
    - active mission exists
    - vehicle is in GUIDED
    - trajectory/state are fresh

Safety supervisor
  Evaluates constraints.
  If unsafe, requests HOLD / RTL / LAND.
  Does not need to block “enable autonomy.”

Gateway
  Sends only while:
    - vehicle mode is GUIDED
    - command is fresh
    - safety has not issued an inhibit/action
    - explicit output-enable interlock is true
```+