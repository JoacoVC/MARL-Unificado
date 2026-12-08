from sumo_rl import SumoEnvironment


class CustomEnvironment:
    """Wrapper que construye (una sola vez) el entorno SUMO compartido.

    Los pesos de la recompensa se guardan en el propio SumoEnvironment
    (`env.w1`, `env.w2`) y no en cada TrafficSignal, porque sumo-rl recrea
    los TrafficSignal en cada reset().
    """

    def __init__(self,
                 route_file: str,
                 gui: bool,
                 num_seconds: int,
                 min_green: int,
                 max_green: int,
                 yellow_time: int,
                 delta_time: int,
                 net_file: str = "interseccion/nueva_interseccion.net.xml",
                 reward_weights: tuple[float, float] = (0.0, 1.0),
                 reward_fn: str = "combined_reward_weighted",
                 sumo_seed: int | str = "random",
                 ) -> None:

        self.net_file = net_file
        self.route_file = route_file
        self.gui = gui
        self.num_seconds = num_seconds
        self.min_green = min_green
        self.max_green = max_green
        self.yellow_time = yellow_time
        self.delta_time = delta_time
        self.sim_step = 0
        self.w1, self.w2 = reward_weights
        self.reward_fn = reward_fn
        self.sumo_seed = sumo_seed
        self._env = None  # Almacenará la instancia única
        self._fixed = None

    def set_reward_weights(self, w1: float, w2: float) -> None:
        self.w1, self.w2 = w1, w2
        if self._env is not None:
            self._env.w1 = w1
            self._env.w2 = w2

    def get_sumo_env(self, fixed: bool = False) -> SumoEnvironment:
        # Si ya existe, no crees uno nuevo, devuelve el mismo.
        # Mezclar FIXED con SARSA en un mismo Runner reutilizaría el mismo
        # entorno y `fixed` se ignoraría silenciosamente; por eso se avisa.
        if self._env is None:
            self._env = SumoEnvironment(
                net_file=self.net_file,
                route_file=self.route_file,
                use_gui=self.gui,
                num_seconds=self.num_seconds,
                delta_time=self.delta_time,
                yellow_time=self.yellow_time,
                min_green=self.min_green,
                max_green=self.max_green,
                fixed_ts=fixed,
                add_per_agent_info=True,
                sumo_warnings=False,
                single_agent=False,
                reward_fn=self.reward_fn,
                sumo_seed=self.sumo_seed,
            )
            self._env.w1 = self.w1
            self._env.w2 = self.w2
            self._fixed = fixed
        elif fixed != self._fixed:
            raise ValueError(
                "No se pueden mezclar instancias que usan fixed_ts (FIXED / "
                "FIXED_CYCLE) con otras (SARSA / MAX_PRESSURE) en el mismo "
                f"Runner: el entorno ya fue creado con fixed_ts={self._fixed}. "
                "Ejecuta cada experimento por separado."
            )
        return self._env
