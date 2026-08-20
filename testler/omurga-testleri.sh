#!/bin/sh
# Ortak defter test zinciri — SIRALI çalışır (senaryolar birbirinin durumuna dayanır).
cd "$(dirname "$0")/../omurga" || exit 1
python3 uctan-uca-test.py || exit 1
for t in test-senaryo-gel-gelistirme.py test-senaryo-teslim-fatura-klt.py \
         test-senaryo-dvo-guvenlik.py test-senaryo-pz-firsat.py \
         test-senaryo-kur-politika.py test-senaryo-teklif-red-ve-kadro.py \
         test-senaryo-huk-sozlesme.py test-senaryo-kdr-performans.py \
         test-senaryo-rol-emeklilik.py; do
  echo "== $t"
  python3 "$t" || exit 1
done
echo "=== OMURGA TESTLERİ: TAMAMI GEÇTİ ==="
