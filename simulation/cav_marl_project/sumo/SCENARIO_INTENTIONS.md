# SUMO Intention-Sharing Scenarios

This note explains the two SUMO simulations in this folder so an AI (or any reader) can reconstruct the intent without digging into the source. Both scripts rely on the same small highway stretch (`e16`) from `sumotest.net.xml` and differ only in the follower policy.

## Files
- `without_intention_collision.py`: baseline myopic follower that rear-ends a stopped obstacle.
- `demo_intention_obstacle.py`: intention-aware follower that anticipates the leader's maneuver and avoids the crash.

## Shared Setup
- **Simulation constants**: `DELTA_T = 0.1 s`, `SIM_DURATION = 20 s`, nominal cruise speed `CRUISE_SPEED ≈ 20–22 m/s`.
- **Network**: single edge `e16` with two lanes (`e16_0`, `e16_1`).
- **Actors**: obstacle (`obst`), leader (`leader`), follower (`follower`), all using a copied vehicle type `cav_car`.
- **Route**: `r_main`, a single edge route over `e16`.
- **Initial placement**: obstacle ahead (≈220–235 m), leader mid-lane (≈160–170 m), follower behind (≈100–110 m) on lane 0.
- **Manual control**: speeds and lane changes are commanded each tick by the Python logic (`setSpeedMode(vid, 0)`).

## Baseline Scenario (`without_intention_collision.py`)
Purpose: show how a myopic follower collides when it only reacts to the current leader gap.

1. **Obstacle** stays stopped (`0 m/s`).
2. **Leader** behavior:
   - `gap_LO < 18 m`: attempts to merge left and brakes hard (`a = -4 m/s²`).
   - `18 m ≤ gap_LO < 45 m`: straight deceleration (`a = -1.5`).
   - `gap_LO ≥ 45 m`: cruises with slight acceleration.
3. **Follower** behavior:
   - Relies solely on leader-follower gap `gap_LF` and current leader speed.
   - Applies simple piecewise accelerations (mild brake if `gap_LF < 8 m`, mild accel otherwise).
   - Because it has no foresight, it keeps accelerating into the slow leader and eventually rear-ends either the leader or obstacle.
4. **Outcome**: running the script logs the gap values each second and shows `*** Collision detected at t=...` once SUMO flags contact.

## Intention-Aware Scenario (`demo_intention_obstacle.py`)
Purpose: show how encoding the leader's intention tuple `(role_d, c_steer, c_accel)` allows the follower to act proactively.

1. **Obstacle** remains stopped as before.
2. **Leader controller** computes gap `gap_LO` and emits an intention:
   - `gap_LO ≥ 40 m`: `"Straight & Cruise"`, no action.
   - `20 m ≤ gap_LO < 40 m`: `"Straight & Decelerate"`, moderate braking (`a = -1.5 * c_accel`).
   - `gap_LO < 20 m`: `"Turn Left & Decelerate"`, aggressive brake and lane-change command; coefficients `c_steer = c_accel = 0.9` summarize urgency.
   - `gap_LO < -5 m` (leader passed obstacle on lane 1): `"Merge Back & Cruise"`, gentle acceleration and lane change back to lane 0.
3. **Follower controller** consumes:
   - Current time `t`, gaps `gap_LF` and `gap_FO`, leader intention `(role_d, c_steer, c_accel)`, and leader speed.
   - When `proactive` flag triggers (`0.5 s ≤ t < 4 s`, leader role indicates decel/turn, `c_accel > 0.5`): follower pre-emptively changes to lane 1, brakes strongly to open space, and only accelerates once both front gaps exceed ≈40 m.
   - Otherwise it falls back to defensive heuristics based on instantaneous gaps.
4. **Outcome**: follower never collides, logs show sustained safe gaps, and the script warns if vehicles leave the network.

## Running the Scenarios
Both scripts accept `--nogui` to disable the SUMO UI; omit it to watch the maneuver.

```cmd
cd sumo
python without_intention_collision.py --nogui
python demo_intention_obstacle.py --nogui
```

## How to Extend
- **Add sensors**: expose more leader signals (yaw rate, blinker) and feed them into the follower policy.
- **Plug into RL**: replace `follower_intention_controller` with a policy loaded from `src/mappo_agent.py` while keeping the same observation dictionary.
- **Parameter sweeps**: vary `DELTA_T`, initial gaps, or follower braking authority to benchmark robustness.
