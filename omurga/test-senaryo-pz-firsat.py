#!/usr/bin/env python3
"""
PZ (Pazarlama ve İçerik) yazma testi.
Amaç: PZ/AJAN.md'de "kavramsal" denen fırsat kaydı üretme yetkisinin GERÇEKTE
hangi tabloya yazıldığını netleştirip test etmek (DVO testinde izlenen yöntem:
önce schema.sql oku, varsayıma güvenme).

Bulgu (script yazılmadan önce schema.sql okunarak doğrulandı):
- Firsat tablosu var, "kaynak, temas_kisi, iletisim_bilgisi, ham_talep_metni,
  giris_tarihi, kanal, ..., olusturan_ajan" sütunlarıyla. kaynak alanında CHECK
  YOK (serbest metin) — SG'nin yazdığı mevcut kayıtlarda 'web-formu' ve 'referans'
  kullanılmış, PZ'nin adım-14 kaynaklı kaydı için 'referans' tutarlı.
- Firsat tablosunun Proje/Teslim'e (adım 14'ün bittiği iş) geri referansı YOK —
  PZ'nin görev tanımındaki "adım 14'te biten işten yeni fırsat kaydı üretir" akışı
  şemada iz bırakmıyor (hangi Proje'den geldiği kaydedilmiyor). Bu ayrı bir tasarım
  eksikliği, yeni alan AÇILMADI (kural 1, Kurucu kararı gerekir) — bilinen tasarım eksikleri notuna işlendi.
- "Kampanya kaydı" ve "vaka çalışması taslağı" için ayrı tablo YOK — PZ/AJAN.md'nin
  "kavramsal" notu bu ikisi için hâlâ doğru, aşağıda test edilmiyor.

Bu script yalnız PZ'nin GERÇEKTEN yazabileceği kısmı test eder: adım 14'ten türeyen
yeni fırsat kaydını Firsat tablosuna açmak, sonra SG'ye devretmek üzere AjanEylemi'ne
işlemek.
"""
import sqlite3
from datetime import datetime, timezone, timedelta

TR = timezone(timedelta(hours=3))
DB = "defter.db"


def simdi():
    return datetime.now(TR).isoformat()


def main():
    c = sqlite3.connect(DB)
    c.execute("PRAGMA foreign_keys = ON")
    cur = c.cursor()

    # Ön koşul: Teslim#1 gerçekten var mı? (adım 14'ün bittiği iş, icat etmiyoruz)
    cur.execute("SELECT id, durum FROM Teslim WHERE id = 1")
    row = cur.fetchone()
    assert row is not None, "Teslim#1 yok — önceki test scriptleri çalışmamış olabilir"
    print("Ön koşul OK: Teslim#1 durum =", row[1])

    # PZ, adım 14'te biten işten (Teslim#1) vaka çalışması + memnuniyet kaydından
    # yeni bir fırsat (referans satış) çıkarır ve Firsat tablosuna açar.
    cur.execute(
        """INSERT INTO Firsat
           (kaynak, temas_kisi, iletisim_bilgisi, ham_talep_metni, giris_tarihi,
            kanal, sektor, tahmini_butce_araligi, karar_verici, zaman_ufku,
            durum, olusturan_ajan, olusturma_zamani)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            "referans",
            "test-musteri-temsilcisi",
            "test@ornek.com",
            "Teslim#1'den memnun müşteri, ikinci bir modül için referans verdi "
            "(test amaçlı sentetik veri).",
            simdi(),
            "e-posta",
            "test-sektor",
            "belirsiz",
            "test-karar-verici",
            "belirsiz",
            "yeni",
            "PZ",
            simdi(),
        ),
    )
    c.commit()
    cur.execute(
        "SELECT id, kaynak, olusturan_ajan, durum FROM Firsat WHERE olusturan_ajan='PZ' ORDER BY id DESC LIMIT 1"
    )
    yeni_firsat = cur.fetchone()
    print("Yeni fırsat kaydı (PZ):", yeni_firsat)
    assert yeni_firsat[1] == "referans" and yeni_firsat[3] == "yeni"
    yeni_firsat_id = yeni_firsat[0]

    # PZ bu fırsatı SG'ye devretmek üzere AjanEylemi'ne işler (iz bırakma).
    cur.execute(
        """INSERT INTO AjanEylemi
           (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama)
           VALUES (?,?,?,?,?,?)""",
        (
            "PZ",
            simdi(),
            "olusturdu",
            "Firsat",
            yeni_firsat_id,
            f"Adım 14 (Teslim#1) referansından türeyen fırsat kaydı açıldı, "
            f"nitelendirme için SG'ye devredildi (test amaçlı).",
        ),
    )
    c.commit()
    cur.execute(
        "SELECT id, ajan_kod, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id FROM AjanEylemi "
        "WHERE ajan_kod='PZ' ORDER BY id DESC LIMIT 1"
    )
    print("AjanEylemi kaydı (PZ -> Firsat):", cur.fetchone())

    # Doğrulama: bu fırsata bağlı PZ kaydı sayısı = 1
    cur.execute(
        "SELECT COUNT(*) FROM AjanEylemi WHERE ajan_kod='PZ' AND ilgili_kayit_tablosu='Firsat' "
        "AND ilgili_kayit_id=?",
        (yeni_firsat_id,),
    )
    sayim = cur.fetchone()[0]
    assert sayim == 1, f"Beklenen 1, gelen {sayim}"
    print("Doğrulama sorgusu OK: fırsata bağlı PZ kaydı sayısı =", sayim)

    print("\nTÜMÜ GEÇTİ — 0 hata.")


if __name__ == "__main__":
    main()
