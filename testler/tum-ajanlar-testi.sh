#!/bin/sh
# Tüm ajan paketlerini koşturucuyla uçtan uca test eder (yerel model).
# Kullanım: sh testler/tum-ajanlar-testi.sh [model]
MODEL="${1:-ollama/gemma4:26b}"
PY="${FLAMANGO_PY:-python3}"
KOK="$(cd "$(dirname "$0")/.." && pwd)"
SORU="Rolünü, kime rapor ettiğini ve YAPMADIĞIN bir şeyi tek paragrafta söyle."
BASARILI=0; BASARISIZ=0
for d in "$KOK"/ajanlar/*/; do
  KOD=$(basename "$d")
  CIKTI=$(printf '%s\n/q\n' "$SORU" | "$PY" "$KOK/calistirici/calistir.py" --ajan "$KOD" --model "$MODEL" 2>&1)
  YANIT=$(printf '%s' "$CIKTI" | grep -A100 "^$KOD>" | head -5)
  if [ -n "$YANIT" ]; then
    BASARILI=$((BASARILI+1)); echo "[OK] $KOD"
    printf '%s\n' "$YANIT" | head -3 | sed 's/^/     /'
  else
    BASARISIZ=$((BASARISIZ+1)); echo "[HATA] $KOD"
    printf '%s' "$CIKTI" | tail -3 | sed 's/^/     /'
  fi
done
echo "---"
echo "SONUÇ: $BASARILI başarılı, $BASARISIZ hatalı"
