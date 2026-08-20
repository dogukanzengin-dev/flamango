#!/usr/bin/env python3
"""
DVO (Altyapı ve Güvenlik) yazma testi.
Amaç: DVO'nun rol kartında/AJAN.md'de "kavramsal" denen dağıtım/güvenlik bulgusu
kaydının GERÇEKTE hangi tabloya yazıldığını netleştirip test etmek.

Bulgu (bu script yazılmadan önce schema.sql okunarak doğrulandı):
- DVO'ya özel bir tablo YOK.
- AjanEylemi tablosu var ama "detay JSON" alanı YOK (önceki turların notu yanlıştı) —
  sütunlar: id, ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu,
  ilgili_kayit_id, aciklama (düz metin).
- AjanEylemi mevcut BİR kayda (ör. Teslim) bağlı olay geçmişi tutar, DVO'nun
  "kim hangi ortama erişiyor" gibi DURAĞAN kayıtları için uygun değil (bu ayrı bir
  tasarım eksiği, aşağıda test edilmiyor, açık nokta olarak bırakılıyor).
- eylem_turu için şemadaki yorum 4 değer öneriyor: olusturdu/guncelledi/
  durum-degistirdi/onay-talep-etti. DVO'nun "durdurma" (veto) eylemi bunların
  hiçbirine tam oturmuyor — bu da ayrı bir açık nokta (aşağıda not edildi).

Bu script yalnız DVO'nun GERÇEKTEN yazabileceği kısmı test eder: bir Teslim'e bağlı
güvenlik denetimi kaydı (geçti / durduruldu), AjanEylemi üzerinden.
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

    # Ön koşul: Teslim#1 gerçekten var mı? (icat etmiyoruz, mevcut kaydı kullanıyoruz)
    cur.execute("SELECT id, durum FROM Teslim WHERE id = 1")
    row = cur.fetchone()
    assert row is not None, "Teslim#1 yok — önceki turun test-senaryo-teslim-fatura-klt.py'si çalışmamış olabilir"
    print("Ön koşul OK: Teslim#1 durum =", row[1])

    # Senaryo A: DVO güvenlik denetimini GEÇİRİR, dağıtım kaydı yazılır.
    cur.execute(
        """INSERT INTO AjanEylemi
           (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama)
           VALUES (?,?,?,?,?,?)""",
        (
            "DVO",
            simdi(),
            "durum-degistirdi",
            "Teslim",
            1,
            "Güvenlik denetimi: kimlik/erişim kontrolü, veri işleme, dış bağımlılık "
            "taraması, sır/kimlik bilgisi sızıntısı kontrolü — dördü de temiz. "
            "Dağıtım üretime taşınmaya uygun (kod=guvenlik-gecti).",
        ),
    )
    c.commit()
    cur.execute(
        "SELECT id, ajan_kod, eylem_turu, aciklama FROM AjanEylemi WHERE ajan_kod='DVO' ORDER BY id DESC LIMIT 1"
    )
    print("Senaryo A (güvenlik geçti) yazıldı:", cur.fetchone())

    # Senaryo B: DVO güvenlik bulgusu nedeniyle dağıtımı DURDURUR (veto, onay gerekmez).
    cur.execute(
        """INSERT INTO AjanEylemi
           (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama)
           VALUES (?,?,?,?,?,?)""",
        (
            "DVO",
            simdi(),
            "durum-degistirdi",
            "Teslim",
            1,
            "GÜVENLİK VETOSU (test amaçlı, gerçek bulgu değil): dış bağımlılık "
            "taramasında örnek bir sızıntı tespiti simüle edildi, dağıtım durduruldu. "
            "Bu eylem Kurucu onayı GEREKTİRMEZ (rol kartı: 'bir onay talebi değil'); "
            "kütüğe yazıldı, TES/GK/Kurucu'ya bilgi verilmesi gerekiyor (o adım bu script "
            "kapsamında değil, iletisim/ akışına aittir).",
        ),
    )
    c.commit()
    cur.execute(
        "SELECT id, ajan_kod, eylem_turu, aciklama FROM AjanEylemi WHERE ajan_kod='DVO' ORDER BY id DESC LIMIT 1"
    )
    print("Senaryo B (güvenlik vetosu) yazıldı:", cur.fetchone())

    # Doğrulama: DVO'nun iki eylemi de gerçekten AjanEylemi'nde, Teslim#1'e bağlı.
    cur.execute(
        "SELECT COUNT(*) FROM AjanEylemi WHERE ajan_kod='DVO' AND ilgili_kayit_tablosu='Teslim' AND ilgili_kayit_id=1"
    )
    n = cur.fetchone()[0]
    assert n == 2, f"beklenen 2 DVO kaydı, bulunan {n}"
    print(f"Doğrulama OK: Teslim#1'e bağlı {n} DVO/AjanEylemi kaydı var.")

    print("\nTÜMÜ GEÇTİ — 0 hata.")
    print(
        "AÇIK NOKTA (yeni tablo/alan açılmadı, Kurucu kararı gerekir — kural 1): "
        "(1) 'ortam/erişim kaydı' (kim hangi ortama ne zaman erişti) AjanEylemi'ye "
        "oturmuyor çünkü durağan bir kayıttır, tek bir iş kaydına bağlı bir olay değil; "
        "(2) eylem_turu şemasının önerdiği 4 değer (olusturdu/guncelledi/"
        "durum-degistirdi/onay-talep-etti) DVO'nun veto/durdurma eylemini tam "
        "karşılamıyor, bu testte 'durum-degistirdi' kullanıldı ama aciklama alanında "
        "açıkça 'VETO' diye işaretlendi."
    )
    c.close()


if __name__ == "__main__":
    main()
