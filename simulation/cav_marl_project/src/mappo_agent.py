from typing import Dict, Any

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

GAMMA = 0.99
LR_ACTOR = 3e-4
LR_CRITIC = 3e-4

PPO_EPOCHS = 10
PPO_CLIP_EPS = 0.2
BATCH_SIZE = 256


class ActorGaussian(nn.Module):
    """Gaussian policy with tanh squashing."""

    def __init__(self, obs_dim: int, hidden_dim: int = 128) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
        )
        self.mu_head = nn.Linear(hidden_dim, 1)
        self.log_sigma_head = nn.Linear(hidden_dim, 1)

    def forward(self, obs: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        x = self.net(obs)
        mu = self.mu_head(x)
        log_sigma = self.log_sigma_head(x).clamp(-5, 2)
        return mu, log_sigma


class CriticCentral(nn.Module):
    """Value network over the global observation."""

    def __init__(self, global_obs_dim: int, hidden_dim: int = 256) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(global_obs_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, 1),
        )

    def forward(self, global_obs: torch.Tensor) -> torch.Tensor:
        return self.net(global_obs).squeeze(-1)


class MAPPOAgent:
    """MAPPO with parameter-shared actor and centralized critic."""

    def __init__(self, obs_dim: int, global_obs_dim: int) -> None:
        self.obs_dim = obs_dim
        self.global_obs_dim = global_obs_dim

        self.actor = ActorGaussian(obs_dim).to(DEVICE)
        self.critic = CriticCentral(global_obs_dim).to(DEVICE)

        self.actor_opt = optim.Adam(self.actor.parameters(), lr=LR_ACTOR)
        self.critic_opt = optim.Adam(self.critic.parameters(), lr=LR_CRITIC)

    # -----------
    # Inference
    # -----------

    def select_actions(self, obs_list, deterministic: bool = False):
        """Return actions in [-1,1] and their log probabilities."""
        obs_tensor = torch.tensor(
            np.stack(obs_list), dtype=torch.float32, device=DEVICE
        )
        mu, log_sigma = self.actor(obs_tensor)
        sigma = log_sigma.exp()

        if deterministic:
            z = mu
        else:
            eps = torch.randn_like(mu)
            z = mu + sigma * eps

        a_tanh = torch.tanh(z)
        dist = torch.distributions.Normal(mu, sigma)
        log_prob = dist.log_prob(z).sum(dim=-1)

        actions = a_tanh.detach().cpu().numpy()
        return actions, log_prob.detach().cpu().numpy()

    def compute_value(self, global_obs_batch: torch.Tensor) -> torch.Tensor:
        return self.critic(global_obs_batch)

    # --------
    # Training
    # --------

    def update(self, buffer: Dict[str, Any]) -> None:
        obs = torch.tensor(buffer["obs"], dtype=torch.float32, device=DEVICE)
        actions = torch.tensor(buffer["actions"], dtype=torch.float32, device=DEVICE)
        logp_old = torch.tensor(buffer["logp_old"], dtype=torch.float32, device=DEVICE)
        rewards = torch.tensor(buffer["rewards"], dtype=torch.float32, device=DEVICE)
        global_obs = torch.tensor(
            buffer["global_obs"], dtype=torch.float32, device=DEVICE
        )
        dones = torch.tensor(buffer["dones"], dtype=torch.float32, device=DEVICE)

        T, N, D = obs.shape
        obs_flat = obs.reshape(T * N, D)
        actions_flat = actions.reshape(T * N, -1)
        logp_old_flat = logp_old.reshape(T * N)
        global_flat = global_obs.reshape(T * N, -1)

        returns: list[list[float]] = []
        running = 0.0
        for t in reversed(range(T)):
            if dones[t]:
                running = 0.0
            running = float(rewards[t, 0]) + GAMMA * running
            returns.insert(0, [running] * N)
        returns_tensor = torch.tensor(returns, dtype=torch.float32, device=DEVICE)
        returns_flat = returns_tensor.reshape(T * N)

        with torch.no_grad():
            values = self.compute_value(global_flat)
            advantages = returns_flat - values

        for _ in range(PPO_EPOCHS):
            idx = torch.randperm(T * N, device=DEVICE)
            for start in range(0, T * N, BATCH_SIZE):
                end = start + BATCH_SIZE
                batch_idx = idx[start:end]

                b_obs = obs_flat[batch_idx]
                b_actions = actions_flat[batch_idx]
                b_logp_old = logp_old_flat[batch_idx]
                b_adv = advantages[batch_idx]
                b_ret = returns_flat[batch_idx]
                b_global = global_flat[batch_idx]

                mu, log_sigma = self.actor(b_obs)
                sigma = log_sigma.exp()
                dist = torch.distributions.Normal(mu, sigma)

                b_actions_tanh = b_actions.clamp(-0.999, 0.999)
                z = torch.atanh(b_actions_tanh)

                logp = dist.log_prob(z).sum(dim=-1)
                ratio = torch.exp(logp - b_logp_old)

                surr1 = ratio * b_adv
                surr2 = (
                    torch.clamp(ratio, 1.0 - PPO_CLIP_EPS, 1.0 + PPO_CLIP_EPS) * b_adv
                )
                actor_loss = -torch.mean(torch.min(surr1, surr2))

                v = self.compute_value(b_global)
                critic_loss = torch.mean((v - b_ret) ** 2)

                loss = actor_loss + 0.5 * critic_loss

                self.actor_opt.zero_grad()
                self.critic_opt.zero_grad()
                loss.backward()
                self.actor_opt.step()
                self.critic_opt.step()
