"""Genera las rutas de tráfico para el protocolo estadístico.

- Entrenamiento: semillas 42, 43, 44, 45, 46.
- Prueba:         semillas 42..51 (incluye las 5 de entrenamiento).
- Se generan 10 archivos únicos en `interseccion/rutas/`.

Uso:
    python scripts/generate_routes.py
    python scripts/generate_routes.py --force
"""

import argparse
import os
import subprocess
import sys

import yaml


TRAIN_SEEDS = [42, 43, 44, 45, 46]
TEST_SEEDS = [42, 43, 44, 45, 46, 47, 48, 49, 50, 51]
ROUTE_DIR = os.path.join("interseccion", "rutas")
NET_FILE = os.path.join("interseccion", "nueva_interseccion.net.xml")
NUM_SECONDS = 7200
PERIOD = 1.5
BINOMIAL = 3


def route_path(seed: int) -> str:
    return os.path.join(ROUTE_DIR, f"ruta_seed_{seed}.rou.xml")


def find_random_trips() -> str:
    sumo_home = os.environ.get("SUMO_HOME")
    if not sumo_home:
        raise EnvironmentError(
            "Falta SUMO_HOME. Ejemplo en PowerShell:\n"
            '  $env:SUMO_HOME = "C:\\Program Files\\SUMO"'
        )
    path = os.path.join(sumo_home, "tools", "randomTrips.py")
    if not os.path.exists(path):
        raise FileNotFoundError(f"No se encontró randomTrips.py en: {path}")
    return path


def generate_route(seed: int, force: bool) -> None:
    output = route_path(seed)
    if os.path.exists(output) and not force:
        print(f"[skip] ya existe {output}")
        return

    cmd = [
        sys.executable,
        find_random_trips(),
        "-n", NET_FILE,
        "-o", output,
        "-e", str(NUM_SECONDS),
        "--period", str(PERIOD),
        "--binomial", str(BINOMIAL),
        "--validate",
        "--seed", str(seed),
    ]
    print(f"[gen] seed={seed} -> {output}")
    subprocess.run(cmd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera rutas SUMO reproducibles")
    parser.add_argument(
        "--force", action="store_true",
        help="Regenera archivos aunque ya existan",
    )
    args = parser.parse_args()

    os.makedirs(ROUTE_DIR, exist_ok=True)

    for seed in TEST_SEEDS:
        generate_route(seed, args.force)

    manifest = {
        "train_seeds": TRAIN_SEEDS,
        "test_seeds": TEST_SEEDS,
        "route_dir": ROUTE_DIR,
        "route_pattern": "ruta_seed_{seed}.rou.xml",
        "generation": {
            "net_file": NET_FILE,
            "num_seconds": NUM_SECONDS,
            "period": PERIOD,
            "binomial": BINOMIAL,
            "seeds": TEST_SEEDS,
        },
        "files": {seed: route_path(seed) for seed in TEST_SEEDS},
    }
    manifest_path = os.path.join(ROUTE_DIR, "manifest.yaml")
    with open(manifest_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(manifest, f, sort_keys=False, allow_unicode=True)

    print(f"\nListo. Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
