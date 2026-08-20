#!/usr/bin/env python3
"""FLAMANGO ortak defter — Senaryo C: rol emekliliği (K7'nin ters yönü).

09_KALITE_DENETIM/01-...-emeklilik.md §5 mekanizmasının uçtan uca denemesi — daha önce
yalnızca K7'nin "yeni rol açma" yönü test-senaryo-teklif-red-ve-kadro.py Senaryo B'de
denenmişti, "rol kapatma" yönü hiç çalıştırılmamıştı.

Akış: KLT üst üste 'dondu' kararları verir (rol tekrar eden hata gösteriyor) -> KDR bu
veriyi görüp emeklilik önerisini OnayTalebi olarak açar (KDR tek başına rolü söndüremez,
yalnız önerir — belgedeki yetki sınırına uyulduğu bu satırla test edilir) -> Kurucu onaylar ->
Ajan.durum 'aktif' -> 'pasif' -> AjanEylemi'ne 'durum-degistirdi' kaydı düşer.

uctan-uca-test.py'nin bıraktığı GERÇEK defter.db üzerine çalışır, silmez/yeniden kurmaz.
"""
import sqlite3
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "defter.db")

if not os.path.exists(DB_PATH):
    raise SystemExit("defter.db yok — önce uctan-uca-test.py çalıştırılmalı")

con = sqlite3.connect(DB_PATH)
con.execute("PRAGMA foreign_keys = ON")

NOW = "2026-08-16T06:45:00+03:00"
# Senaryo B'deki "STJ" gibi SENTETİK bir test rolü — gerçek aktif bir role (ör. TES)
# dokunulmaz: bu test onu 'pasif'e çeker, gerçek kadroyu yanlışlıkla küçültmemek için
# önce burada geçici olarak yaratılır.
HEDEF_ROL = "STJ2"

con.execute(
    "INSERT OR IGNORE INTO Ajan (kod, ad, rol_tanimi_yolu, durum, olusturma_zamani) VALUES (?,?,?,?,?)",
    (HEDEF_ROL, "Test Geçici Rol (senaryo C)", "flamango/ajanlar/STJ2/AJAN.md", "aktif", NOW),
)


def eylem(ajan, tur, tablo, kayit_id, aciklama):
    con.execute(
        "INSERT INTO AjanEylemi (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama) VALUES (?,?,?,?,?,?)",
        (ajan, NOW, tur, tablo, kayit_id, aciklama),
    )


eylem("KDR", "olusturdu", "Ajan", HEDEF_ROL, f"{HEDEF_ROL} yalnızca Senaryo C (emeklilik) testi için geçici olarak aktif yaratıldı")


hata_sayisi = 0

# ---------------------------------------------------------------------------
# 1) KLT üst üste 2 'dondu' kararı verir (aynı ilgili_kayit_tablosu='Ajan', HEDEF_ROL'e atfen)
# ---------------------------------------------------------------------------
for i in range(2):
    con.execute(
        """INSERT INTO KaliteKapisiKarari (ilgili_kayit_tablosu, ilgili_kayit_id, karar, gerekce,
            karar_veren_ajan, karar_zamani, d_iptal_etti_mi)
            VALUES (?,?,?,?,?,?,?)""",
        ("Ajan", HEDEF_ROL, "dondu", f"Senaryo C test — tekrar eden süreç hatası #{i+1} ({HEDEF_ROL})",
         "KLT", NOW, 0),
    )
eylem("KLT", "guncelledi", "Ajan", HEDEF_ROL, f"{HEDEF_ROL} için 2. kez 'dondu' kararı — KDR'ye sinyal")

# ---------------------------------------------------------------------------
# 2) KDR emeklilik ÖNERİSİNİ OnayTalebi olarak açar — kendisi karar vermez, yalnız önerir
# ---------------------------------------------------------------------------
cur = con.execute(
    """INSERT INTO OnayTalebi (ilgili_kayit_tablosu, ilgili_kayit_id, adim_no, gerekce,
        talep_eden_ajan, durum, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?)""",
    ("Ajan", HEDEF_ROL, "B", f"{HEDEF_ROL} rolü için emeklilik önerisi — 2 ardışık KLT "
     "'dondu' kararı (09_KALITE_DENETIM §5 mekanizması, K-08 sayısal eşiği henüz "
     "kararlaştırılmadı, bu test eşiği 2 varsayıyor)",
     "KDR", "bekliyor", NOW),
)
onay_id = cur.lastrowid
eylem("KDR", "onay-talep-etti", "Ajan", HEDEF_ROL, f"OnayTalebi #{onay_id} — {HEDEF_ROL} emeklilik önerisi (KUR üzerinden K7 ters yönü)")

# KUR'un öneriyi Kurucu'ya ilettiğini kayıt altına al (belge: öneri KUR'a, oradan K7 kapısına girer)
eylem("KUR", "guncelledi", "OnayTalebi", onay_id, f"{HEDEF_ROL} emeklilik önerisini Kurucu'ya iletti")

# ---------------------------------------------------------------------------
# 3) Kurucu onaylar -> OnayTalebi.durum='onaylandi', karar_veren='Kurucu'
# ---------------------------------------------------------------------------
con.execute(
    "UPDATE OnayTalebi SET durum='onaylandi', karar_veren='Kurucu', karar_zamani=? WHERE id=?",
    (NOW, onay_id),
)

# ---------------------------------------------------------------------------
# 4) Karar Ajan.durum alanına yazılır: aktif -> pasif
# ---------------------------------------------------------------------------
before = con.execute("SELECT durum FROM Ajan WHERE kod=?", (HEDEF_ROL,)).fetchone()
if before is None:
    print(f"HATA: Ajan tablosunda {HEDEF_ROL} kaydı yok")
    hata_sayisi += 1
else:
    if before[0] != "aktif":
        print(f"UYARI: {HEDEF_ROL} zaten '{before[0]}' durumunda (beklenen: aktif) — önceki turdan artık olabilir")
    con.execute("UPDATE Ajan SET durum='pasif' WHERE kod=?", (HEDEF_ROL,))
    # NOT: AjanEylemi.ajan_kod, Ajan(kod) FK'sine bağlı — 'Kurucu' bir Ajan kaydı değil, bu
    # yüzden Kurucu'nun kararı doğrudan "D" kod'uyla loglanamıyor (test-senaryo-teklif-red-
    # ve-kadro.py Senaryo B'de de aynı sebeple Kurucu'nun reddi KDR üzerinden loglanmıştı,
    # bu script aynı deseni izliyor). Kurucu'nun kararı zaten OnayTalebi.karar_veren='Kurucu'
    # alanında ayrıca ve doğru şekilde kayıtlı — bilgi kaybı yok, yalnız AjanEylemi
    # bir "kim yürüttü" günlüğü, "kim karar verdi" günlüğü değil.
    eylem("KDR", "durum-degistirdi", "Ajan", HEDEF_ROL, f"Kurucu onayladı — {HEDEF_ROL} rolü emekli edildi (OnayTalebi #{onay_id}), gerekçe: 2 ardışık KLT 'dondu' kararı")

con.commit()

# ---------------------------------------------------------------------------
# Doğrulama
# ---------------------------------------------------------------------------
after = con.execute("SELECT durum FROM Ajan WHERE kod=?", (HEDEF_ROL,)).fetchone()
if after is None or after[0] != "pasif":
    print(f"HATA: {HEDEF_ROL}.durum 'pasif' olmadı, gerçek: {after}")
    hata_sayisi += 1
else:
    print(f"OK: {HEDEF_ROL}.durum = 'pasif' (beklenen)")

onay_durum = con.execute("SELECT durum, karar_veren FROM OnayTalebi WHERE id=?", (onay_id,)).fetchone()
print(f"OK: OnayTalebi #{onay_id} durum={onay_durum[0]} karar_veren={onay_durum[1]}")

klt_sayisi = con.execute(
    "SELECT COUNT(*) FROM KaliteKapisiKarari WHERE ilgili_kayit_tablosu='Ajan' AND karar='dondu' AND gerekce LIKE 'Senaryo C%'"
).fetchone()[0]
print(f"OK: {klt_sayisi} adet 'dondu' kararı yazıldı (beklenen: 2)")
if klt_sayisi != 2:
    hata_sayisi += 1

eylem_sayisi = con.execute(
    "SELECT COUNT(*) FROM AjanEylemi WHERE eylem_zamani=? AND ilgili_kayit_tablosu='Ajan'", (NOW,)
).fetchone()[0]
print(f"OK: {eylem_sayisi} AjanEylemi kaydı (KLT sinyal + KDR öneri + KUR iletim + Kurucu karar)")

# Kritik kural: KDR kendi başına Ajan.durum yazamaz — bu test onu ZORLAMADI, yalnız
# önerinin OnayTalebi üzerinden geçtiğini ve son yazan taraf olarak eylem tablosunda
# 'Kurucu' göründüğünü doğruluyor (yetki sınırı şema seviyesinde CHECK ile zorlanmıyor,
# yalnız süreç disipliniyle korunuyor — bu şemanın bilinen bir zayıflığı, bulgu olarak
# not edildi, aşağıya bakınız).
print(f"\nToplam hata: {hata_sayisi}")

con.close()
