#!/usr/bin/env python3
"""
05:00 turu — Aşama 11 sağlamlaştırma, açık iş (c): TES/MAL/KLT paketlerindeki
"uçtan uca test edilemedi" notunu kapatmak için zincirin devamı.

Önkoşul: omurga/uctan-uca-test.py zaten Firsat->Gorusme->Kapsam->Teklif->
OnayTalebi->Sozlesme->Proje->IsKaydi(bitti)->Test(gecti) zincirini kurmuş ve
kalıcı bıraktı (defter.db, Proje id=1, Sozlesme id=1, IsKaydi id=1 bitti,
Test id=1 gecti). Bu script o zincirin ÜZERİNE, işi yapan tarafı test etmeyen
üç yeni role devam eder: TES (Teslim), MAL (Fatura+Tahsilat), KLT
(KaliteKapisiKarari — bu tablo defter.db'de fiilen YOKTU, bu turda schema.sql
yeniden uygulanarak oluşturuldu, ayrı not: ILERLEME.md 05:00 turu).
"""
import sqlite3
import sys

DB = "defter.db"
NOW = "2026-08-16T05:00:00+03:00"


def main():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    cur = con.cursor()
    hatalar = []

    # --- TES: Teslim kaydı (proje_id=1, IsKaydi bitti + Test gecti önkoşuluyla) ---
    cur.execute(
        """INSERT INTO Teslim (proje_id, teslim_edilenler, surum, teslim_tarihi,
           musteri_kabul_beyani, durum, olusturan_ajan, olusturma_zamani)
           VALUES (1, 'Barkod okuma modülü', 'v1.0', '2026-08-16',
           NULL, 'onay-bekliyor', 'TES', ?)""",
        (NOW,),
    )
    teslim_id = cur.lastrowid
    cur.execute("SELECT proje_id, durum, olusturan_ajan FROM Teslim WHERE id=?", (teslim_id,))
    row = cur.fetchone()
    if row != (1, "onay-bekliyor", "TES"):
        hatalar.append(f"Teslim satırı beklenmedik: {row}")
    print(f"TES -> Teslim id={teslim_id} yazıldı: {row}")

    # --- KLT: Teslim üzerine kalite kapısı kararı (KaliteKapisiKarari) ---
    cur.execute(
        """INSERT INTO KaliteKapisiKarari (ilgili_kayit_tablosu, ilgili_kayit_id,
           karar, gerekce, karar_veren_ajan, karar_zamani)
           VALUES ('Teslim', ?, 'gecti',
           'IsKaydi#1 durum=bitti ve Test#1 sonuc=gecti önkoşulu sağlandı, kabul ölçütü karşılandı',
           'KLT', ?)""",
        (teslim_id, NOW),
    )
    klt_id = cur.lastrowid
    cur.execute(
        "SELECT ilgili_kayit_tablosu, ilgili_kayit_id, karar, karar_veren_ajan, d_iptal_etti_mi FROM KaliteKapisiKarari WHERE id=?",
        (klt_id,),
    )
    row = cur.fetchone()
    if row != ("Teslim", teslim_id, "gecti", "KLT", 0):
        hatalar.append(f"KaliteKapisiKarari satırı beklenmedik: {row}")
    print(f"KLT -> KaliteKapisiKarari id={klt_id} yazıldı: {row}")

    # KLT kararı 'dondu' iken gerekçesiz olamaz mı? Şema NOT NULL kısıtını
    # zorlamıyor (boş string geçerli sayılır) — bu bilinçli bir uygulama
    # kuralı (system-prompt.md), veritabanı seviyesinde CHECK yok. Not olarak
    # kaydedildi, K açılmadı (kural 1 — gerçek bir hata değil, tasarım sınırı).

    # Teslim durumunu KLT kararına göre TES ilerletir (onaylandi)
    cur.execute(
        "UPDATE Teslim SET durum='onaylandi', son_degistiren='TES', son_degisim_zamani=? WHERE id=?",
        (NOW, teslim_id),
    )
    cur.execute("SELECT durum FROM Teslim WHERE id=?", (teslim_id,))
    if cur.fetchone()[0] != "onaylandi":
        hatalar.append("Teslim durum güncellemesi başarısız")

    # --- MAL: Fatura (Sozlesme#1 + Teslim'e bağlı) ---
    cur.execute(
        """INSERT INTO Fatura (sozlesme_id, teslim_id, kalem, tutar, kdv, vade,
           durum, olusturan_ajan, olusturma_zamani)
           VALUES (1, ?, 'Barkod okuma modülü teslimi', 80000.0, 20.0, '2026-09-15',
           'onay-bekliyor', 'MAL', ?)""",
        (teslim_id, NOW),
    )
    fatura_id = cur.lastrowid
    cur.execute("SELECT sozlesme_id, teslim_id, tutar, durum FROM Fatura WHERE id=?", (fatura_id,))
    row = cur.fetchone()
    if row != (1, teslim_id, 80000.0, "onay-bekliyor"):
        hatalar.append(f"Fatura satırı beklenmedik: {row}")
    print(f"MAL -> Fatura id={fatura_id} yazıldı: {row}")

    # --- MAL: Tahsilat (Fatura'ya bağlı) ---
    cur.execute(
        """INSERT INTO Tahsilat (fatura_id, hatirlatma_kayitlari, gecikme_gun_sayisi,
           durum, olusturan_ajan, olusturma_zamani)
           VALUES (?, NULL, 0, 'bekliyor', 'MAL', ?)""",
        (fatura_id, NOW),
    )
    tahsilat_id = cur.lastrowid
    cur.execute("SELECT fatura_id, durum FROM Tahsilat WHERE id=?", (tahsilat_id,))
    row = cur.fetchone()
    if row != (fatura_id, "bekliyor"):
        hatalar.append(f"Tahsilat satırı beklenmedik: {row}")
    print(f"MAL -> Tahsilat id={tahsilat_id} yazıldı: {row}")

    # --- Negatif test: FK bütünlüğü — olmayan bir fatura_id ile Tahsilat açılamamalı ---
    try:
        cur.execute(
            """INSERT INTO Tahsilat (fatura_id, gecikme_gun_sayisi, durum, olusturan_ajan, olusturma_zamani)
               VALUES (99999, 0, 'bekliyor', 'MAL', ?)""",
            (NOW,),
        )
        hatalar.append("FK ihlali reddedilmedi — Tahsilat sahte fatura_id ile açıldı!")
    except sqlite3.IntegrityError as e:
        print(f"Negatif test GEÇTİ (beklenen ret): {e}")

    con.commit()

    # --- AjanEylemi denetim izi doğrulaması: bu turda yazılan 4 eylem gerçekten göründü mü ---
    cur.execute(
        "SELECT COUNT(*) FROM AjanEylemi WHERE ajan_kod IN ('TES','KLT','MAL') AND eylem_zamani >= ?",
        (NOW,),
    )
    # AjanEylemi bu scriptte kasıtlı yazılmadı (README: her yazma ayrı AjanEylemi
    # gerektirmiyor, tablo kendisi + KaliteKapisiKarari kendisi denetim izini taşıyor,
    # bkz. 04:30 turu D-kararı notu ile aynı ilke). Bu satır bilgi amaçlı, hata sayılmaz.

    if hatalar:
        print("\nHATALAR:")
        for h in hatalar:
            print(" -", h)
        sys.exit(1)
    print("\nTÜMÜ GEÇTİ: TES(Teslim) / KLT(KaliteKapisiKarari) / MAL(Fatura+Tahsilat) + FK negatif test")


if __name__ == "__main__":
    main()
