# -*- coding: utf-8 -*-
"""Prepara la carpeta (y opcionalmente el ZIP) del depósito Zenodo del manuscrito 9639.

Uso recomendado desde la raíz de MARL-Unificado:

    # Ver qué se incluiría y cuánto ocuparía, sin copiar archivos
    python DOCUMENTO/revision_9639/zenodo/preparar_paquete.py --dry-run

    # Copiar el paquete a una carpeta externa al repositorio
    python DOCUMENTO/revision_9639/zenodo/preparar_paquete.py \
        --dest C:/temp/MARL-Unificado_v1.0-revision-9639

    # Copiar y además empaquetar en ZIP
    python DOCUMENTO/revision_9639/zenodo/preparar_paquete.py \
        --dest C:/temp/MARL-Unificado_v1.0-revision-9639 \
        --zip C:/temp/MARL-Unificado_v1.0-revision-9639.zip

El paquete NO incluye los documentos internos de revisión ni los archivos
originales del manuscrito; sí incluye código, configuración, rutas, resultados
del protocolo corregido, modelos reutilizados de single/controles, estadísticas
y figuras. Algunas rutas locales de usuario se normalizan en la copia preparada.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import sys
import zipfile
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ZENODO = Path(__file__).resolve().parent

# Archivos sueltos de la raíz del repositorio que sí forman parte del depósito.
ROOT_FILES = [
    "control_de_trafico.py",
    "experimentos.py",
    "requirements.txt",
    "environment.yml",
    "GUIA_REVISION.md",
]

# Archivos de soporte del depósito que se copian en la raíz del paquete.
PACKAGE_FILES = {
    ZENODO / "README.md": "README.md",
    ZENODO / "CITATION.cff": "CITATION.cff",
    ZENODO / "metadata_zenodo.json": "metadata_zenodo.json",
}

TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".txt", ".json", ".cff"}
SKIP_DIR_NAMES = {"__pycache__", "_logs", "_tasks", "_rows", ".git"}


def iter_files(base: Path, skip_names: set[str] | None = None, suffixes: set[str] | None = None):
    if not base.exists():
        return
    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIR_NAMES for part in path.parts):
            continue
        if path.name in (skip_names or set()):
            continue
        if suffixes is not None and path.suffix.lower() not in suffixes:
            continue
        yield path


def selection():
    """Devuelve una lista ordenada de (origen, ruta_relativa_destino)."""
    items: list[tuple[Path, str]] = []

    for rel in ROOT_FILES:
        src = ROOT / rel
        if not src.exists():
            raise FileNotFoundError(f"No existe el archivo esperado: {src}")
        items.append((src, rel))

    # Código de apoyo (solo .py del primer nivel de scripts/)
    for p in iter_files(ROOT / "scripts", suffixes={".py"}):
        if p.parent != ROOT / "scripts":
            continue
        items.append((p, f"scripts/{p.name}"))

    # Configuración e infraestructura de simulación
    for p in iter_files(ROOT / "configs"):
        items.append((p, f"configs/{p.relative_to(ROOT / 'configs').as_posix()}"))
    for p in iter_files(ROOT / "interseccion"):
        items.append((p, f"interseccion/{p.relative_to(ROOT / 'interseccion').as_posix()}"))

    # Resultados del protocolo corregido (multi reentrenado + consolidado + estadísticas)
    fix = ROOT / "output" / "experimentos_fase_corregida"
    for name in (
        "resultados_consolidados.csv",
        "resultados.csv",
        "manifest.yaml",
        "comparacion_interna_multi.csv",
        "comparacion_interna_multi_resumen.csv",
    ):
        src = fix / name
        if src.exists():
            items.append((src, f"output/experimentos_fase_corregida/{name}"))
    for p in iter_files(fix / "estadisticas"):
        items.append(
            (p, f"output/experimentos_fase_corregida/estadisticas/{p.relative_to(fix / 'estadisticas').as_posix()}")
        )
    for sub in sorted(fix.glob("multi__*")):
        if sub.is_dir():
            for p in iter_files(sub):
                items.append(
                    (p, f"output/experimentos_fase_corregida/{sub.name}/{p.relative_to(sub).as_posix()}")
                )

    # Resultados reutilizados: single (arquitectura centralizada) y controles
    old = ROOT / "output" / "experimentos"
    for sub in sorted(old.glob("single__*")) + sorted(old.glob("baseline__*")):
        if sub.is_dir():
            for p in iter_files(sub):
                items.append((p, f"output/experimentos/{sub.name}/{p.relative_to(sub).as_posix()}"))

    # Diagnóstico auxiliar de la recompensa de presión invertida
    diag = ROOT / "output" / "_diag_presion_invertida"
    for p in iter_files(diag):
        items.append((p, f"output/_diag_presion_invertida/{p.relative_to(diag).as_posix()}"))

    # Figuras y nota técnica (solo resultados; no se incluye el manuscrito)
    res = ROOT / "DOCUMENTO" / "resultados"
    for sub_name in ("figuras_publicacion", "figuras_fase_corregida"):
        sub = res / sub_name
        for p in iter_files(sub):
            items.append((p, f"DOCUMENTO/resultados/{sub_name}/{p.relative_to(sub).as_posix()}"))
    nota = res / "nota_presion.md"
    if nota.exists():
        items.append((nota, "DOCUMENTO/resultados/nota_presion.md"))

    # README, CITATION y metadatos del depósito en la raíz del paquete
    for src, rel in PACKAGE_FILES.items():
        if not src.exists():
            raise FileNotFoundError(f"Falta archivo de soporte del depósito: {src}")
        items.append((src, rel))

    # Deduplicar conservando orden
    unique = OrderedDict()
    for src, rel in items:
        unique[(src.resolve(), rel)] = (src, rel)
    return list(unique.values())


def sanitize_text(text: str, rel: str) -> str:
    """Normaliza rutas personales/locales en la copia del paquete."""
    if rel.endswith("manifest.yaml") and "experimentos_fase_corregida" in rel:
        text = re.sub(
            r"(?m)^(\s*path:\s*).*?configs[\\/]+experimento_estadistico\.yaml\s*$",
            r"\1configs/experimento_estadistico.yaml",
            text,
        )
    replacements = [
        (
            r"C:\Users\Joaco\miniconda3-pbe\envs\traffic-rl\python.exe",
            "python",
        ),
        (
            "C:\\Users\\Joaco\\Documents\\Control Semaforico Multi-agente\\MARL-Unificado\\",
            "",
        ),
        (
            "C:\\Users\\Joaco\\Documents\\Control Semaforico Multi-agente\\MARL-Unificado",
            ".",
        ),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    text = text.replace("C:/Users/Joaco/", "C:/Users/<usuario>/")
    text = re.sub(r"(?i)[A-Z]:\\Users\\Joaco\\", r"C:\\Users\\<usuario>\\", text)
    return text


def patch_config_text(text: str, rel: str) -> str:
    if rel == "configs/evaluar_modelo.yaml":
        text = text.replace(
            "output/experimentos/multi__",
            "output/experimentos_fase_corregida/multi__",
        )
    return text


def prepare_text_for(src: Path, rel: str) -> bytes | None:
    """Devuelve bytes modificados si hay que transformar; None si se copia tal cual."""
    es_texto = src.suffix.lower() in TEXT_SUFFIXES or rel == "configs/evaluar_modelo.yaml"
    if not es_texto:
        return None
    try:
        text = src.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        try:
            text = src.read_text(encoding="utf-8-sig")
        except Exception:
            return None
    new = sanitize_text(text, rel)
    new = patch_config_text(new, rel)
    if new == text:
        return None
    return new.encode("utf-8")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, help="Carpeta de destino del paquete (debe estar fuera de la raíz del repo).")
    parser.add_argument("--zip", type=Path, help="Ruta opcional del ZIP a crear.")
    parser.add_argument("--dry-run", action="store_true", help="Solo muestra el inventario y el tamaño estimado.")
    parser.add_argument("--force", action="store_true", help="Permite usar una carpeta --dest existente y vaciarla.")
    args = parser.parse_args(argv)

    items = selection()
    total_bytes = sum(src.stat().st_size for src, _ in items)

    # Resumen por bloque de primer/segundo nivel
    groups: dict[str, list[int]] = {}
    for src, rel in items:
        key = rel.split("/")[0]
        if key == "output" and rel.count("/") >= 2:
            key = "/".join(rel.split("/")[:2])
        if key == "DOCUMENTO" and rel.count("/") >= 3:
            key = "/".join(rel.split("/")[:3])
        groups.setdefault(key, [0, 0])
        groups[key][0] += 1
        groups[key][1] += src.stat().st_size

    print(f"Archivos a incluir: {len(items)}")
    print(f"Tamaño sin comprimir: {total_bytes / 1e6:.1f} MB ({total_bytes:,} bytes)")
    print("\nResumen por bloque:")
    for key in sorted(groups):
        n, size = groups[key]
        print(f"  {key:<45} {n:>5} archivos  {size / 1e6:>8.1f} MB")

    print("\nArchivos de control:")
    for src, rel in items:
        if rel in ("README.md", "CITATION.cff", "metadata_zenodo.json", "configs/evaluar_modelo.yaml", "output/experimentos_fase_corregida/manifest.yaml"):
            print(f"  {rel}  <-  {src.relative_to(ROOT)}")

    if args.dry_run:
        print("\nModo --dry-run: no se escribió ningún archivo.")
        return 0

    if args.dest is None:
        parser.error("Debe indicar --dest (o usar --dry-run).")
    dest = args.dest.resolve()
    if dest.exists():
        if not dest.is_dir():
            parser.error(f"--dest existe y no es una carpeta: {dest}")
        if any(dest.iterdir()):
            if not args.force:
                parser.error(f"--dest no está vacía: {dest}. Use --force para vaciarla.")
            shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)

    manifest_rows = []
    transformed = []
    for src, rel in items:
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        modified = prepare_text_for(src, rel)
        if modified is None:
            shutil.copy2(src, out)
        else:
            out.write_bytes(modified)
            transformed.append(rel)
        manifest_rows.append((rel, out.stat().st_size, sha256_file(out)))

    manifest_path = dest / "MANIFEST_SHA256.csv"
    manifest_path.write_text(
        "ruta,bytes,sha256\n"
        + "".join(f'"{rel}",{size},{digest}\n' for rel, size, digest in sorted(manifest_rows)),
        encoding="utf-8",
    )
    print(f"\nPaquete copiado en: {dest}")
    print(f"Archivos escritos: {len(manifest_rows)} + MANIFEST_SHA256.csv")
    print("Archivos de texto normalizados/parcheados en la copia:")
    for rel in transformed:
        print(f"  - {rel}")

    if args.zip:
        zip_path = args.zip.resolve()
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        if zip_path.exists():
            zip_path.unlink()
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for path in sorted(dest.rglob("*")):
                if path.is_file():
                    arcname = f"{dest.name}/{path.relative_to(dest).as_posix()}"
                    zf.write(path, arcname)
        print(f"ZIP creado: {zip_path} ({zip_path.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
