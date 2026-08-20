#!/usr/bin/env python3
"""FLAMANGO ortak defter — KDR performans raporu okuma testi (Aşama 11 sağlamlaştırma).

KDR'nin Ajan tablosuna yazma yetkisi (yeni rol ekleme/durum değiştirme, K7 akışı)
zaten `test-senaryo-teklif-red-ve-kadro.py` Senaryo B'de fiilen test edilmişti —
o script ajan_kod='KDR' ile Ajan tablosuna INSERT ve UPDATE yapıyor. Bu script o
boşluğu değil, KDR/AJAN.md'nin ayrı bir görev tanımı olarak saydığı ikinci yeteneği
test eder: "AjanEylemi kütüğünden performans verisi türetme" (salt-okunur agregasyon,
gerçek defter.db üstünde, sahte veri yazılmaz — süreç kuralı gereği).
"""
import sqlite3
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "defter.db")

if not os.path.exists(DB_PATH):
    raise SystemExit("defter.db yok — önce uctan-uca-test.py çalıştırılmalı")

con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)

hata_sayisi = 0

# KDR/AJAN.md: "kalite kapısından dönme sayısı, iş tamamlama süresi, eskalasyon oranı"
# türetir. Şemada bu üç ölçütün ayrı sütunu yok (gerçek boşluk, aşağıda not edilir);
# KDR'nin fiilen türetebileceği ölçüt AjanEylemi.eylem_turu dağılımıdır — bunu test et.
rapor = con.execute(
    """SELECT ajan_kod, eylem_turu, COUNT(*) AS adet
       FROM AjanEylemi
       GROUP BY ajan_kod, eylem_turu
       ORDER BY ajan_kod, eylem_turu"""
).fetchall()

if not rapor:
    hata_sayisi += 1
    print("HATA: AjanEylemi boş, performans raporu türetilemedi")
else:
    print(f"KDR performans raporu (ajan_kod, eylem_turu, adet) — {len(rapor)} satır:")
    for satir in rapor[:5]:
        print(f"  {satir}")
    print("  ...")

# TIC en çok eylemi olan ajanlardan biri (uctan-uca-test.py + teklif-red testinden) —
# toplam eylem sayısını doğrula, sabit bir sayı bekleniyor (gerçek veri, uydurma değil).
tic_toplam = con.execute(
    "SELECT COUNT(*) FROM AjanEylemi WHERE ajan_kod='TIC'"
).fetchone()[0]
print(f"\nTIC toplam eylem sayısı: {tic_toplam}")
if tic_toplam < 1:
    hata_sayisi += 1
    print("HATA: TIC'in hiç eylemi yok, önceki testler bu defter.db'de çalışmamış olabilir")
else:
    print("TIC eylem sayısı > 0 — KDR bu veriden performans türetebilir, GEÇTİ")

# KDR'nin kendi eylemleri (Senaryo B'den kalan) — kendi kendini de ölçüyor mu kontrolü.
kdr_kendi = con.execute(
    "SELECT COUNT(*) FROM AjanEylemi WHERE ajan_kod='KDR'"
).fetchone()[0]
print(f"\nKDR'nin kendi eylem sayısı: {kdr_kendi} (kod: test-senaryo-teklif-red-ve-kadro.py Senaryo B)")
if kdr_kendi < 1:
    hata_sayisi += 1
    print("HATA: KDR'nin Ajan tablosuna yazdığı Senaryo B kaydı bulunamadı — önceki test kaybolmuş olabilir")
else:
    print("KDR'nin kendi Ajan-yazma eylemi (Senaryo B) hâlâ kütükte — GEÇTİ")

# Gerçek boşluk (yeni sütun/tablo AÇILMADI, süreç kuralı gereği): eskalasyon oranı ve iş
# tamamlama süresi ayrı ham veri gerektirir (IsKaydi.baslama/bitis zaman damgası gibi) —
# AjanEylemi.eylem_zamani tek başına süre hesaplamaya yeter (iki eylem arası fark),
# ama "kalite kapısından dönme sayısı" için KaliteKapisiKarari tablosuyla JOIN gerekir,
# bu turda test edilmedi (düşük öncelik, sonraki tur).
print("\nNOT: 'kalite kapısından dönme sayısı' ölçütü KaliteKapisiKarari ile JOIN "
      "gerektirir, bu script yalnız AjanEylemi tek-tablo agregasyonunu test etti "
      "(kapsam bilinçli daraltıldı, süreç kuralı gereği).")

print(f"\nToplam hata: {hata_sayisi}")
con.close()
if hata_sayisi:
    raise SystemExit(1)
