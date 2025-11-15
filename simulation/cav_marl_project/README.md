# CAV Multi-Agent RL with SUMO (MAPPO Template)

This project replicates the core implementation of a multi-agent deep reinforcement learning controller for Connected and Autonomous Vehicles (CAVs) in mixed traffic using SUMO + MAPPO.

- 1 Human-Driven Vehicle (HDV) using the Krauss model
- 5 Connected Autonomous Vehicles (CAVs) controlled by a MAPPO policy
- SUMO is used as the microscopic traffic simulator
- PyTorch is used for the MAPPO implementation
- Packet-loss in V2V is modeled via "last valid" observations

---

## 1. Folder Structure

```text
cav_marl_project/
  README.md
  requirements.txt
  src/
    __init__.py
    env_sumo_platoon.py
    mappo_agent.py
    train_mappo.py
  sumo/
    sumotest.sumo.cfg
    sumotest.net.xml
    sumotest.edg.xml
    sumotest.nod.xml
    sumotest.rou.xml
    sumotest.trips.xml
    sumotest.rout.xml
    sumotest.rout.alt.xml
    routes.rou.xml
```

---

## 2. Requirements

### 2.1 Install SUMO

#### Windows

1. Download SUMO:
   [https://sumo.dlr.de/docs/Downloads.php](https://sumo.dlr.de/docs/Downloads.php)

2. Install it (default path is usually `C:\Program Files (x86)\DLR\Sumo`).

3. Set environment variables:

* Add a new system variable:

  ```text
  Variable name: SUMO_HOME
  Variable value: C:\Program Files (x86)\DLR\Sumo
  ```

* Add to your PATH:

  ```text
  %SUMO_HOME%\bin
  %SUMO_HOME%\tools
  ```

#### Linux (Ubuntu)

```bash
sudo apt update
sudo apt install -y sumo sumo-tools sumo-doc
```

Add to `~/.bashrc`:

```bash
export SUMO_HOME=/usr/share/sumo
export PATH=$PATH:$SUMO_HOME/bin:$SUMO_HOME/tools
```

#### Check SUMO

```bash
sumo --version
```

If a version prints, SUMO is installed correctly.

---

### 2.2 Python Environment

Using conda (recommended):

```bash
conda create -n cav_marl python=3.10 -y
conda activate cav_marl
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 3. How to Run

From the project root:

```bash
cd cav_marl_project
python -m src.train_mappo
```

From the repository root you can now run the legacy wrapper as well:

```bash
python mappo_cav.py --episodes 10 --gui
```

You should see logs like:

```text
Episode 1/10 | total shared reward: -350.12
Episode 2/10 | total shared reward: -295.47
...
```

---

## 4. Run with SUMO GUI (optional)

If you want to visualize the vehicles:

* Open `src/env_sumo_platoon.py`
* Change:

```python
sumo_binary = "sumo"
```

to:

```python
sumo_binary = "sumo-gui"
```

Then run again:

```bash
python -m src.train_mappo
```

SUMO-GUI will open and you can see `vehx` (HDV) and `veh0`–`veh4` (CAVs).

Command-line options that apply to both entrypoints:

- `--gui`: switch between `sumo` and `sumo-gui`
- `--sumo-cfg`: choose a specific SUMO configuration file (relative/absolute)
- `--packet-loss`: override the packet loss rate used inside the environment

---

## 5. Files You Should Edit

* `env_sumo_platoon.py`

  * Packet-loss rate
  * Reward function
  * Episode length

* `mappo_agent.py`

  * Network sizes
  * PPO hyperparameters

* `train_mappo.py`

  * Number of episodes
  * Logging / model saving

---

## 6. Extending the Project

* Add baselines: PPO, DB-PPO, VB-PPO
* Add plots of:

  * average speed
  * headway
  * reward curves
* Save trajectories and visualize in Jupyter

This template is designed so you can integrate it easily with your existing SUMO network and extend it for experiments.

---

## 7. Intention vs. No-Intention SUMO Demos

Two standalone SUMO scripts inside `sumo/` highlight how intention sharing prevents collisions:

- `sumo/without_intention_collision.py`: spawns an obstacle, leader, and myopic follower. The follower only reacts to the leader and inevitably collides when the obstacle forces a sharp brake.
- `sumo/demo_intention_obstacle.py`: same layout, but the follower receives the leader's planned manoeuvre (turn-left & decelerate) and proactively changes lanes / brakes to avoid the crash.

Run them from the project root (requires SUMO binaries on PATH):

```cmd
python sumo\without_intention_collision.py --nogui
python sumo\demo_intention_obstacle.py --nogui
```

Omit `--nogui` to watch the manoeuvres inside SUMO-GUI.
