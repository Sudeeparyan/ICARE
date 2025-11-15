import os
import sys
import random
from typing import List, Tuple, Dict, Any

import numpy as np

# Try to import traci using SUMO_HOME if necessary
try:
    import traci  # type: ignore
except ImportError as exc:  # pragma: no cover
    if "SUMO_HOME" in os.environ:
        tools = os.path.join(os.environ["SUMO_HOME"], "tools")
        sys.path.append(tools)
        import traci  # type: ignore
    else:
        raise RuntimeError(
            "Could not import 'traci'. Please set the SUMO_HOME environment variable."
        ) from exc


# =====================
# Environment constants
# =====================

N_CAVS = 5
N_TOTAL = 6  # 1 HDV + 5 CAVs
DELTA_T = 0.1  # simulation step length
EPISODE_LENGTH_SEC = 60.0
EPISODE_STEPS = int(EPISODE_LENGTH_SEC / DELTA_T)
VEHICLE_INSERTION_TIMEOUT_STEPS = 200

MAX_ACCEL = 3.0  # max magnitude of acceleration (m/s^2)
MAX_SPEED = 30.0  # max speed (m/s)

DEFAULT_PACKET_LOSS_RATE = 0.1  # 10%


class SumoCAVEnv:
    """SUMO-based platoon of 1 HDV (vehx) + 5 CAVs (veh0-veh4)."""

    def __init__(
        self,
        packet_loss_rate: float = DEFAULT_PACKET_LOSS_RATE,
        cfg_file_name: str = "sumotest.sumo.cfg",
    ) -> None:
        self.packet_loss_rate = packet_loss_rate

        # Vehicle IDs
        self.hdv_id = "vehx"
        self.cav_ids = [f"veh{i}" for i in range(N_CAVS)]

        # Observation and action spaces
        self.state_dim = 2 * N_TOTAL
        self.action_dim = 1

        self.step_count = 0
        self.last_valid_state: np.ndarray | None = None  # [N_CAVS, N_TOTAL, 2]

        # Resolve SUMO cfg path relative to project root or allow absolute overrides
        root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cfg_candidates = []

        if os.path.isabs(cfg_file_name):
            cfg_candidates.append(cfg_file_name)
        else:
            cfg_candidates.append(os.path.join(root_dir, "sumo", cfg_file_name))
            cfg_candidates.append(os.path.join(root_dir, cfg_file_name))
            cfg_candidates.append(cfg_file_name)

        for candidate in cfg_candidates:
            if os.path.exists(candidate):
                self.sumo_cfg = os.path.abspath(candidate)
                break
        else:
            searched = "\n".join(os.path.abspath(path) for path in cfg_candidates)
            raise FileNotFoundError(
                "SUMO cfg not found. Tried the following paths:\n" + searched
            )

    # -------------
    # SUMO helpers
    # -------------

    def _start_sumo(self, gui: bool = False) -> None:
        sumo_binary = "sumo-gui" if gui else "sumo"
        traci.start(
            [
                sumo_binary,
                "-c",
                self.sumo_cfg,
                "--step-length",
                str(DELTA_T),
            ]
        )

    @staticmethod
    def _stop_sumo() -> None:
        traci.close(False)

    def _get_raw_state(self) -> np.ndarray:
        """Return true global state [v1, x1, v2, x2, ...] in order [vehx, veh0..4]."""
        ids = [self.hdv_id] + self.cav_ids
        state: list[float] = []
        for vid in ids:
            v = traci.vehicle.getSpeed(vid)
            x = traci.vehicle.getLanePosition(vid)
            state.extend([v, x])
        return np.array(state, dtype=np.float32)

    def _update_last_valid_state_with_packet_loss(
        self, raw_state: np.ndarray
    ) -> np.ndarray:
        """Simulate packet loss by keeping each agent's last valid measurement."""
        n_agents = len(self.cav_ids)
        n_veh = N_TOTAL
        raw = raw_state.reshape(n_veh, 2)

        if self.last_valid_state is None:
            self.last_valid_state = np.repeat(raw[None, :, :], n_agents, axis=0)
            return self.last_valid_state

        for i in range(n_agents):
            for j in range(n_veh):
                if random.random() > self.packet_loss_rate:
                    self.last_valid_state[i, j, :] = raw[j, :]
        return self.last_valid_state

    def _build_observations(self, last_valid: np.ndarray) -> List[np.ndarray]:
        obs_list: List[np.ndarray] = []
        for i in range(len(self.cav_ids)):
            obs = last_valid[i].reshape(-1).astype(np.float32)
            obs_list.append(obs)
        return obs_list

    # -----------------
    # RL-style methods
    # -----------------

    def reset(self, gui: bool = False) -> List[np.ndarray]:
        """Starts a new SUMO episode and returns initial observations."""
        try:
            traci.close(False)
        except Exception:
            pass

        self._start_sumo(gui=gui)
        self.step_count = 0
        self.last_valid_state = None

        # Step until every platoon member exists or timeout occurs
        expected_ids = {self.hdv_id, *self.cav_ids}
        wait_steps = 0
        while wait_steps < VEHICLE_INSERTION_TIMEOUT_STEPS:
            traci.simulationStep()
            wait_steps += 1
            if expected_ids.issubset(set(traci.vehicle.getIDList())):
                break

        if not expected_ids.issubset(set(traci.vehicle.getIDList())):
            self._stop_sumo()
            missing = expected_ids.difference(traci.vehicle.getIDList())
            raise RuntimeError(
                f"SUMO did not insert expected vehicles within timeout: {sorted(missing)}"
            )

        raw = self._get_raw_state()
        last_valid = self._update_last_valid_state_with_packet_loss(raw)
        return self._build_observations(last_valid)

    def step(
        self, actions: np.ndarray
    ) -> Tuple[List[np.ndarray], List[float], bool, Dict[str, Any]]:
        """Advance SUMO one step using normalized accelerations in [-1, 1]."""
        # 1) Apply actions to CAVs
        for i, cav_id in enumerate(self.cav_ids):
            a_norm = float(actions[i][0])
            a = a_norm * MAX_ACCEL
            v = traci.vehicle.getSpeed(cav_id)
            new_v = max(0.0, min(v + a * DELTA_T, MAX_SPEED))
            traci.vehicle.setSpeed(cav_id, new_v)

        # 2) Step SUMO
        traci.simulationStep()
        self.step_count += 1

        # 3) Next observations (with packet loss)
        raw = self._get_raw_state()
        last_valid = self._update_last_valid_state_with_packet_loss(raw)
        obs_list = self._build_observations(last_valid)

        # 4) Rewards and done
        reward_list = self._compute_rewards(raw)
        done = self.step_count >= EPISODE_STEPS

        info: Dict[str, Any] = {}
        if done:
            self._stop_sumo()

        return obs_list, reward_list, done, info

    def _compute_rewards(self, raw_state: np.ndarray) -> List[float]:
        """Mix headway tracking and safety as a single cooperative reward."""
        w_tracking = 1.0
        w_safety = 2.0

        n_veh = N_TOTAL
        state = raw_state.reshape(n_veh, 2)  # [v, x]

        gaps = []
        desired = []
        safe = []

        for i in range(1, n_veh):
            v_i = state[i, 0]
            x_i = state[i, 1]
            x_prev = state[i - 1, 1]

            d_i = max(0.0, x_prev - x_i)
            d_des = 5.0 + 1.0 * v_i  # base gap + time headway
            d_safe = 0.5 * d_des

            gaps.append(d_i)
            desired.append(d_des)
            safe.append(d_safe)

        gaps_arr = np.array(gaps)
        desired_arr = np.array(desired)
        safe_arr = np.array(safe)

        tracking_term = -np.abs(gaps_arr - desired_arr) * w_tracking
        safety_term = -np.maximum(0.0, safe_arr - gaps_arr) * w_safety

        r_global = float(tracking_term.sum() + safety_term.sum())
        return [r_global] * len(self.cav_ids)
