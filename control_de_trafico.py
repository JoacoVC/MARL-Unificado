"""Punto de entrada del proyecto unificado.

Uso:
    python control_de_trafico.py
    python control_de_trafico.py --config configs/entrenamiento_single.yaml
    python control_de_trafico.py --config configs/prueba_pesos.yaml --experiment grid
    python control_de_trafico.py --config configs/prueba.yaml --gui
    python control_de_trafico.py --config configs/prueba.yaml --eval
"""

import argparse
import os

import yaml

from scripts.runner import Runner


def parse_args():
    parser = argparse.ArgumentParser(description="Control semafórico con SARSA")
    parser.add_argument(
        '--config',
        default='configs/entrenamiento.yaml',
        help='Ruta al YAML de configuración (por defecto: configs/entrenamiento.yaml)',
    )
    parser.add_argument(
        '--experiment',
        choices=['run', 'grid'],
        default='run',
        help="'run' entrena/evalúa una configuración; 'grid' recorre Optimization.w1/w2",
    )
    parser.add_argument(
        '--eval',
        action='store_true',
        help='No aprender (útil junto con Model: en el YAML)',
    )
    parser.add_argument(
        '--gui',
        action='store_true',
        help='Fuerza Gui: True para ver la simulación en SUMO-GUI',
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if not os.path.exists(args.config):
        raise FileNotFoundError(
            f"No existe el archivo de configuración: {args.config}\n"
            "Ejecuta el script desde la carpeta MARL-Unificado."
        )

    with open(args.config, encoding='utf-8') as f:
        config = yaml.load(f, Loader=yaml.FullLoader)

    settings = config['Agent_settings']
    if args.gui:
        settings.setdefault('Environment', {})['Gui'] = True

    runner = Runner(settings, learn=not args.eval)

    if args.experiment == 'grid':
        runner.run_all_experiments()
    else:
        runner.run()


if __name__ == '__main__':
    main()
