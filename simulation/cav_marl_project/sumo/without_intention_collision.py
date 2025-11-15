"""Baseline SUMO scenario where a myopic follower collides with a halted obstacle."""

import os
import sys
import argparse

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

DELTA_T = 0.1
SIM_DURATION = 20.0
CRUISE_SPEED = 22.0

EDGE_ID = "e16"
LANE0_ID = "e16_0"
LANE1_ID = "e16_1"
ROUTE_ID = "r_main"

OBSTACLE_ID = "obst"
LEADER_ID = "leader"
FOLLOWER_ID = "follower"
VEHICLE_TYPE_ID = "cav_car"


def build_sumo_cmd(gui: bool) -> list[str]:
    sumo_binary = "sumo-gui" if gui else "sumo"
    script_dir = os.path.dirname(os.path.abspath(__file__))
    net_file = os.path.join(script_dir, "sumotest.net.xml")
    if not os.path.exists(net_file):
        raise FileNotFoundError(f"Cannot find net file: {net_file}")
    return [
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


def ensure_vehicle_type() -> str:
    ids = traci.vehicletype.getIDList()
    if VEHICLE_TYPE_ID in ids:
        return VEHICLE_TYPE_ID
    base_type = "DEFAULT_VEHTYPE" if "DEFAULT_VEHTYPE" in ids else ids[0]
    traci.vehicletype.copy(base_type, VEHICLE_TYPE_ID)
    return VEHICLE_TYPE_ID


def setup_vehicles() -> None:
    veh_type = ensure_vehicle_type()
    traci.route.add(ROUTE_ID, [EDGE_ID])

    traci.vehicle.add(OBSTACLE_ID, ROUTE_ID, typeID=veh_type, depart="0")
    traci.vehicle.add(LEADER_ID, ROUTE_ID, typeID=veh_type, depart="0")
    traci.vehicle.add(FOLLOWER_ID, ROUTE_ID, typeID=veh_type, depart="0")

    expected = {OBSTACLE_ID, LEADER_ID, FOLLOWER_ID}
    guard = 0
    while not expected.issubset(traci.vehicle.getIDList()):
        traci.simulationStep()
        guard += 1
        if guard > 100:
            raise RuntimeError("Vehicles failed to spawn within 10 seconds.")

    traci.vehicle.moveTo(OBSTACLE_ID, LANE0_ID, 235.0)
    traci.vehicle.moveTo(LEADER_ID, LANE0_ID, 170.0)
    traci.vehicle.moveTo(FOLLOWER_ID, LANE0_ID, 110.0)

    for vid in (OBSTACLE_ID, LEADER_ID, FOLLOWER_ID):
        traci.vehicle.setSpeedMode(vid, 0)

    traci.vehicle.setSpeed(OBSTACLE_ID, 0.0)
    traci.vehicle.setSpeed(LEADER_ID, CRUISE_SPEED - 2.0)
    traci.vehicle.setSpeed(FOLLOWER_ID, CRUISE_SPEED)
    traci.simulationStep()


def apply_obstacle_control() -> None:
    traci.vehicle.setSpeed(OBSTACLE_ID, 0.0)


def leader_controller() -> tuple[str, float, float, float]:
    pos_L = traci.vehicle.getLanePosition(LEADER_ID)
    pos_O = traci.vehicle.getLanePosition(OBSTACLE_ID)
    gap = pos_O - pos_L
    vL = traci.vehicle.getSpeed(LEADER_ID)

    if gap < 18.0:
        role = "Turn Left & Decelerate"
        try:
            traci.vehicle.changeLane(LEADER_ID, 1, int(3.0 / DELTA_T))
        except traci.TraCIException:
            pass
        a = -4.0
    elif gap < 45.0:
        role = "Straight & Decelerate"
        a = -1.5
    else:
        role = "Straight & Cruise"
        a = 0.5

    new_v = max(0.0, min(CRUISE_SPEED, vL + a * DELTA_T))
    traci.vehicle.setSpeed(LEADER_ID, new_v)
    return role, gap, new_v, vL


def follower_myopic_controller(gap_LF: float, leader_speed: float) -> None:
    vF = traci.vehicle.getSpeed(FOLLOWER_ID)
    if gap_LF < 8.0:
        a = -1.0
    elif gap_LF < 20.0:
        a = -0.3
    else:
        a = 1.2

    if leader_speed < 2.0 and gap_LF < 15.0:
        a = -0.4

    target = CRUISE_SPEED + 3.0 if a > 0 else CRUISE_SPEED
    new_v = max(0.0, min(target, vF + a * DELTA_T))
    traci.vehicle.setSpeed(FOLLOWER_ID, new_v)


def run_collision_demo(gui: bool = True) -> None:
    traci.start(build_sumo_cmd(gui))
    try:
        setup_vehicles()
        steps = int(SIM_DURATION / DELTA_T)
        print("Running collision-prone sequential follower demo")
        for step in range(steps):
            t = step * DELTA_T
            apply_obstacle_control()
            role, gap_LO, _, leader_prev_v = leader_controller()

            pos_L = traci.vehicle.getLanePosition(LEADER_ID)
            pos_F = traci.vehicle.getLanePosition(FOLLOWER_ID)
            gap_LF = pos_L - pos_F
            follower_myopic_controller(gap_LF, leader_prev_v)

            traci.simulationStep()

            if step % int(1.0 / DELTA_T) == 0:
                vL = traci.vehicle.getSpeed(LEADER_ID)
                vF = traci.vehicle.getSpeed(FOLLOWER_ID)
                print(
                    f"t={t:4.1f}s | gap_LF={gap_LF:5.1f} m | gap_LO={gap_LO:5.1f} m | vL={vL:4.1f} | vF={vF:4.1f} | role={role}"
                )

            collisions = traci.simulation.getCollidingVehiclesIDList()
            if collisions:
                print(f"*** Collision detected at t={t:.1f}s: {collisions}")
                break
        else:
            print("Simulation ended without a collision; adjust gaps if needed.")
    finally:
        traci.close(False)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Myopic follower scenario that produces a collision."
    )
    parser.add_argument("--nogui", action="store_true", help="Disable SUMO GUI")
    args = parser.parse_args()
    run_collision_demo(gui=not args.nogui)


if __name__ == "__main__":
    main()
