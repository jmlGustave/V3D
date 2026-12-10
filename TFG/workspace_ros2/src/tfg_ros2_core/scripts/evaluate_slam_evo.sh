#!/usr/bin/env bash
set -euo pipefail

# Backend sin ventana para que matplotlib guarde los .png dentro de Docker
export MPLBACKEND=Agg

if [ $# -lt 3 ]; then
  echo "Uso: $0 <gt.tum> <output_dir> <est1.tum> [est2.tum ...]"
  exit 1
fi

GT_FILE="$1"
OUT_DIR="$2"
shift 2
EST_FILES=("$@")

if [ ! -f "$GT_FILE" ]; then
  echo "[ERROR] No existe el fichero ground truth: $GT_FILE" >&2
  exit 1
fi

for EST in "${EST_FILES[@]}"; do
  if [ ! -f "$EST" ]; then
    echo "[ERROR] No existe el fichero de trayectoria estimada: $EST" >&2
    exit 1
  fi
done

mkdir -p "$OUT_DIR"

APE_ZIPS=()
RPE_ZIPS=()

for EST in "${EST_FILES[@]}"; do
  NAME="$(basename "$EST" .tum)"
  APE_ZIP="$OUT_DIR/${NAME}_ape.zip"
  RPE_ZIP="$OUT_DIR/${NAME}_rpe.zip"
  rm -f "$APE_ZIP" "$RPE_ZIP"

  echo "=== Evaluando APE (SE3, sin reescalado) para: $NAME ==="
  evo_ape tum "$GT_FILE" "$EST" \
    -a --t_max_diff 0.05 \
    --save_results "$APE_ZIP" \
    --save_plot "$OUT_DIR/${NAME}_ape.png" \
    --no_warnings

  echo "=== Evaluando RPE (delta 1.0 m) para: $NAME ==="
  evo_rpe tum "$GT_FILE" "$EST" \
    -a --delta 1.0 --delta_unit m --t_max_diff 0.05 \
    --save_results "$RPE_ZIP" \
    --save_plot "$OUT_DIR/${NAME}_rpe.png" \
    --no_warnings

  APE_ZIPS+=("$APE_ZIP")
  RPE_ZIPS+=("$RPE_ZIP")
done

rm -f "$OUT_DIR/tabla_ape.csv" "$OUT_DIR/tabla_rpe.csv"

echo "=== Generando tablas comparativas CSV ==="
evo_res "${APE_ZIPS[@]}" --use_filenames --save_table "$OUT_DIR/tabla_ape.csv" --no_warnings
evo_res "${RPE_ZIPS[@]}" --use_filenames --save_table "$OUT_DIR/tabla_rpe.csv" --no_warnings

echo "=== Generando gráfica cenital (XY) comparativa ==="
evo_traj tum "${EST_FILES[@]}" --ref="$GT_FILE" \
  -a --t_max_diff 0.05 --plot_mode=xy \
  --save_plot "$OUT_DIR/trayectorias_xy.png" \
  --no_warnings

echo "[OK] Evaluación completada en: $OUT_DIR"
