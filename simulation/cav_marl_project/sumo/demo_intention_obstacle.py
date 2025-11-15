import os
import sys
import argparse

# ---------- SUMO / TraCI import ----------
try:
    import traci
except ImportError:
    if "SUMO_HOME" in os.environ:
        tools = os.path.join(os.environ["SUMO_HOME"], "tools")
        sys.path.append(tools)
        import traci  # type: ignore
    else:
        raise RuntimeError(
            "traci not found. Install SUMO and set the SUMO_HOME environment variable."
        )

# ---------- Scenario constants ----------
DELTA_T = 0.1  # simulation step [s]
SIM_DURATION = 20.0  # total time [s]
CRUISE_SPEED = 20.0  # ~72 km/h, nominal cruise

EDGE_ID = "e16"  # from your sumotest.net.xml
LANE0_ID = "e16_0"
LANE1_ID = "e16_1"

ROUTE_ID = "r_main"

OBSTACLE_ID = "obst"
LEADER_ID = "leader"
FOLLOWER_ID = "follower"
VEHICLE_TYPE_ID = "cav_car"


# ================================================================
#  SUMO startup
# ================================================================
def build_sumo_cmd(gui: bool) -> list:
    """Use local sumotest.net.xml and enable collision reporting."""
    sumo_binary = "sumo-gui" if gui else "sumo"

    script_dir = os.path.dirname(os.path.abspath(__file__))
    net_file = os.path.join(script_dir, "sumotest.net.xml")

    if not os.path.exists(net_file):
        raise FileNotFoundError(f"Cannot find net file: {net_file}")

    cmd = [
        sumo_binary,
        "-n",
        net_file,
        "--step-length",
        str(DELTA_T),
        "--no-step-log",
        "true",
        "--time-to-teleport",
        "-1",
        "--collision.action",
        "warn",
        "--collision.check-junctions",
        "true",
    ]
    return cmd


def setup_vehicles() -> None:
    """Create route and spawn obstacle, leader and follower on lane 0."""
    veh_type = ensure_vehicle_type()
    # one simple route on edge e16
    traci.route.add(ROUTE_ID, [EDGE_ID])

    # all three vehicles start on the same route
    traci.vehicle.add(OBSTACLE_ID, ROUTE_ID, typeID=veh_type, depart="0")
    traci.vehicle.add(LEADER_ID, ROUTE_ID, typeID=veh_type, depart="0")
    traci.vehicle.add(FOLLOWER_ID, ROUTE_ID, typeID=veh_type, depart="0")

    # advance until all vehicles are spawned into the simulation
    expected_ids = {OBSTACLE_ID, LEADER_ID, FOLLOWER_ID}
    spawn_guard = 0
    while not expected_ids.issubset(set(traci.vehicle.getIDList())):
        traci.simulationStep()
        spawn_guard += 1
        if spawn_guard > 100:
            raise RuntimeError(
                "Unable to spawn all vehicles on edge e16 within 10 seconds."
            )

    # manually reposition them on lane 0
    # obstacle ahead, leader behind, follower further behind
    traci.vehicle.moveTo(OBSTACLE_ID, LANE0_ID, 220.0)
    traci.vehicle.moveTo(LEADER_ID, LANE0_ID, 160.0)
    traci.vehicle.moveTo(FOLLOWER_ID, LANE0_ID, 100.0)

    for veh_id in (OBSTACLE_ID, LEADER_ID, FOLLOWER_ID):
        traci.vehicle.setSpeedMode(veh_id, 0)  # manual speed control

    traci.vehicle.setSpeed(OBSTACLE_ID, 0.0)  # stopped obstacle
    traci.vehicle.setSpeed(LEADER_ID, CRUISE_SPEED)
    traci.vehicle.setSpeed(FOLLOWER_ID, CRUISE_SPEED)

    # advance once more so controller loop reads valid state at t=0
    traci.simulationStep()


# ================================================================
#  Vehicle controllers
# ================================================================
def apply_obstacle_control() -> None:
    """Keep obstacle stopped."""
    traci.vehicle.setSpeed(OBSTACLE_ID, 0.0)


def ensure_vehicle_type() -> str:
    """Create a reusable vehicle type if the net lacks one named 'car'."""
    try:
        ids = traci.vehicletype.getIDList()
    except traci.TraCIException as exc:  # pragma: no cover - defensive guard
        raise RuntimeError("Unable to query SUMO vehicle types") from exc

    if VEHICLE_TYPE_ID in ids:
        return VEHICLE_TYPE_ID

    base_type = (
        "DEFAULT_VEHTYPE" if "DEFAULT_VEHTYPE" in ids else (ids[0] if ids else None)
    )
    if base_type is None:
        raise RuntimeError("SUMO network does not define any vehicle types to clone.")

    traci.vehicletype.copy(base_type, VEHICLE_TYPE_ID)
    return VEHICLE_TYPE_ID


def leader_controller(t: float):
    """
    Leader behaviour:

    - Far from obstacle: cruise.
    - When gap < ~40 m: start decelerating ("Straight & Decelerate").
    - When gap < ~20 m: aggressive brake + lane change
      ("Turn Left & Decelerate", c = (0.9, 0.9)).
    """
    pos_L = traci.vehicle.getLanePosition(LEADER_ID)
    pos_O = traci.vehicle.getLanePosition(OBSTACLE_ID)
    gap_LO = pos_O - pos_L

    vL = traci.vehicle.getSpeed(LEADER_ID)

    if gap_LO < -5.0:
        role_d = "Merge Back & Cruise"
        c_steer, c_accel = 0.4, -0.2
        try:
            traci.vehicle.changeLane(LEADER_ID, 0, int(4.0 / DELTA_T))
        except traci.TraCIException:
            pass
        a = 1.5
    elif gap_LO < 20.0:
        # time step T1: strong avoidance manoeuvre
        role_d = "Turn Left & Decelerate"
        c_steer, c_accel = 0.9, 0.9

        # try to go to lane 1 for a few seconds
        try:
            traci.vehicle.changeLane(LEADER_ID, 1, int(3.0 / DELTA_T))
        except traci.TraCIException:
            pass

        a = -4.0 * c_accel
    elif gap_LO < 40.0:
        # time step T0: leader straight & decelerate
        role_d = "Straight & Decelerate"
        c_steer, c_accel = 0.2, 0.6
        a = -1.5 * c_accel
    else:
        # cruising, no threat yet
        role_d = "Straight & Cruise"
        c_steer, c_accel = 0.0, 0.0
        traci.vehicle.setSpeed(LEADER_ID, CRUISE_SPEED)
        return role_d, c_steer, c_accel, gap_LO

    new_vL = max(0.0, vL + a * DELTA_T)
    if a >= 0.0:
        new_vL = min(new_vL, CRUISE_SPEED)
    traci.vehicle.setSpeed(LEADER_ID, new_vL)

    return role_d, c_steer, c_accel, gap_LO


def follower_intention_controller(
    t: float,
    gap_LF: float,
    gap_FO: float,
    leader_role: str,
    c_steer: float,
    c_accel: float,
    leader_speed: float,
) -> None:
    """
    Intention-aware follower:

    - Around T0 it already knows that the leader plans
      'Turn Left & Decelerate' near an obstacle.
    - It uses this to adapt PROACTIVELY.
    """
    vF = traci.vehicle.getSpeed(FOLLOWER_ID)

    proactive = (
        0.5 <= t < 4.0
        and (
            "Straight & Decelerate" in leader_role
            or "Turn Left & Decelerate" in leader_role
        )
        and c_accel > 0.5
    )

    if proactive:
        try:
            traci.vehicle.changeLane(FOLLOWER_ID, 1, int(6.0 / DELTA_T))
        except traci.TraCIException:
            pass

        if gap_LF < 45.0:
            a = -4.0  # create large buffer to upcoming manoeuvre
        elif gap_FO < 40.0:
            a = -2.5  # obstacle still close in current lane
        else:
            a = 0.4  # gentle acceleration only when plenty of room
    else:
        if gap_FO < 20.0:
            a = -3.0
        elif gap_LF < 20.0:
            a = -1.2
        else:
            a = 0.6

    if gap_FO < -5.0:
        a = max(a, 0.8)  # obstacle cleared, resume smoothly

    target_cap = CRUISE_SPEED + 2.0 if a > 0 else CRUISE_SPEED
    new_vF = max(0.0, min(target_cap, vF + a * DELTA_T))
    if gap_LF < 10.0:
        safe_cap = max(0.0, leader_speed - 1.0)
        new_vF = min(new_vF, safe_cap)
    traci.vehicle.setSpeed(FOLLOWER_ID, new_vF)


# ================================================================
#  Simulation loop
# ================================================================
def run_scenario(gui: bool = True) -> None:
    cmd = build_sumo_cmd(gui)
    traci.start(cmd)

    try:
        setup_vehicles()
        steps = int(SIM_DURATION / DELTA_T)
        print(f"Running intention-aware follower for {SIM_DURATION}s on edge {EDGE_ID}")

        for step in range(steps):
            t = step * DELTA_T

            active_ids = set(traci.vehicle.getIDList())
            if not {LEADER_ID, FOLLOWER_ID, OBSTACLE_ID}.issubset(active_ids):
                print(
                    f"Vehicles left the network by t={t:.1f}s; stopping early to keep logs meaningful."
                )
                break

            apply_obstacle_control()  # keep obstacle stopped

            # Leader control + intention (d, c)
            leader_role, c_steer, c_accel, gap_LO = leader_controller(t)

            # Distances for follower
            pos_L = traci.vehicle.getLanePosition(LEADER_ID)
            pos_F = traci.vehicle.getLanePosition(FOLLOWER_ID)
            pos_O = traci.vehicle.getLanePosition(OBSTACLE_ID)

            gap_LF = pos_L - pos_F
            gap_FO = pos_O - pos_F
            leader_speed = traci.vehicle.getSpeed(LEADER_ID)

            follower_intention_controller(
                t, gap_LF, gap_FO, leader_role, c_steer, c_accel, leader_speed
            )

            traci.simulationStep()

            # Simple logging each second
            if step % int(1.0 / DELTA_T) == 0:
                vL = traci.vehicle.getSpeed(LEADER_ID)
                vF = traci.vehicle.getSpeed(FOLLOWER_ID)
                print(
                    f"t={t:4.1f}s | gap_LF={gap_LF:5.1f} m | gap_FO={gap_FO:5.1f} m "
                    f"| vL={vL:4.1f} | vF={vF:4.1f} | role={leader_role}"
                )

            # Check collisions
            col = traci.simulation.getCollidingVehiclesIDList()
            if col:
                print(f"*** Collision(s) at t={t:.1f}s: {col}")

    finally:
        traci.close(False)


# ================================================================
#  CLI entry point
# ================================================================
def main():
    parser = argparse.ArgumentParser(
        description="Obstacle + intention-sharing demo with leader & follower."
    )
    parser.add_argument(
        "--nogui",
        action="store_true",
        help="Run without SUMO GUI.",
    )
    args = parser.parse_args()

    gui = not args.nogui
    run_scenario(gui=gui)


if __name__ == "__main__":
    main()
