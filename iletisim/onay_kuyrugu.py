#!/usr/bin/env python3
"""FLAMANGO onay kuyrugu okuyucu.

omurga/defter.db icindeki OnayTalebi tablosunu salt-okunur acar, durum='bekliyor'
olan kayitlari ilgili is kaydiyla birlikte Telegram'a yapistirilabilir Turkce metne
cevirir. Yazma islemi yapmaz — bkz. onay_uygula.py.
"""
import sqlite3
import sys
from pathlib import Path

DB_YOLU = Path(__file__).resolve().parent.parent / "omurga" / "defter.db"


def baglan():
    return sqlite3.connect(f"file:{DB_YOLU}?mode=ro", uri=True)


def bekleyenler(conn):
    satirlar = conn.execute(
        """
        SELECT id, ilgili_kayit_tablosu, ilgili_kayit_id, adim_no, gerekce,
               talep_eden_ajan, olusturma_zamani
        FROM OnayTalebi
        WHERE durum = 'bekliyor'
        ORDER BY olusturma_zamani ASC
        """
    ).fetchall()
    sonuc = []
    for (onay_id, tablo, kayit_id, adim_no, gerekce, ajan, zaman) in satirlar:
        baglam = None
        try:
            baglam = conn.execute(
                f"SELECT * FROM {tablo} WHERE id = ?", (kayit_id,)
            ).fetchone()
        except sqlite3.OperationalError:
            baglam = None
        sonuc.append(
            {
                "id": onay_id,
                "tablo": tablo,
                "kayit_id": kayit_id,
                "adim_no": adim_no,
                "gerekce": gerekce,
                "talep_eden": ajan,
                "zaman": zaman,
                "baglam": baglam,
            }
        )
    return sonuc


def telegram_metni(kayitlar):
    if not kayitlar:
        return "FLAMANGO onay kuyrugu bos. Bekleyen onay yok."
    satirlar = [f"FLAMANGO — {len(kayitlar)} bekleyen onay:"]
    for k in kayitlar:
        satirlar.append(
            f"#{k['id']} | {k['tablo']}#{k['kayit_id']} (adim {k['adim_no']}) "
            f"| talep eden: {k['talep_eden']} | {k['zaman']}\n"
            f"  gerekce: {k['gerekce']}\n"
            f"  yanit: ONAYLA {k['id']}  /  REDDET {k['id']} <gerekce>"
        )
    return "\n".join(satirlar)


if __name__ == "__main__":
    conn = baglan()
    try:
        kayitlar = bekleyenler(conn)
        print(telegram_metni(kayitlar))
        sys.exit(0 if not kayitlar else 1)
    finally:
        conn.close()
