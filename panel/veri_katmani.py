"""
FLAMANGO izleme paneli — veri okuma katmani.

Amac: omurga/defter.db'yi salt-okunur (read-only URI) actip, panelin ihtiyac
duydugu goruntuyu (Ajan.durum sabit alan degil, IsKaydi/OnayTalebi'nden TURETILIR)
tek bir JSON'a cevirmek. süreç kuralı gereği Aciklamasi: "gercek veriden beslensin, sahte veri
degil" — bu modul yalnizca defter.db okur, kendi veri uretmez.

Durum turetme kurali (schema.sql'e yeni alan eklemeden, ayri karar):
  1) Ajan.durum = 'pasif'                                  -> "emekli"
  2) OnayTalebi(talep_eden_ajan=kod, durum='bekliyor') var  -> "onay bekliyor"
  3) IsKaydi(atanan_rol=kod, durum='yapiliyor') var          -> "calisiyor"
  4) aksi halde                                              -> "bosta"
Bu sira onemlidir: bir ajanin hem acik onay talebi hem yapiliyor isi olabilir,
onay bekleme insan gecikmesini gosterdigi icin once o gosterilir.
"""

import sqlite3
from pathlib import Path

DEFTER_YOLU = Path(__file__).resolve().parent.parent / "omurga" / "defter.db"


def _baglan(defter_yolu=DEFTER_YOLU):
    uri = f"file:{defter_yolu}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _durum_turet(conn, ajan_kod, ajan_durum):
    if ajan_durum == "pasif":
        return "emekli", None
    onay = conn.execute(
        "SELECT id, ilgili_kayit_tablosu, ilgili_kayit_id, gerekce "
        "FROM OnayTalebi WHERE talep_eden_ajan = ? AND durum = 'bekliyor' "
        "ORDER BY olusturma_zamani DESC LIMIT 1",
        (ajan_kod,),
    ).fetchone()
    if onay:
        return "onay bekliyor", dict(onay)
    isk = conn.execute(
        "SELECT id, baslik, proje_id FROM IsKaydi "
        "WHERE atanan_rol = ? AND durum = 'yapiliyor' "
        "ORDER BY son_degisim_zamani DESC LIMIT 1",
        (ajan_kod,),
    ).fetchone()
    if isk:
        return "calisiyor", dict(isk)
    return "bosta", None


def ajan_listesi(conn=None):
    kapat = conn is None
    conn = conn or _baglan()
    try:
        sonuc = []
        for row in conn.execute("SELECT kod, ad, durum FROM Ajan ORDER BY kod"):
            durum, detay = _durum_turet(conn, row["kod"], row["durum"])
            sonuc.append(
                {
                    "kod": row["kod"],
                    "ad": row["ad"],
                    "durum": durum,
                    "aktif_is": detay,
                }
            )
        return sonuc
    finally:
        if kapat:
            conn.close()


def is_devir_zinciri(is_id, conn=None):
    """Bir IsKaydi.id icin AjanEylemi kayitlarindan zaman sirali devir zinciri."""
    kapat = conn is None
    conn = conn or _baglan()
    try:
        rows = conn.execute(
            "SELECT ajan_kod, eylem_zamani, eylem_turu, aciklama FROM AjanEylemi "
            "WHERE ilgili_kayit_tablosu = 'IsKaydi' AND ilgili_kayit_id = ? "
            "ORDER BY eylem_zamani ASC",
            (is_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        if kapat:
            conn.close()


def son_eylemler(limit=20, conn=None):
    kapat = conn is None
    conn = conn or _baglan()
    try:
        rows = conn.execute(
            "SELECT ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, "
            "ilgili_kayit_id, aciklama FROM AjanEylemi "
            "ORDER BY eylem_zamani DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        if kapat:
            conn.close()


def onay_bekleyenler(conn=None):
    kapat = conn is None
    conn = conn or _baglan()
    try:
        rows = conn.execute(
            "SELECT id, ilgili_kayit_tablosu, ilgili_kayit_id, adim_no, gerekce, "
            "talep_eden_ajan, olusturma_zamani FROM OnayTalebi "
            "WHERE durum = 'bekliyor' ORDER BY olusturma_zamani ASC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        if kapat:
            conn.close()


def anlik_goruntu(defter_yolu=DEFTER_YOLU):
    """Panelin ihtiyac duydugu her seyi tek JSON'a toplar (tek sorgu turu = tutarli goruntu)."""
    conn = _baglan(defter_yolu)
    try:
        return {
            "ajanlar": ajan_listesi(conn),
            "son_eylemler": son_eylemler(conn=conn),
            "onay_bekleyenler": onay_bekleyenler(conn=conn),
        }
    finally:
        conn.close()


if __name__ == "__main__":
    import json

    print(json.dumps(anlik_goruntu(), ensure_ascii=False, indent=2))
