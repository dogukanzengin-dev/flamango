#!/usr/bin/env python3
"""FLAMANGO onay kuyrugu yazicisi.

Kurucu'nun onay kanalinda verdigi "ONAYLA <id>" / "REDDET <id> <gerekce>" yanitini
omurga/defter.db'ye isler. Karar veren HER ZAMAN 'Kurucu' sabitidir (schema.sql,
OnayTalebi.karar_veren yorumu) — bu script D disinda kimseye karar yetkisi
vermez, sadece Kurucu'nun onay kanalinda yazdigi metni deftere gecirir.

Kullanim:
  python3 onay_uygula.py onayla <onay_id>
  python3 onay_uygula.py reddet <onay_id> "<gerekce metni>"
"""
import sqlite3
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

DB_YOLU = Path(__file__).resolve().parent.parent / "omurga" / "defter.db"
TR_TZ = timezone(timedelta(hours=3))


def simdi_iso():
    return datetime.now(TR_TZ).isoformat(timespec="seconds")


def uygula(karar, onay_id, gerekce=None):
    if karar not in ("onayla", "reddet"):
        raise ValueError("karar 'onayla' ya da 'reddet' olmali")
    if karar == "reddet" and not gerekce:
        raise ValueError("reddet icin gerekce zorunlu")

    conn = sqlite3.connect(DB_YOLU)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        satir = conn.execute(
            "SELECT durum, ilgili_kayit_tablosu, ilgili_kayit_id FROM OnayTalebi WHERE id = ?",
            (onay_id,),
        ).fetchone()
        if satir is None:
            raise ValueError(f"OnayTalebi #{onay_id} bulunamadi")
        mevcut_durum, tablo, kayit_id = satir
        if mevcut_durum != "bekliyor":
            raise ValueError(
                f"OnayTalebi #{onay_id} zaten '{mevcut_durum}' — tekrar islenemez"
            )

        yeni_durum = "onaylandi" if karar == "onayla" else "reddedildi"
        zaman = simdi_iso()
        conn.execute(
            """
            UPDATE OnayTalebi
            SET durum = ?, karar_veren = 'Kurucu', karar_zamani = ?
            WHERE id = ?
            """,
            (yeni_durum, zaman, onay_id),
        )
        # NOT: AjanEylemi.ajan_kod, Ajan(kod) FK'sine bagli ve 'Kurucu' orada bir satir
        # degil (Ajan tablosu yalnizca yapay zeka ajanlarini tutar, D bir ajan degil).
        # Bu yuzden Kurucu'nun karari icin ayrica AjanEylemi satiri ACILMAZ — OnayTalebi
        # zaten karar_veren='Kurucu' + karar_zamani + durum ile tam denetim izini tasiyor,
        # ikinci bir kayit cift kaynak yaratirdi. Ilk yazimda AjanEylemi'ne 'Kurucu' ile
        # satir eklenmeye calisilmis, test sirasinda FK ihlaliyle patladigi icin
        # kaldirildi (bkz. ILERLEME.md 04:30 turu).
        if gerekce:
            conn.execute(
                "UPDATE OnayTalebi SET gerekce = gerekce || ' | D reddi: ' || ? WHERE id = ? AND durum = 'reddedildi'",
                (gerekce, onay_id),
            )
        conn.commit()
        return yeni_durum, tablo, kayit_id
    finally:
        conn.close()


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    karar_arg = sys.argv[1]
    onay_id_arg = int(sys.argv[2])
    gerekce_arg = sys.argv[3] if len(sys.argv) > 3 else None
    try:
        yeni_durum, tablo, kayit_id = uygula(karar_arg, onay_id_arg, gerekce_arg)
        print(f"OnayTalebi #{onay_id_arg} -> {yeni_durum} ({tablo}#{kayit_id})")
    except ValueError as e:
        print(f"HATA: {e}")
        sys.exit(1)
