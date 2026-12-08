import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from sumo_rl import TrafficSignal

from scripts.agents import (
    FixedCycle,
    LearningAgent,
    MaxPressureAgent,
    SarsaAgent,
)
from scripts.custom_environment import CustomEnvironment
from scripts.plotter import Plotter


def combined_reward_weighted(ts):
    """Recompensa combinada: w1 * diff_waiting_time - w2 * pressure.

    Los pesos viven en el SumoEnvironment (`ts.env.w1/ts.env.w2`) porque
    sumo-rl recrea los TrafficSignal en cada reset(); así sobreviven a los
    episodios y a las combinaciones de `run_all_experiments`.
    """
    w1 = getattr(ts.env, 'w1', 0.0)
    w2 = getattr(ts.env, 'w2', 1.0)

    ts_wait = sum(ts.get_accumulated_waiting_time_per_lane()) / 100.0
    dif_wait = ts.last_measure - ts_wait
    ts.last_measure = ts_wait

    return (dif_wait * w1) - (ts.get_pressure() * w2)


# Se registra una sola vez al importar el módulo.
if 'combined_reward_weighted' not in TrafficSignal.reward_fns:
    TrafficSignal.register_reward_fn(combined_reward_weighted)


class Runner:

    def __init__(self, configs: dict, learn: bool = True):
        self.configs: dict = configs
        self.learn: bool = learn
        self.mode: str = str(configs.get('Mode', 'multi')).lower()
        if self.mode not in SarsaAgent.MODES:
            raise ValueError(f"Mode inválido en YAML: {self.mode!r}. Usa 'single' o 'multi'.")

        self.agents: list[LearningAgent] = []
        env_config = self.configs.get('Environment', {})
        self._weights = (
            float(env_config.get('w1', 0.0)),
            float(env_config.get('w2', 1.0)),
        )
        self.plotter = Plotter()
        self._set_environment()
        self._load_agents()

    # ------------------------------------------------------------------ #
    # Entorno
    # ------------------------------------------------------------------ #

    def _set_environment(self) -> None:
        env_config = self.configs['Environment']
        route_file = env_config.get(
            'Route_file',
            "interseccion/nueva_interseccion_entrenamiento(42).rou.xml",
        )
        net_file = env_config.get(
            'Net_file', "interseccion/nueva_interseccion.net.xml"
        )

        self.env = CustomEnvironment(
            route_file=route_file,
            gui=env_config['Gui'],
            num_seconds=env_config['Num_seconds'],
            min_green=env_config['Min_green'],
            max_green=env_config['Max_green'],
            yellow_time=env_config['Yellow_time'],
            delta_time=env_config['Delta_time'],
            net_file=net_file,
            reward_weights=self._weights,
            reward_fn=env_config.get('Reward_fn', 'combined_reward_weighted'),
            sumo_seed=env_config.get('Sumo_seed', 'random'),
        )

    # ------------------------------------------------------------------ #
    # Experimentos
    # ------------------------------------------------------------------ #

    def run(self) -> dict[str, str]:
        if not self.agents:
            self._load_agents()

        self.env.set_reward_weights(*self._weights)

        output_path = os.path.join(self.configs['Output_csv'])
        output_csvs_paths: dict[str, str] = {}

        for agent in self.agents:
            csvs_path = agent.run(self.learn, output_path)
            output_csvs_paths[agent.get_name()] = csvs_path

        if self.learn:
            print("Saving models")
            self._save_agents_to_file()

        return output_csvs_paths

    def run_all_experiments(self) -> None:
        ruta_base_original = self.configs['Output_csv']
        optimization = self.configs.get('Optimization', {})
        pesos_w1 = optimization.get('w1', [6])
        pesos_w2 = optimization.get('w2', [0.8, 0.9, 1.0])

        matriz_resultados = []

        for w1 in pesos_w1:
            for w2 in pesos_w2:
                ruta_combinacion = os.path.join(
                    ruta_base_original, f"w1_{w1}_w2_{w2}"
                )
                self.configs['Output_csv'] = ruta_combinacion
                self.agents = []
                self._load_agents()
                self._weights = (float(w1), float(w2))

                print(f"\n>>>> Ejecutando: w1={w1}, w2={w2}", flush=True)

                self.run()

                promedios_episodios = []
                for root, _, files in os.walk(ruta_combinacion):
                    for file in files:
                        if file.endswith(".csv"):
                            df = pd.read_csv(os.path.join(root, file))
                            promedios_episodios.append(
                                df['system_total_waiting_time'].mean()
                            )

                if promedios_episodios:
                    z_final = np.mean(promedios_episodios)
                    matriz_resultados.append(
                        {'w1': w1, 'w2': w2, 'espera_media': z_final}
                    )
                    print(
                        f"Punto Z calculado para w1={w1}, w2={w2}: "
                        f"{z_final:.2f}"
                    )

                # Limpieza de SUMO
                for agent in self.agents:
                    agent.env.close()

        if matriz_resultados:
            df_final = pd.DataFrame(matriz_resultados)
            df_final.columns = ['w1', 'w2', 'espera_media_global']

            nombre_csv = os.path.join(
                ruta_base_original, "resumen_optimizacion_pesos.csv"
            )
            os.makedirs(os.path.dirname(nombre_csv) or '.', exist_ok=True)
            df_final.to_csv(nombre_csv, index=False)

            print("\n" + "=" * 40)
            print("PROCESO FINALIZADO")
            print(f"Archivo de resumen guardado en: {nombre_csv}")
            print("=" * 40)
        else:
            print("\nNo se recolectaron datos para generar el resumen.")

        self.graficar_superficie_pesos(matriz_resultados, ruta_base_original)

    def graficar_superficie_pesos(self, datos, ruta_guardado) -> None:
        if not datos:
            return
        df_plot = pd.DataFrame(datos)
        pivot = df_plot.pivot(index='w1', columns='w2', values='espera_media')

        plt.figure(figsize=(12, 9))
        sns.heatmap(pivot, annot=True, fmt=".2f", cmap="YlGnBu_r")
        plt.title('Optimización de Pesos: Tiempo de Espera Promedio Total')
        plt.xlabel('Peso w2 (Presión)')
        plt.ylabel('Peso w1 (Diferencia de Tiempo de Espera)')

        os.makedirs(ruta_guardado, exist_ok=True)
        nombre_grafica = os.path.join(ruta_guardado, "mapa_optimizacion_pesos.png")
        plt.savefig(nombre_grafica)
        print(f"\nGráfica de optimización guardada en: {nombre_grafica}")
        plt.show()
        plt.close()

    # ------------------------------------------------------------------ #
    # Agentes
    # ------------------------------------------------------------------ #

    def _load_agents(self) -> None:
        for name, config in self.configs['Instances'].items():
            agent_type = config['Agent_type']

            if agent_type == 'SARSA':
                env = self.env.get_sumo_env(False)
                agent = SarsaAgent(config, env, name, mode=self.mode)
                if 'Model' in config and config['Model']:
                    agent.load(config['Model'], env)
            elif agent_type in ('FIXED', 'FIXED_CYCLE'):
                env = self.env.get_sumo_env(True)
                agent = FixedCycle(config, env, name)
            elif agent_type == 'MAX_PRESSURE':
                env = self.env.get_sumo_env(False)
                agent = MaxPressureAgent(config, env, name)
            else:
                raise ValueError(
                    f"Agent_type no soportado: {agent_type!r} en la instancia "
                    f"{name!r}. Usa 'SARSA', 'FIXED', 'FIXED_CYCLE' o "
                    "'MAX_PRESSURE'."
                )

            self.agents.append(agent)

    def _save_agents_to_file(self) -> None:
        os.makedirs(self.configs['Output_model'], exist_ok=True)

        for agent in self.agents:
            out_file = os.path.join(
                self.configs['Output_model'], agent.get_name() + '.pkl'
            )
            agent.save(out_file)

    # ------------------------------------------------------------------ #
    # Gráficas (se conservan para mantener la estructura original)
    # ------------------------------------------------------------------ #

    def _plot_per_agent(self, csvs_paths: dict[str, str]) -> None:
        for name, path in csvs_paths.items():
            self.plotter.add_csv(path)
            self.plotter.build_plot(name)
            self.plotter.clear()

    def _plot_last_episode(self, csvs_path: dict[str, str]) -> None:
        for path in csvs_path.values():
            csv_files = [f for f in os.listdir(path) if f.endswith('.csv')]
            last_episode = os.path.join(path, csv_files[-1])
            self.plotter.add_csv(last_episode)

        self.plotter.build_plot('last_episodes')
        self.plotter.clear()
