#!/usr/bin/env bash
set -euo pipefail

# Registra cada segundo el consumo de CPU/RAM de un contenedor Docker
# junto con el uso de GPU/VRAM/potencia de la GPU NVIDIA en un CSV.
# Ejecutar desde el HOST (fuera del contenedor).

if [ $# -lt 2 ]; then
  echo "Uso: $0 <nombre_contenedor> <salida.csv> [intervalo_seg=1]"
  echo "Ejemplo: $0 tfg_cuvslam workspace_ros2/bags/profile_cuvslam.csv 1"
  exit 1
fi

CONTAINER="$1"
OUT_CSV="$2"
INTERVAL="${3:-1}"

mkdir -p "$(dirname "$OUT_CSV")"

echo "timestamp_iso,elapsed_s,container,cpu_pct,mem_usage,gpu_util_pct,vram_used_mib,gpu_power_w" > "$OUT_CSV"

START_TS=$(date +%s)

cleanup() {
  echo ""
  echo "[OK] Perfilado detenido. Datos guardados en: $OUT_CSV"
  if [ -f "$OUT_CSV" ] && [ "$(wc -l < "$OUT_CSV")" -gt 1 ]; then
    awk -F',' 'NR>1 {
      n++;
      cpu+=$4; if ($4>max_cpu) max_cpu=$4;
      gpu+=$6; if ($6>max_gpu) max_gpu=$6;
      vram+=$7; if ($7>max_vram) max_vram=$7;
      pwr+=$8; if ($8>max_pwr) max_pwr=$8;
    } END {
      printf "Resumen (%d muestras):\n", n;
      printf "  CPU contenedor : media %.1f%% | pico %.1f%%\n", cpu/n, max_cpu;
      printf "  GPU util       : media %.1f%% | pico %.1f%%\n", gpu/n, max_gpu;
      printf "  VRAM usada     : media %.0f MiB | pico %.0f MiB\n", vram/n, max_vram;
      printf "  Potencia GPU   : media %.1f W | pico %.1f W\n", pwr/n, max_pwr;
    }' "$OUT_CSV"
  fi
  exit 0
}
trap cleanup INT TERM

echo "[INFO] Monitorizando '$CONTAINER' cada ${INTERVAL}s -> $OUT_CSV (pulsa Ctrl+C para terminar)"

while true; do
  NOW_ISO="$(date -Iseconds)"
  ELAPSED=$(( $(date +%s) - START_TS ))

  DOCKER_LINE="$(docker stats --no-stream --format '{{.CPUPerc}},{{.MemUsage}}' "$CONTAINER" 2>/dev/null || echo '0.00%,0B / 0B')"
  CPU_PCT="$(echo "$DOCKER_LINE" | cut -d',' -f1 | tr -d '%')"
  MEM_USAGE="$(echo "$DOCKER_LINE" | cut -d',' -f2 | awk '{print $1}')"

  GPU_LINE="$(nvidia-smi --query-gpu=utilization.gpu,memory.used,power.draw --format=csv,noheader,nounits 2>/dev/null | head -n 1 || echo '0, 0, 0')"
  GPU_UTIL="$(echo "$GPU_LINE" | awk -F',' '{gsub(/ /,"",$1); print $1}')"
  VRAM_MIB="$(echo "$GPU_LINE" | awk -F',' '{gsub(/ /,"",$2); print $2}')"
  GPU_PWR="$(echo "$GPU_LINE" | awk -F',' '{gsub(/ /,"",$3); print $3}')"

  echo "${NOW_ISO},${ELAPSED},${CONTAINER},${CPU_PCT},${MEM_USAGE},${GPU_UTIL},${VRAM_MIB},${GPU_PWR}" >> "$OUT_CSV"
  sleep "$INTERVAL"
done
