#!/usr/bin/env python3
"""FLAMANGO ortak defter — ek uçtan uca senaryo testleri (Aşama 11 sağlamlaştırma).

uctan-uca-test.py'nin bıraktığı GERÇEK defter.db üzerine çalışır (yeniden kurmaz,
silmez) — aynı denetim izi ilkesiyle bu testin kayıtları da kalıcı bırakılır.

Senaryo A: Reddedilen teklif sonrası yeniden teklif (Teklif.surum alanı).
Senaryo B: K7 — yeni ajan rolü açma onayı (OnayTalebi.adim_no = 'B',
           ilgili_kayit_tablosu='Ajan'). Bu senaryo şemadaki bir tip uyuşmazlığını
           da ortaya çıkarır: adim_no INTEGER olarak tanımlı ama ana-is-akisi.md
           "Onay kapıları" tablosunda K7 harfle ('B') gösteriliyor; ilgili_kayit_id
           INTEGER ama Ajan tablosunun birincil anahtarı kod (TEXT). SQLite gevşek
           tipleme sayesinde ikisi de hatasız yazılıyor — ama bu güvenilir bir
           garanti değil, yalnız SQLite'a özgü bir davranış. Bulgu ILERLEME.md'ye
           işlendi, schema.sql yorumları güncellendi.
"""
import sqlite3
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "defter.db")

if not os.path.exists(DB_PATH):
    raise SystemExit("defter.db yok — önce uctan-uca-test.py çalıştırılmalı")

con = sqlite3.connect(DB_PATH)
con.execute("PRAGMA foreign_keys = ON")

NOW = "2026-08-16T04:50:00+03:00"


def eylem(ajan, tur, tablo, kayit_id, aciklama):
    con.execute(
        "INSERT INTO AjanEylemi (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama) VALUES (?,?,?,?,?,?)",
        (ajan, NOW, tur, tablo, kayit_id, aciklama),
    )


hata_sayisi = 0

# ---------------------------------------------------------------------------
# Senaryo A: reddedilen teklif -> yeniden teklif
# ---------------------------------------------------------------------------
cur = con.execute(
    """INSERT INTO Firsat (kaynak, temas_kisi, iletisim_bilgisi, ham_talep_metni, giris_tarihi,
        kanal, sektor, tahmini_butce_araligi, karar_verici, zaman_ufku, uygunluk_puani,
        durum, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
    ("referans", "Test Müşteri B Ltd.", "test-b@musteri.example", "SGK kesinti otomasyonu istiyoruz",
     NOW, "telefon", "mali-musavirlik", "100-200k TL", "Ortak", "2 ay", 7,
     "nitelikli", "SG", NOW),
)
firsat_id_b = cur.lastrowid
eylem("SG", "olusturdu", "Firsat", firsat_id_b, "Senaryo A test fırsatı (teklif red/yeniden)")

cur = con.execute(
    """INSERT INTO Kapsam (firsat_id, teslim_edilecekler, kapsam_disi, varsayimlar,
        adam_gun_tahmini, durum, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?,?)""",
    (firsat_id_b, "SGK TAKEP kesinti ekleme otomasyonu", "Muhasebe entegrasyonu kapsam dışı",
     "Mevcut takep-kesinti-api altyapısı referans alınır", 12, "onaylandi", "CM", NOW),
)
kapsam_id_b = cur.lastrowid
eylem("CM", "olusturdu", "Kapsam", kapsam_id_b, "Senaryo A test kapsamı")

# Teklif sürüm 1 — müşteriye gönderildi, sonra reddedildi
cur = con.execute(
    """INSERT INTO Teklif (kapsam_id, surum, kalemler, toplam, gecerlilik_suresi,
        odeme_plani, durum, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?,?,?)""",
    (kapsam_id_b, 1, "Kurulum + 3 ay retainer", 220000, "30 gün", "%50 peşin / %50 teslimde",
     "musteriye-gonderildi", "TIC", NOW),
)
teklif_v1_id = cur.lastrowid
eylem("TIC", "olusturdu", "Teklif", teklif_v1_id, "Teklif sürüm 1 müşteriye gönderildi")

con.execute(
    "UPDATE Teklif SET durum='reddedildi-musteri', son_degistiren='TIC', son_degisim_zamani=? WHERE id=?",
    (NOW, teklif_v1_id),
)
eylem("TIC", "durum-degistirdi", "Teklif", teklif_v1_id, "Müşteri reddetti — fiyat itirazı")

# Teklif sürüm 2 — aynı kapsam, revize fiyat
cur = con.execute(
    """INSERT INTO Teklif (kapsam_id, surum, kalemler, toplam, gecerlilik_suresi,
        odeme_plani, durum, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?,?,?)""",
    (kapsam_id_b, 2, "Kurulum + 3 ay retainer (kapsam daraltıldı)", 175000, "30 gün",
     "%50 peşin / %50 teslimde", "onay-bekliyor", "TIC", NOW),
)
teklif_v2_id = cur.lastrowid
eylem("TIC", "olusturdu", "Teklif", teklif_v2_id, "Teklif sürüm 2 — revize, Kurucu onayı bekleniyor")

cur = con.execute(
    """INSERT INTO OnayTalebi (ilgili_kayit_tablosu, ilgili_kayit_id, adim_no, gerekce,
        talep_eden_ajan, durum, olusturma_zamani) VALUES (?,?,?,?,?,?,?)""",
    ("Teklif", teklif_v2_id, 5, "Fiyat taahhüdü — revize teklif", "TIC", "bekliyor", NOW),
)
onay_v2_id = cur.lastrowid
eylem("TIC", "onay-talep-etti", "OnayTalebi", onay_v2_id, "Sürüm 2 için K5 onayı istendi")

# Doğrulama: aynı kapsam_id altında iki sürüm, en güncel sürüm doğru mu?
zincir = con.execute(
    "SELECT surum, durum FROM Teklif WHERE kapsam_id=? ORDER BY surum", (kapsam_id_b,)
).fetchall()
assert zincir == [(1, "reddedildi-musteri"), (2, "onay-bekliyor")], f"Senaryo A zincir hatalı: {zincir}"
print(f"SENARYO A GEÇTİ — kapsam {kapsam_id_b} altında sürüm zinciri: {zincir}")

# ---------------------------------------------------------------------------
# Senaryo B: K7 — yeni ajan rolü açma / yetki genişletme onayı
# ---------------------------------------------------------------------------
# KDR pasif bir rol için yeniden aktivasyon / yeni geçici rol önerir.
# Ajan.kod TEXT PK olduğu için OnayTalebi.ilgili_kayit_id (INTEGER) alanına
# kod'u metin olarak yazmak zorunda kalıyoruz — bu tam olarak yukarıda
# belgelenen tip uyuşmazlığı.
gecici_kod = "STJ"
con.execute(
    "INSERT INTO Ajan (kod, ad, rol_tanimi_yolu, durum, olusturma_zamani) VALUES (?,?,?,?,?)",
    (gecici_kod, "Test Geçici Rol (senaryo B)", "flamango/ajanlar/STJ/AJAN.md", "pasif", NOW),
)
eylem("KDR", "olusturdu", "Ajan", 0, f"{gecici_kod} taslak rol olarak eklendi, aktivasyon Kurucu onayı bekliyor")

cur = con.execute(
    """INSERT INTO OnayTalebi (ilgili_kayit_tablosu, ilgili_kayit_id, adim_no, gerekce,
        talep_eden_ajan, durum, olusturma_zamani) VALUES (?,?,?,?,?,?,?)""",
    ("Ajan", gecici_kod, "B", f"K7 — yeni rol ({gecici_kod}) aktivasyonu, süreç kuralı gereği gerekçe zorunlu", "KDR", "bekliyor", NOW),
)
onay_kadro_id = cur.lastrowid
eylem("KDR", "onay-talep-etti", "OnayTalebi", onay_kadro_id, "K7 kadro onayı istendi")

tip_kontrolu = con.execute(
    "SELECT adim_no, typeof(adim_no), ilgili_kayit_id, typeof(ilgili_kayit_id) FROM OnayTalebi WHERE id=?",
    (onay_kadro_id,),
).fetchone()
print(f"SENARYO B — K7 OnayTalebi yazıldı: adim_no={tip_kontrolu[0]!r} (typeof={tip_kontrolu[1]}), "
      f"ilgili_kayit_id={tip_kontrolu[2]!r} (typeof={tip_kontrolu[3]})")
if tip_kontrolu[1] != "text" or tip_kontrolu[3] != "text":
    hata_sayisi += 1
    print("BEKLENMEYEN: SQLite tip affinitesi değişmiş olabilir, tekrar kontrol et")
else:
    print("SENARYO B GEÇTİ — SQLite gevşek tiplemesi 'B' harfini ve TEXT kod'u sorunsuz kabul etti "
          "(ama bu PostgreSQL gibi katı tipli bir motora geçişte kırılır — mimari notu).")

# D reddeder — kadro artışı gerekçesiz bulunuyor (gerçekçi test verisi)
con.execute(
    "UPDATE OnayTalebi SET durum='reddedildi', karar_veren='Kurucu', karar_zamani=? WHERE id=?",
    (NOW, onay_kadro_id),
)
con.execute(
    "UPDATE Ajan SET durum='pasif' WHERE kod=?", (gecici_kod,)
)
eylem("KDR", "durum-degistirdi", "Ajan", 0, f"D reddetti — {gecici_kod} pasif kaldı, süreç kuralı gereği (gerekçesiz kadro büyümesi reddedildi)")

durum_kontrolu = con.execute("SELECT durum FROM Ajan WHERE kod=?", (gecici_kod,)).fetchone()[0]
assert durum_kontrolu == "pasif", f"Senaryo B ret sonrası durum hatalı: {durum_kontrolu}"
print(f"SENARYO B RET AKIŞI GEÇTİ — {gecici_kod} durumu: {durum_kontrolu}")

con.commit()
print(f"\nToplam hata: {hata_sayisi} — kayıtlar defter.db'ye kalıcı yazıldı (denetim izi).")
con.close()
