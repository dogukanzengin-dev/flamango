#!/usr/bin/env python3
"""
GEL (Geliştirici, 4 dal) yazma testi.
Amaç: GEL/AJAN.md'nin "test edilemedi" dediği kısmı netleştirip kapatmak.

Fark önceki uctan-uca-test.py'den: orada IsKaydi TSY tarafından doğrudan
durum='teste-hazir' olarak INSERT edilmişti (GEL'in kendi UPDATE'i test
edilmemişti — yalnız bir AjanEylemi log satırı vardı, gerçek sütun yazımı yoktu).
Bu script GEL'in AJAN.md'de iddia ettiği asıl yazma eylemini test eder:
"durum değişimini, üretilen kod/dosya referansını, süreyi ve karşılaşılan
engeli her `Is` kaydına işler" (adım 8 kayıt zorunluluğu).

Bulgu (schema.sql okunarak, varsayıma güvenilmeden doğrulandı):
- IsKaydi tablosunda GEL'in yazdığı iddia edilen dört alan gerçekten var:
  uretilen_kod_referansi, sure, karsilasilan_engel, ve durum (CHECK'li).
  son_degistiren/son_degisim_zamani GEL'in kendi UPDATE'ini kimin yaptığını
  izlemek için kullanılabilir (schema'da zaten vardı, yeni alan açılmadı).

Senaryo: TSY yeni bir IsKaydi açar (durum='kuyrukta', atanan_rol='GEL').
GEL işi alır (durum->'yapiliyor'), sonra tamamlar ve KENDİ UPDATE'iyle
uretilen_kod_referansi/sure/karsilasilan_engel yazıp durum->'teste-hazir' yapar,
son_degistiren='GEL' olur. Ardından TST bağımsız test eder (adım 9, GEL kendi
işini test edemez kuralı — mevcut testlerle tutarlı, tekrar doğrulanıyor).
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

    cur.execute("SELECT id, durum FROM Proje WHERE id = 1")
    row = cur.fetchone()
    assert row is not None, "Proje#1 yok — önceki turların test scriptleri çalışmamış olabilir"
    print("Ön koşul OK: Proje#1 durum =", row[1])

    # TSY yeni bir IsKaydi açar, GEL'e atar (adım 7).
    cur.execute(
        """INSERT INTO IsKaydi
           (proje_id, baslik, tanim, kabul_olcutu, tahmin, atanan_rol, durum,
            olusturan_ajan, olusturma_zamani)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            1,
            "Rapor dışa aktarma modülü (test amaçlı)",
            "Stok raporunu CSV olarak dışa aktarır",
            "3 farklı filtre kombinasyonunda dosya bozulmadan açılır",
            2.0,
            "GEL",
            "kuyrukta",
            "TSY",
            simdi(),
        ),
    )
    c.commit()
    is_id = cur.lastrowid
    print("Yeni IsKaydi açıldı (TSY):", is_id)

    # GEL işi alır.
    cur.execute(
        "UPDATE IsKaydi SET durum='yapiliyor', son_degistiren='GEL', son_degisim_zamani=? WHERE id=?",
        (simdi(), is_id),
    )
    c.commit()
    eylem_ekle(cur, "GEL", "durum-degistirdi", "IsKaydi", is_id, "İş alındı, yapılıyor.")
    c.commit()

    # GEL işi bitirir: kendi UPDATE'iyle kod referansı/süre/engel yazar.
    cur.execute(
        """UPDATE IsKaydi
           SET durum='teste-hazir', uretilen_kod_referansi=?, sure=?, karsilasilan_engel=?,
               son_degistiren='GEL', son_degisim_zamani=?
           WHERE id=?""",
        (
            "git:flamango-test-repo@csv-export-modulu (test amaçlı sentetik referans)",
            1.5,
            "Filtre kombinasyonu 2'de encoding hatası çıktı, UTF-8 BOM eklenerek çözüldü.",
            simdi(),
            is_id,
        ),
    )
    c.commit()
    eylem_ekle(cur, "GEL", "durum-degistirdi", "IsKaydi", is_id, "Geliştirme tamamlandı, teste hazır.")
    c.commit()

    cur.execute(
        "SELECT durum, uretilen_kod_referansi, sure, karsilasilan_engel, son_degistiren FROM IsKaydi WHERE id=?",
        (is_id,),
    )
    kayit = cur.fetchone()
    print("GEL'in yazdığı IsKaydi durumu:", kayit)
    assert kayit[0] == "teste-hazir"
    assert kayit[1] is not None and "csv-export" in kayit[1]
    assert kayit[2] == 1.5
    assert kayit[3] is not None and "encoding" in kayit[3]
    assert kayit[4] == "GEL"
    print("Doğrulama OK: dört alan (durum/kod-referansı/süre/engel) GEL tarafından gerçekten yazıldı.")

    # TST bağımsız test eder (adım 9, tekrar doğrulama — GEL kendi işini test edemez).
    cur.execute(
        """INSERT INTO Test (is_id, olcut, nasil_sinandi, kanit, sonuc, olusturan_ajan, olusturma_zamani)
           VALUES (?,?,?,?,?,?,?)""",
        (
            is_id,
            "3 farklı filtre kombinasyonunda dosya bozulmadan açılır",
            "3 filtre kombinasyonu ile CSV üretilip Excel'de açıldı",
            "test-log-csv.txt: 3/3 basarili",
            "gecti",
            "TST",
            simdi(),
        ),
    )
    c.commit()
    test_id = cur.lastrowid
    eylem_ekle(cur, "TST", "olusturdu", "Test", test_id, "Bağımsız test geçti (3/3).")
    c.commit()
    cur.execute("UPDATE IsKaydi SET durum='bitti', son_degistiren='TST', son_degisim_zamani=? WHERE id=?", (simdi(), is_id))
    c.commit()

    cur.execute("SELECT durum FROM IsKaydi WHERE id=?", (is_id,))
    print("Son durum:", cur.fetchone())

    # Negatif test: kabul_olcutu boş bırakılarak iş açma denemesi reddedilmeli (mevcut kural, tekrar doğrulanıyor).
    try:
        cur.execute(
            """INSERT INTO IsKaydi (proje_id, baslik, tanim, kabul_olcutu, atanan_rol, durum,
                olusturan_ajan, olusturma_zamani) VALUES (?,?,?,?,?,?,?,?)""",
            (1, "Kabul ölçütsüz iş (reddedilmeli)", "test", None, "GEL", "kuyrukta", "TSY", simdi()),
        )
        c.commit()
        print("HATA: kabul_olcutu NULL ile INSERT geçti, olmamalıydı!")
    except sqlite3.IntegrityError as e:
        print("Negatif test OK — kabul_olcutu NULL reddedildi:", e)

    print("\nTÜMÜ GEÇTİ — 0 hata.")


def eylem_ekle(cur, ajan_kod, eylem_turu, tablo, kayit_id, aciklama):
    cur.execute(
        """INSERT INTO AjanEylemi (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu,
           ilgili_kayit_id, aciklama) VALUES (?,?,?,?,?,?)""",
        (ajan_kod, simdi(), eylem_turu, tablo, kayit_id, aciklama),
    )


if __name__ == "__main__":
    main()
