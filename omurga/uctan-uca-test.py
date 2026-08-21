#!/usr/bin/env python3
"""FLAMANGO ortak defter — uçtan uca doğrulama.

schema.sql'den sıfırdan defter.db kurar, Firsat -> Gorusme -> Kapsam -> Teklif
(+OnayTalebi) -> Sozlesme -> Proje -> IsKaydi -> Test zincirini gerçekçi verilerle
kurar, her adımda AjanEylemi yazar, sonra zinciri sorgulayıp özet basar.
Amaç: süreç kuralı gereği — "her yapıyı kurduktan sonra minik bir uçtan uca test koş".
"""
import sqlite3
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "defter.db")
SCHEMA_PATH = os.path.join(BASE, "schema.sql")

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

con = sqlite3.connect(DB_PATH)
con.execute("PRAGMA foreign_keys = ON")
with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
    con.executescript(f.read())

NOW = "2026-08-16T03:30:00+03:00"


def eylem(ajan, tur, tablo, kayit_id, aciklama):
    con.execute(
        "INSERT INTO AjanEylemi (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama) VALUES (?,?,?,?,?,?)",
        (ajan, NOW, tur, tablo, kayit_id, aciklama),
    )


# 1. Kadro (16 rolün tamamı — senaryo testleri de bu kadroya dayanır)
for kod, ad in [
    ("GK", "Genel Koordinatör"),
    ("TIC", "Ticaret Direktörü"),
    ("TES", "Teslimat Direktörü"),
    ("KUR", "Kurumsal Direktör"),
    ("SG", "Satış Geliştirme"),
    ("MT", "Müşteri Temsilcisi"),
    ("PZ", "Pazarlama"),
    ("CM", "Çözüm Mimarı"),
    ("TSY", "Teslim Yöneticisi"),
    ("GEL", "Geliştirici"),
    ("TST", "Test"),
    ("KLT", "Kalite"),
    ("DVO", "Devreye Alma ve Operasyon"),
    ("MAL", "Mali İşler"),
    ("HUK", "Hukuk"),
    ("KDR", "Kadro (İK)"),
]:
    con.execute(
        "INSERT INTO Ajan (kod, ad, rol_tanimi_yolu, durum, olusturma_zamani) VALUES (?,?,?,?,?)",
        (kod, ad, f"flamango/ajanlar/{kod}/AJAN.md", "aktif", NOW),
    )

# 2. Firsat (adım 1-2)
cur = con.execute(
    """INSERT INTO Firsat (kaynak, temas_kisi, iletisim_bilgisi, ham_talep_metni, giris_tarihi,
        kanal, sektor, tahmini_butce_araligi, karar_verici, zaman_ufku, uygunluk_puani,
        durum, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
    ("web-formu", "Test Müşteri A.Ş.", "test@musteri.example", "Stok takip paneli istiyoruz",
     NOW, "web", "perakende", "50-100k TL", "Genel Müdür", "1 ay", 8,
     "nitelikli", "SG", NOW),
)
firsat_id = cur.lastrowid
eylem("SG", "olusturdu", "Firsat", firsat_id, "Web formu talebi nitelendirildi")

# 3. Gorusme (adım 3)
cur = con.execute(
    """INSERT INTO Gorusme (firsat_id, tarih, kanal, katilimcilar, dokum_ozet,
        cikan_gereksinimler, izin_alindi_mi, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?,?,?)""",
    (firsat_id, NOW, "video-toplanti", "MT, müşteri GM", "Stok girişi ve raporlama istendi",
     "Barkod okuma, günlük stok raporu", 1, "MT", NOW),
)
eylem("MT", "olusturdu", "Gorusme", cur.lastrowid, "Keşif görüşmesi tamamlandı, izin alındı")

# 4. Kapsam (adım 4) — kapsam_disi ZORUNLU dolu
cur = con.execute(
    """INSERT INTO Kapsam (firsat_id, teslim_edilecekler, kapsam_disi, adam_gun_tahmini,
        durum, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?)""",
    (firsat_id, "Barkod okuma + stok paneli + günlük rapor",
     "Muhasebe entegrasyonu, çoklu depo desteği", 12.0,
     "onaylandi", "CM", NOW),
)
kapsam_id = cur.lastrowid
eylem("CM", "olusturdu", "Kapsam", kapsam_id, "Kapsam ve tahmin hazırlandı")

# 5. Teklif (adım 5) — insan onayı ZORUNLU (fiyat)
cur = con.execute(
    """INSERT INTO Teklif (kapsam_id, kalemler, toplam, gecerlilik_suresi,
        durum, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?)""",
    (kapsam_id, "Barkod modülü, stok paneli, rapor modülü", 80000.0, "30 gün",
     "onay-bekliyor", "MT", NOW),
)
teklif_id = cur.lastrowid
eylem("MT", "olusturdu", "Teklif", teklif_id, "Teklif hazırlandı, Kurucu onayı bekleniyor")

cur = con.execute(
    """INSERT INTO OnayTalebi (ilgili_kayit_tablosu, ilgili_kayit_id, adim_no, gerekce,
        talep_eden_ajan, durum, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?)""",
    ("Teklif", teklif_id, 5, "Fiyat taahhüdü", "MT", "bekliyor", NOW),
)
onay_id = cur.lastrowid
eylem("MT", "onay-talep-etti", "OnayTalebi", onay_id, "Teklif onayı için Kurucu'ya iletildi")

# Testte Kurucu onayladı varsayımı (gerçek sistemde bu adım insan tetikler)
con.execute("UPDATE OnayTalebi SET durum='onaylandi', karar_veren='Kurucu', karar_zamani=? WHERE id=?", (NOW, onay_id))
con.execute("UPDATE Teklif SET durum='onaylandi' WHERE id=?", (teklif_id,))
eylem("MT", "durum-degistirdi", "Teklif", teklif_id, "Kurucu onayladı -> onaylandi")

# 6. Sozlesme (adım 6)
cur = con.execute(
    """INSERT INTO Sozlesme (teklif_id, taraflar, bedel, durum, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?)""",
    (teklif_id, "FLAMANGO / Test Müşteri A.Ş.", 80000.0, "imzalandi", "TSY", NOW),
)
sozlesme_id = cur.lastrowid
eylem("TSY", "olusturdu", "Sozlesme", sozlesme_id, "Sözleşme Kurucu imzasıyla kesinleşti")

# 7. Proje + IsKaydi (adım 7)
cur = con.execute(
    """INSERT INTO Proje (sozlesme_id, baslik, is_turu, durum, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?)""",
    (sozlesme_id, "Stok Takip Paneli", "musteri", "aktif", "TSY", NOW),
)
proje_id = cur.lastrowid
eylem("TSY", "olusturdu", "Proje", proje_id, "Proje açıldı, iş kırılımına geçildi")

cur = con.execute(
    """INSERT INTO IsKaydi (proje_id, baslik, tanim, kabul_olcutu, atanan_rol, durum,
        olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?,?)""",
    (proje_id, "Barkod okuma modülü", "Kamera ile barkod okuyup stok kaydı oluşturur",
     "10 farklı barkod testinde %100 doğru okuma", "GEL", "teste-hazir", "TSY", NOW),
)
is_id = cur.lastrowid
eylem("TSY", "olusturdu", "IsKaydi", is_id, "İş kabul ölçütüyle açıldı, GEL'e atandı")
eylem("GEL", "durum-degistirdi", "IsKaydi", is_id, "Geliştirme tamamlandı, teste hazır")

# 8. Test (adım 9) — GEL kendi işini test EDEMEZ, TST bağımsız test eder
cur = con.execute(
    """INSERT INTO Test (is_id, olcut, nasil_sinandi, kanit, sonuc, olusturan_ajan, olusturma_zamani)
        VALUES (?,?,?,?,?,?,?)""",
    (is_id, "10 farklı barkod testinde %100 doğru okuma",
     "10 örnek barkod ile manuel uçtan uca deneme",
     "test-log.txt: 10/10 basarili", "gecti", "TST", NOW),
)
test_id = cur.lastrowid
eylem("TST", "olusturdu", "Test", test_id, "Bağımsız test geçti (10/10)")
con.execute("UPDATE IsKaydi SET durum='bitti' WHERE id=?", (is_id,))

con.commit()

# --- Doğrulama sorguları ---
print("=== Zincir doğrulama ===")
rows = con.execute(
    """SELECT f.id, f.durum, g.id, k.id, t.id, t.durum, o.durum, s.id, p.id, i.id, i.durum, ts.sonuc
        FROM Firsat f
        JOIN Gorusme g ON g.firsat_id = f.id
        JOIN Kapsam k ON k.firsat_id = f.id
        JOIN Teklif t ON t.kapsam_id = k.id
        JOIN OnayTalebi o ON o.ilgili_kayit_tablosu = 'Teklif' AND o.ilgili_kayit_id = t.id
        JOIN Sozlesme s ON s.teklif_id = t.id
        JOIN Proje p ON p.sozlesme_id = s.id
        JOIN IsKaydi i ON i.proje_id = p.id
        JOIN Test ts ON ts.is_id = i.id
        WHERE f.id = ?""",
    (firsat_id,),
).fetchall()
assert len(rows) == 1, f"Zincir beklenmedik satır sayısı: {len(rows)}"
print("Firsat->Gorusme->Kapsam->Teklif->OnayTalebi->Sozlesme->Proje->IsKaydi->Test zinciri: TEK satır, kayıp yok")
print(rows[0])

n_eylem = con.execute("SELECT COUNT(*) FROM AjanEylemi").fetchone()[0]
print(f"AjanEylemi kayıt sayısı: {n_eylem} (panel bu tablodan beslenecek)")

n_onay_bekleyen = con.execute("SELECT COUNT(*) FROM OnayTalebi WHERE durum='bekliyor'").fetchone()[0]
print(f"Bekleyen onay sayısı: {n_onay_bekleyen} (bu testte 0 olmalı, Kurucu onayı simüle edildi)")

# Kabul ölçütü olmayan iş açılamaz mı? (NOT NULL kontrolü)
try:
    con.execute(
        "INSERT INTO IsKaydi (proje_id, baslik, tanim, kabul_olcutu, durum, olusturan_ajan, olusturma_zamani) VALUES (?,?,?,?,?,?,?)",
        (proje_id, "Kuralsız iş", "tanim", None, "kuyrukta", "TSY", NOW),
    )
    print("HATA: kabul_olcutu NULL olan iş açılabildi — kural çalışmıyor!")
    sys.exit(1)
except sqlite3.IntegrityError as e:
    print(f"Kısıt doğrulandı: kabul_olcutu NULL olan iş REDDEDİLDİ ({e})")

con.close()
print("=== Test tamamlandı: uçtan uca akış ve bir bütünlük kısıtı doğrulandı ===")
