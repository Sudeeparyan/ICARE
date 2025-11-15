import argparse
import numpy as np

from .env_sumo_platoon import (
    SumoCAVEnv,
    EPISODE_STEPS,
    DEFAULT_PACKET_LOSS_RATE,
)
from .mappo_agent import MAPPOAgent


def train(
    num_episodes: int = 10,
    use_gui: bool = False,
    sumo_cfg: str = "sumotest.sumo.cfg",
    packet_loss_rate: float = DEFAULT_PACKET_LOSS_RATE,
) -> None:
    env = SumoCAVEnv(packet_loss_rate=packet_loss_rate, cfg_file_name=sumo_cfg)
    obs_list = env.reset(gui=use_gui)

    obs_dim = len(obs_list[0])
    global_obs_dim = obs_dim  # here global state == observation structure

    agent = MAPPOAgent(obs_dim=obs_dim, global_obs_dim=global_obs_dim)

    for ep in range(num_episodes):
        obs_list = env.reset(gui=use_gui)

        buffer = {
            "obs": [],
            "actions": [],
            "logp_old": [],
            "rewards": [],
            "global_obs": [],
            "dones": [],
        }

        ep_reward = 0.0

        for _ in range(EPISODE_STEPS):
            global_obs_vec = obs_list[0]  # any agent's obs works as global here
            global_obs_stack = np.repeat(global_obs_vec[None, :], len(obs_list), axis=0)

            actions, logp = agent.select_actions(obs_list, deterministic=False)
            next_obs_list, reward_list, done, _ = env.step(actions)

            buffer["obs"].append(obs_list)
            buffer["actions"].append(actions)
            buffer["logp_old"].append(logp)
            buffer["rewards"].append(reward_list)
            buffer["global_obs"].append(global_obs_stack)
            buffer["dones"].append(done)

            ep_reward += reward_list[0]
            obs_list = next_obs_list

            if done:
                break

        for key in ["obs", "actions", "logp_old", "rewards"]:
            buffer[key] = np.array(buffer[key], dtype=np.float32)
        buffer["global_obs"] = np.array(buffer["global_obs"], dtype=np.float32)
        buffer["dones"] = np.array(buffer["dones"], dtype=np.float32)

        agent.update(buffer)

        print(f"Episode {ep + 1}/{num_episodes} | total shared reward: {ep_reward:.2f}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train MAPPO on SUMO CAV platoon")
    parser.add_argument("--episodes", type=int, default=10, help="Number of episodes")
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Use SUMO-GUI instead of the headless binary",
    )
    parser.add_argument(
        "--sumo-cfg",
        type=str,
        default="sumotest.sumo.cfg",
        help="SUMO configuration filename (relative or absolute)",
    )
    parser.add_argument(
        "--packet-loss",
        type=float,
        default=DEFAULT_PACKET_LOSS_RATE,
        help="Packet loss rate used when building observations",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    train(
        num_episodes=args.episodes,
        use_gui=args.gui,
        sumo_cfg=args.sumo_cfg,
        packet_loss_rate=args.packet_loss,
    )
