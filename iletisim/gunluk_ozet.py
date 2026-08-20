#!/usr/bin/env python3
"""FLAMANGO gunluk ozet.

Aşama 12 (00-SABAH-OZETI.md) el yaziyla yazilan bir belge; bu script onun
sayisal girdisini otomatikleştirir — omurga/defter.db'den o gunun hareketini
ve bekleyen onaylari cikarip onay kanalina yapistirilabilir kisa bir metin uretir.
Salt-okunur; hicbir kayit degistirmez.
"""
import sqlite3
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

from onay_kuyrugu import DB_YOLU, baglan, bekleyenler

TR_TZ = timezone(timedelta(hours=3))

TAKIP_TABLOLARI = [
    "Firsat", "Gorusme", "Kapsam", "Teklif", "Sozlesme",
    "Proje", "IsKaydi", "Test", "Teslim", "Fatura", "Tahsilat",
]


def bugun_damgasi():
    return datetime.now(TR_TZ).strftime("%Y-%m-%d")


def gunluk_hareket(conn, gun):
    sonuc = {}
    for tablo in TAKIP_TABLOLARI:
        try:
            n = conn.execute(
                f"SELECT COUNT(*) FROM {tablo} WHERE olusturma_zamani LIKE ?",
                (f"{gun}%",),
            ).fetchone()[0]
        except sqlite3.OperationalError:
            n = 0
        if n:
            sonuc[tablo] = n
    return sonuc


def ozet_metni():
    gun = bugun_damgasi()
    conn = baglan()
    try:
        hareket = gunluk_hareket(conn, gun)
        bekleyen = bekleyenler(conn)
        satirlar = [f"FLAMANGO gunluk ozet — {gun}"]
        if hareket:
            satirlar.append("Bugun deftere yazilanlar:")
            for tablo, n in hareket.items():
                satirlar.append(f"  {tablo}: {n}")
        else:
            satirlar.append("Bugun deftere yeni kayit girmedi.")
        satirlar.append(f"Bekleyen onay: {len(bekleyen)}")
        for k in bekleyen:
            satirlar.append(f"  #{k['id']} {k['tablo']}#{k['kayit_id']} — {k['gerekce']}")
        return "\n".join(satirlar)
    finally:
        conn.close()


if __name__ == "__main__":
    print(ozet_metni())
