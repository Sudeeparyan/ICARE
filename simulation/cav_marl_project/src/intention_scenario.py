import os
import sys
import argparse

# Try to import traci (SUMO Python API)
try:
    import traci
except ImportError:
    if "SUMO_HOME" in os.environ:
        tools = os.path.join(os.environ["SUMO_HOME"], "tools")
        sys.path.append(tools)
        import traci  # type: ignore
    else:
        raise RuntimeError(
            "traci not found. Please install SUMO and set the SUMO_HOME environment variable."
        )

# ====== Scenario constants ======
DELTA_T = 0.1  # simulation step [s]
SIM_DURATION = 20.0  # total simulation time [s]

EDGE_ID = "e16"  # change this if your straight edge has a different ID
ROUTE_ID = "r_main"
LEADER_ID = "leader"
FOLLOWER_ID = "follower"
VEHICLE_TYPE_ID = "cav"


def ensure_vehicle_type():
    """Ensure the custom vehicle type exists before vehicles are spawned."""
    if VEHICLE_TYPE_ID in traci.vehicletype.getIDList():
        return

    base_type = "DEFAULT_VEHTYPE"
    traci.vehicletype.copy(base_type, VEHICLE_TYPE_ID)
    traci.vehicletype.setAccel(VEHICLE_TYPE_ID, 3.0)
    traci.vehicletype.setDecel(VEHICLE_TYPE_ID, 6.0)
    traci.vehicletype.setImperfection(VEHICLE_TYPE_ID, 0.2)
    traci.vehicletype.setLength(VEHICLE_TYPE_ID, 5.0)
    traci.vehicletype.setMinGap(VEHICLE_TYPE_ID, 2.0)
    traci.vehicletype.setMaxSpeed(VEHICLE_TYPE_ID, 35.0)


def build_sumo_cmd(gui: bool) -> list:
    """
    Use the net file from ../sumo/sumotest.net.xml
    (relative to this src/ folder).
    """
    if "SUMO_BINARY" in os.environ:
        sumo_binary = os.environ["SUMO_BINARY"]
    else:
        sumo_binary = "sumo-gui" if gui else "sumo"

    # project root = parent of this file's directory
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    net_file = os.path.join(root_dir, "sumo", "sumotest.net.xml")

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
    ]
    return cmd


def setup_vehicles():
    """
    Create one route on EDGE_ID and spawn a leader and follower.
    They start on the same edge, same lane, different positions.
    """
    ensure_vehicle_type()

    traci.route.add(ROUTE_ID, [EDGE_ID])

    traci.vehicle.add(LEADER_ID, ROUTE_ID, typeID=VEHICLE_TYPE_ID, depart="0")
    traci.vehicle.add(FOLLOWER_ID, ROUTE_ID, typeID=VEHICLE_TYPE_ID, depart="0")

    traci.simulationStep()  # actually insert them

    # place on lane 0 with some gap
    leader_pos = 80.0
    follower_pos = 40.0
    lane_index = 0
    lane_id = f"{EDGE_ID}_{lane_index}"

    traci.vehicle.moveTo(LEADER_ID, lane_id, leader_pos)
    traci.vehicle.moveTo(FOLLOWER_ID, lane_id, follower_pos)

    traci.vehicle.setSpeed(LEADER_ID, 15.0)
    traci.vehicle.setSpeed(FOLLOWER_ID, 15.0)


def apply_leader_control(t: float):
    """
    Leader behaviour (same for both scenarios).
    """
    v = traci.vehicle.getSpeed(LEADER_ID)

    if 2.0 <= t <= 4.0:
        role_d = "Turn Left & Decelerate"
        c_steer = 0.9
        c_accel = 0.9

        try:
            traci.vehicle.changeLane(LEADER_ID, 1, int(3.0 / DELTA_T))
        except traci.TraCIException:
            pass

        a = -3.0 * c_accel
    else:
        role_d = "Straight & Cruise"
        c_steer = 0.0
        c_accel = 0.0
        a = -0.2

    new_v = max(0.0, v + a * DELTA_T)
    traci.vehicle.setSpeed(LEADER_ID, new_v)

    return role_d, c_steer, c_accel


def apply_follower_sequential(t: float, gap: float):
    """
    Baseline (Figure 1a): purely reactive follower.
    """
    v = traci.vehicle.getSpeed(FOLLOWER_ID)

    if gap < 15.0:
        a = -3.0  # emergency brake
    else:
        a = 0.5  # light accel / maintain

    new_v = max(0.0, v + a * DELTA_T)
    traci.vehicle.setSpeed(FOLLOWER_ID, new_v)


def apply_follower_intention_aware(
    t: float, gap: float, leader_role: str, c_steer: float, c_accel: float
):
    """
    Intention-aware follower (Figure 1b-style).
    """
    v = traci.vehicle.getSpeed(FOLLOWER_ID)

    if 1.0 <= t < 2.0 and "Turn Left & Decelerate" in leader_role and c_steer > 0.5:
        a = 2.0  # proactive escape
    else:
        if gap < 12.0:
            a = -3.0
        elif gap < 25.0:
            a = 0.0
        else:
            a = 1.0

    new_v = max(0.0, v + a * DELTA_T)
    traci.vehicle.setSpeed(FOLLOWER_ID, new_v)


def run_scenario(mode: str = "sequential", gui: bool = True):
    assert mode in ("sequential", "intention")

    cmd = build_sumo_cmd(gui)
    traci.start(cmd)

    try:
        setup_vehicles()

        steps = int(SIM_DURATION / DELTA_T)
        print(f"Running mode='{mode}' for {steps} steps ({SIM_DURATION}s)")

        for step in range(steps):
            t = step * DELTA_T

            leader_pos = traci.vehicle.getLanePosition(LEADER_ID)
            follower_pos = traci.vehicle.getLanePosition(FOLLOWER_ID)
            gap = leader_pos - follower_pos

            leader_role, c_steer, c_accel = apply_leader_control(t)

            if mode == "sequential":
                apply_follower_sequential(t, gap)
            else:
                apply_follower_intention_aware(t, gap, leader_role, c_steer, c_accel)

            traci.simulationStep()

            if step % int(1.0 / DELTA_T) == 0:
                vL = traci.vehicle.getSpeed(LEADER_ID)
                vF = traci.vehicle.getSpeed(FOLLOWER_ID)
                print(f"t={t:4.1f}s | gap={gap:5.1f} m | vL={vL:4.1f} | vF={vF:4.1f}")
    finally:
        traci.close(False)


def main():
    parser = argparse.ArgumentParser(
        description="Leader–Follower Intention-Aware Demo in SUMO"
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="sequential",
        help="Scenario: 'sequential' or 'intention'.",
    )
    parser.add_argument(
        "--nogui",
        action="store_true",
        help="Run without SUMO GUI.",
    )
    args = parser.parse_args()

    gui = not args.nogui
    run_scenario(mode=args.mode, gui=gui)


if __name__ == "__main__":
    main()
