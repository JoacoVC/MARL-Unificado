import os
import pickle

import gymnasium as gym
import numpy as np

from sumo_rl import SumoEnvironment
from linear_rl.true_online_sarsa import TrueOnlineSarsaLambda


def green_elapsed(ts) -> float:
    """Segundos de verde transcurridos en la fase actual.

    `time_since_last_phase_change` arranca cuando empieza el amarillo, así que
    se descuenta `Yellow_time` para medir verde efectivo.
    """
    age = float(getattr(ts, 'time_since_last_phase_change', 0) or 0)
    yellow = float(getattr(ts, 'yellow_time', 0) or 0)
    return max(0.0, age - yellow)


def max_green_reached(ts) -> bool:
    """True si la fase verde actual ya cumplió `Max_green`."""
    max_green = getattr(ts, 'max_green', None)
    if max_green is None:
        return False
    return green_elapsed(ts) >= float(max_green)


class LearningAgent:

    def __init__(self, config: dict, env: SumoEnvironment, name: str):
        self.config = config
        self.env = env
        self.name = name

    def _init_agent(self):
        pass

    def get_name(self) -> str:
        return self.name

    def run(self, learn: bool, out_path: str) -> str:
        pass

    def save(self, path: str) -> None:
        pass

    def load(self, path: str, env: SumoEnvironment) -> None:
        pass


class FixedCycle(LearningAgent):

    def __init__(self, config: dict, env: SumoEnvironment, name: str):
        super().__init__(config, env, name)

    def _init_agent(self):
        pass

    def run(self, learn: bool, out_path: str) -> str:
        out_path = os.path.join(out_path, self.name)
        out_file = os.path.join(out_path, self.name)

        for curr_run in range(self.config['Runs']):
            done = False
            self.env.reset()
            if self.config.get('Cycle_green') is not None:
                self._configure_fixed_program()
            while not done:
                done = self._step()
            self.env.save_csv(out_file, curr_run)

        self.env.close()
        return out_path

    def _configure_fixed_program(self) -> None:
        """Fija un ciclo de tiempo constante.

        `Cycle_green` es la duración de cada fase verde; las fases amarillas
        conservan `Yellow_time`. El net tiene 4 verdes y 4 amarillas, así que
        el ciclo completo resultante es 4 * (Cycle_green + Yellow_time).
        """
        green_time = float(self.config['Cycle_green'])
        yellow_time = float(
            self.config.get('Yellow_time', self.env.traffic_signals[
                self.env.ts_ids[0]
            ].yellow_time)
        )

        for ts in self.env.traffic_signals.values():
            logic = ts.sumo.trafficlight.getAllProgramLogics(ts.id)[0]
            for phase in logic.phases:
                phase.duration = yellow_time if 'y' in phase.state else green_time
            ts.sumo.trafficlight.setProgramLogic(ts.id, logic)
            ts.sumo.trafficlight.setProgram(ts.id, logic.programID)

            # La fase que ya estaba corriendo conserva su duración original
            # hasta que SUMO la reevalúa; se ajusta explícitamente para que
            # el ciclo sea correcto desde t=0.
            current = ts.sumo.trafficlight.getPhase(ts.id)
            current_state = logic.phases[current].state
            duration = yellow_time if 'y' in current_state else green_time
            ts.sumo.trafficlight.setPhaseDuration(ts.id, duration)

    def save(self, path: str) -> None:
        pass

    def load(self, path: str, env: SumoEnvironment) -> None:
        pass

    def _step(self) -> bool:
        for _ in range(self.env.delta_time):
            self.env._sumo_step()

        self.env._compute_observations()
        self.env._compute_rewards()
        self.env._compute_info()
        return self.env._compute_dones()['__all__']


class SarsaAgent(LearningAgent):
    """Agente SARSA lineal (True Online SARSA(lambda) + Fourier).

    `mode` decide la arquitectura:
      - 'multi'  : un agente interno por semáforo. Cada uno ve su observación
                   completa + el one-hot de fase del vecino (MARL2a2i).
      - 'single' : un único agente conjunto. Ve las observaciones de todos los
                   semáforos concatenadas y elige un índice con n_actions**n_ts
                   acciones, que se decodifica en una fase por semáforo (MARL-TC).
    """

    MODES = ('single', 'multi')

    def __init__(self, config: dict, env: SumoEnvironment, name: str, mode: str = 'multi'):
        super().__init__(config, env, name)
        self.mode = str(mode).lower()
        if self.mode not in self.MODES:
            raise ValueError(f"Mode inválido: {mode!r}. Usa 'single' o 'multi'.")

        self.ts_ids: list[str] = []
        self.obs_dim: int = 0
        self.n_actions: int = 0
        self.agent = None                 # modo single
        self.internal_agents: dict = {}   # modo multi
        self.last_obs: dict = {}
        self._spaces_ready = False
        self.max_green_overrides = 0

    # ------------------------------------------------------------------ #
    # Espacios y construcción del agente
    # ------------------------------------------------------------------ #

    def _init_spaces(self) -> None:
        env = self.env

        if getattr(env, 'ts_ids', None):
            self.ts_ids = list(env.ts_ids)
        elif hasattr(env, 'traffic_signals'):
            self.ts_ids = list(env.traffic_signals.keys())
        else:
            obs = env.reset()
            self.ts_ids = list(obs.keys())

        if len(self.ts_ids) != 2 and self.mode == 'multi':
            raise ValueError(
                "El modo 'multi' con intercambio de fase está pensado para "
                f"exactamente 2 semáforos; el entorno tiene {len(self.ts_ids)}."
            )

        first_ts = self.ts_ids[0]
        if hasattr(env, 'observation_space') and hasattr(env.observation_space, 'shape'):
            self.obs_dim = env.observation_space.shape[0]
        else:
            self.obs_dim = env.observation_spaces(first_ts).shape[0]

        if hasattr(env, 'action_space') and hasattr(env.action_space, 'n'):
            self.n_actions = env.action_space.n
        else:
            self.n_actions = env.action_spaces(first_ts).n

        self._spaces_ready = True

    def _init_agent(self) -> None:
        if not self._spaces_ready:
            self._init_spaces()

        if self.mode == 'single':
            state_dim = self.obs_dim * len(self.ts_ids)
            state_space = gym.spaces.Box(
                low=0, high=1, shape=(state_dim,), dtype=np.float32
            )
            action_space = gym.spaces.Discrete(self.n_actions ** len(self.ts_ids))
            self.agent = TrueOnlineSarsaLambda(
                state_space=state_space,
                action_space=action_space,
                alpha=self.config['Alpha'],
                gamma=self.config['Gamma'],
                epsilon=self.config['Epsilon'],
                fourier_order=self.config['FourierOrder'],
                lamb=self.config['Lambda'],
            )
            return

        # multi: cada agente ve su obs + el one-hot de fase del vecino
        extended_obs_dim = self.obs_dim + self.n_actions
        state_space = gym.spaces.Box(
            low=0, high=1, shape=(extended_obs_dim,), dtype=np.float32
        )
        action_space = gym.spaces.Discrete(self.n_actions)

        self.internal_agents = {
            ts_id: TrueOnlineSarsaLambda(
                state_space=state_space,
                action_space=action_space,
                alpha=self.config['Alpha'],
                gamma=self.config['Gamma'],
                epsilon=self.config['Epsilon'],
                fourier_order=self.config['FourierOrder'],
                lamb=self.config['Lambda'],
            )
            for ts_id in self.ts_ids
        }

    # ------------------------------------------------------------------ #
    # Observaciones
    # ------------------------------------------------------------------ #

    def _update_last_obs(self, obs_dict: dict) -> None:
        for ts_id, obs in obs_dict.items():
            if ts_id in self.ts_ids:
                self.last_obs[ts_id] = np.asarray(obs, dtype=np.float32)

    def _ensure_last_obs(self) -> None:
        # sumo-rl solo devuelve la observación de los semáforos que actúan en
        # ese paso. Se conserva la última observación conocida de los demás.
        for ts_id in self.ts_ids:
            if ts_id not in self.last_obs:
                self.last_obs[ts_id] = np.asarray(
                    self.env.traffic_signals[ts_id].compute_observation(),
                    dtype=np.float32,
                )

    def _phase_vector(self, ts_id: str) -> np.ndarray:
        # En sumo-rl los últimos n_actions valores son el one-hot de fase.
        return self.last_obs[ts_id][-self.n_actions:]

    def _extended_observations(self) -> dict:
        extended = {}
        for ts_id in self.ts_ids:
            neighbor = next(t for t in self.ts_ids if t != ts_id)
            extended[ts_id] = np.concatenate(
                [self.last_obs[ts_id], self._phase_vector(neighbor)]
            ).astype(np.float32)
        return extended

    def _joint_state(self) -> np.ndarray:
        return np.concatenate(
            [self.last_obs[ts_id] for ts_id in self.ts_ids]
        ).astype(np.float32)

    def _decode_action(self, action_idx: int) -> dict:
        # Misma convención que MARL-TC: el primer semáforo es el dígito más
        # significativo (con 2 semáforos: ts0 = idx // n, ts1 = idx % n).
        actions = {}
        n_ts = len(self.ts_ids)
        for i, ts_id in enumerate(self.ts_ids):
            divisor = self.n_actions ** (n_ts - 1 - i)
            actions[ts_id] = (action_idx // divisor) % self.n_actions
        return actions

    def _encode_action(self, actions: dict) -> int:
        """Inversa de `_decode_action`."""
        n_ts = len(self.ts_ids)
        action_idx = 0
        for i, ts_id in enumerate(self.ts_ids):
            divisor = self.n_actions ** (n_ts - 1 - i)
            action_idx += int(actions[ts_id]) * divisor
        return action_idx

    # ------------------------------------------------------------------ #
    # Límite de verde (Max_green)
    # ------------------------------------------------------------------ #

    def _apply_max_green(self, actions: dict) -> dict:
        """Fuerza el cambio de fase cuando el verde alcanzó `Max_green`.

        sumo-rl 1.4.5 guarda `max_green` pero no lo aplica (su docstring lo
        advierte), así que el límite se impone aquí. `time_since_last_phase_change`
        cuenta también el amarillo, de modo que el verde transcurrido es
        `edad - Yellow_time`; al alcanzar `Max_green` se pasa a la fase verde
        siguiente en orden cíclico. La acción forzada es la que se envía al
        entorno y con la que aprende el agente.
        """
        result = dict(actions)
        for ts_id, action in actions.items():
            signal = self.env.traffic_signals.get(ts_id)
            if signal is None or not max_green_reached(signal):
                continue
            n_phases = len(signal.green_phases)
            if n_phases > 1:
                result[ts_id] = (signal.green_phase + 1) % n_phases
                self.max_green_overrides += 1
        return result

    # ------------------------------------------------------------------ #
    # Entrenamiento / evaluación
    # ------------------------------------------------------------------ #

    def _seed_random(self) -> None:
        seed = self.config.get('Seed')
        if seed is None:
            return
        seed = int(seed)
        np.random.seed(seed)
        if self.agent is not None:
            self.agent.action_space.seed(seed)
        for target in self.internal_agents.values():
            target.action_space.seed(seed)

    def _set_greedy(self) -> None:
        """En evaluación se explota lo aprendido (epsilon = 0)."""
        if self.agent is not None:
            self.agent.epsilon = 0.0
        for target in self.internal_agents.values():
            target.epsilon = 0.0

    def run(self, learn: bool, out_path: str) -> str:
        if not self._spaces_ready:
            self._init_spaces()
        if self.mode == 'single' and self.agent is None:
            self._init_agent()
        if self.mode == 'multi' and not self.internal_agents:
            self._init_agent()
        self._seed_random()
        if not learn:
            self._set_greedy()

        out_path = os.path.join(out_path, self.name)
        out_file = os.path.join(out_path, self.name)

        for curr_run in range(self.config['Runs']):
            obs = self.env.reset()
            self.last_obs = {}
            self._update_last_obs(obs)
            self._ensure_last_obs()
            done = False

            if self.mode == 'single':
                state = self._joint_state()
                while not done:
                    action_idx = self.agent.act(state)
                    actions = self._apply_max_green(
                        self._decode_action(action_idx)
                    )
                    action_idx = self._encode_action(actions)
                    next_obs, rewards, dones, _ = self.env.step(actions)
                    self._update_last_obs(next_obs)
                    self._ensure_last_obs()
                    next_state = self._joint_state()
                    done = dones['__all__']

                    if learn:
                        self.agent.learn(
                            state=state,
                            action=action_idx,
                            reward=float(sum(rewards.values())),
                            next_state=next_state,
                            done=done,
                        )
                    state = next_state
            else:
                extended = self._extended_observations()
                while not done:
                    actions = {
                        ts_id: self.internal_agents[ts_id].act(extended[ts_id])
                        for ts_id in self.ts_ids
                    }
                    actions = self._apply_max_green(actions)
                    next_obs, rewards, dones, _ = self.env.step(actions)
                    self._update_last_obs(next_obs)
                    self._ensure_last_obs()
                    next_extended = self._extended_observations()
                    done = dones['__all__']

                    if learn:
                        for ts_id in self.ts_ids:
                            # Solo aprende el semáforo que efectivamente actuó.
                            if ts_id not in rewards:
                                continue
                            self.internal_agents[ts_id].learn(
                                state=extended[ts_id],
                                action=actions[ts_id],
                                reward=rewards[ts_id],
                                next_state=next_extended[ts_id],
                                done=done,
                            )
                    extended = next_extended

            self.env.save_csv(out_file, curr_run)

        self.env.close()
        return out_path

    # ------------------------------------------------------------------ #
    # Persistencia
    # ------------------------------------------------------------------ #

    def save(self, path: str) -> None:
        """Guarda los pesos aprendidos (no solo los hiperparámetros)."""
        data = {
            'format': 2,
            'mode': self.mode,
            'ts_ids': list(self.ts_ids),
        }
        if self.mode == 'single':
            if self.agent is None:
                raise RuntimeError("No hay agente entrenado para guardar.")
            data['agent'] = self.agent
        else:
            if not self.internal_agents:
                raise RuntimeError("No hay agentes entrenados para guardar.")
            data['internal_agents'] = self.internal_agents

        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump(data, f)

    def load(self, path: str, env: SumoEnvironment) -> None:
        with open(path, 'rb') as f:
            data = pickle.load(f)

        self.env = env
        if not self._spaces_ready:
            self._init_spaces()

        # Formato nuevo: contiene los objetos TrueOnlineSarsaLambda completos.
        if isinstance(data, dict) and data.get('format') == 2:
            if data.get('mode') != self.mode:
                raise ValueError(
                    f"El modelo fue guardado en modo {data.get('mode')!r} "
                    f"pero el YAML usa Mode: {self.mode!r}."
                )
            if data.get('ts_ids') != self.ts_ids:
                raise ValueError(
                    "El modelo fue guardado para los semáforos "
                    f"{data.get('ts_ids')} pero el entorno tiene {self.ts_ids}."
                )
            if self.mode == 'single':
                self.agent = data['agent']
            else:
                self.internal_agents = data['internal_agents']
            return

        # Formato antiguo (solo hiperparámetros): reconstruye un agente nuevo.
        self._init_agent()
        self._apply_legacy_hyperparameters(data)

    def _apply_legacy_hyperparameters(self, data: dict) -> None:
        def apply(target, values):
            for key in ('alpha', 'gamma', 'epsilon', 'lamb'):
                if key in values:
                    setattr(target, key, values[key])
            target.lr = target.alpha

        if self.mode == 'single':
            if 'alpha' in data:
                apply(self.agent, data)
            return

        for ts_id, target in self.internal_agents.items():
            values = data.get(ts_id, data)
            if isinstance(values, dict):
                apply(target, values)


class MaxPressureAgent(LearningAgent):
    """Control Max-Pressure determinista, sin aprendizaje.

    Para cada fase verde candidata calcula:
        presión = vehículos en carriles de entrada - vehículos en carriles de salida
    y elige la fase con mayor presión. Respeta min_green/amarillo de sumo-rl y
    fuerza un cambio si la fase actual alcanzó max_green.
    """

    def __init__(self, config: dict, env: SumoEnvironment, name: str):
        super().__init__(config, env, name)

    def _phase_pressure(self, ts, phase_idx: int) -> float:
        phase_state = ts.green_phases[phase_idx].state
        controlled_links = ts.sumo.trafficlight.getControlledLinks(ts.id)

        in_lanes = set()
        out_lanes = set()
        for state_char, links in zip(phase_state, controlled_links):
            if state_char not in ('G', 'g'):
                continue
            for link in links:
                if not link:
                    continue
                in_lanes.add(link[0])
                if len(link) > 1:
                    out_lanes.add(link[1])

        incoming = sum(
            ts.sumo.lane.getLastStepVehicleNumber(lane) for lane in in_lanes
        )
        outgoing = sum(
            ts.sumo.lane.getLastStepVehicleNumber(lane) for lane in out_lanes
        )
        return float(incoming - outgoing)

    def _select_phase(self, ts) -> int:
        n_phases = len(ts.green_phases)
        pressures = [self._phase_pressure(ts, i) for i in range(n_phases)]

        candidates = list(range(n_phases))
        if max_green_reached(ts) and n_phases > 1:
            candidates = [i for i in candidates if i != ts.green_phase]

        # En empate, mantener la fase actual (evita cambios innecesarios).
        current = getattr(ts, 'green_phase', 0)
        return max(candidates, key=lambda i: (pressures[i], i == current))

    def run(self, learn: bool, out_path: str) -> str:
        out_path = os.path.join(out_path, self.name)
        out_file = os.path.join(out_path, self.name)

        for curr_run in range(self.config['Runs']):
            self.env.reset()
            done = False
            while not done:
                actions = {
                    ts_id: self._select_phase(self.env.traffic_signals[ts_id])
                    for ts_id in self.env.ts_ids
                }
                _, _, dones, _ = self.env.step(actions)
                done = dones['__all__']
            self.env.save_csv(out_file, curr_run)

        self.env.close()
        return out_path

    def save(self, path: str) -> None:
        pass

    def load(self, path: str, env: SumoEnvironment) -> None:
        pass
