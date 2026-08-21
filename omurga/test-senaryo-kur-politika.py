#!/usr/bin/env python3
"""
Senaryo: KUR'un 04-bilinen-tasarim-eksikleri.md madde 1'de önerilen (o zamana kadar
uygulanmamış) çözümü gerçek defter.db üzerinde dener: AjanEylemi'ye serbest-metin
eylem_turu ile KUR'un iki yeteneğini (politika güncelleme + aylık uyum raporu) yazar.
Şema değişikliği YOK — mevcut TEXT NOT NULL alana KDR/DVO'nun kullandığı desenle yeni
bir serbest-metin değer eklemek yeterli mi, diye test eder.
"""
import sqlite3
import sys

DB = "defter.db"

def main():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    cur = con.cursor()

    onceki = cur.execute(
        "SELECT COUNT(*) FROM AjanEylemi WHERE ajan_kod='KUR'"
    ).fetchone()[0]
    # NOT: KUR'un 1 kaydı zaten var (rol emekliliği senaryosu -- KDR'nin
    # emeklilik önerisini Kurucu'ya "iletti", eylem_turu='guncelledi'). O senaryo KUR'un
    # *iletim* rolünü test etti; bu script KUR'un hâlâ hiç test edilmemiş iki ayrı
    # yeteneğini (politika güncelleme + aylık uyum raporu) test ediyor -- farklı iş.
    print(f"BASLANGIC: KUR zaten {onceki} kayda sahip (rol emekliliği senaryosundan, iletim rolü)")

    # 1) Politika sürümü güncelleme (Proje#1 bağlamında bir politika notu)
    cur.execute(
        """INSERT INTO AjanEylemi
           (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama)
           VALUES (?, datetime('now'), ?, ?, ?, ?)""",
        ("KUR", "politika-guncelledi", "Proje", 1,
         "KVKK aydınlatma metni şablonu v1.1 -- K-02 kesinleşene kadar (a) varyantı esas alındı"),
    )
    politika_id = cur.lastrowid

    # 2) Aylık mali/uyum rapor kaydı (Sozlesme#1 bağlamında)
    cur.execute(
        """INSERT INTO AjanEylemi
           (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama)
           VALUES (?, datetime('now'), ?, ?, ?, ?)""",
        ("KUR", "politika-guncelledi", "Sozlesme", 1,
         "2026-08 uyum kontrolü: sözleşme-fatura tutarlılığı OK, KVKK aydınlatma metni eksik (K-02 bekliyor)"),
    )
    rapor_id = cur.lastrowid

    con.commit()

    sonraki = cur.execute(
        "SELECT COUNT(*) FROM AjanEylemi WHERE ajan_kod='KUR'"
    ).fetchone()[0]
    assert sonraki == onceki + 2, f"beklenen {onceki + 2}, gelen {sonraki}"

    okuma = cur.execute(
        """SELECT ajan_kod, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama
           FROM AjanEylemi WHERE id IN (?, ?) ORDER BY id""",
        (politika_id, rapor_id),
    ).fetchall()
    for row in okuma:
        print("KAYIT:", row)

    # Negatif test: aciklama NOT NULL kısıtı hâlâ zorlanıyor mu (KDR/DVO deseniyle tutarlı olmalı)
    try:
        cur.execute(
            """INSERT INTO AjanEylemi
               (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama)
               VALUES (?, datetime('now'), ?, ?, ?, ?)""",
            ("KUR", "politika-guncelledi", "Proje", 1, None),
        )
        con.commit()
        print("HATA: NULL aciklama ile insert reddedilmedi -- beklenmiyordu")
        sys.exit(1)
    except sqlite3.IntegrityError as e:
        con.rollback()
        print("NEGATIF TEST GECTI (NULL aciklama reddedildi):", e)

    print(f"TUMU GECTI -- KUR icin {sonraki} gercek AjanEylemi kaydi, sema degisikligi yapilmadi")


if __name__ == "__main__":
    main()
