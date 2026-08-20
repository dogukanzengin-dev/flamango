#!/usr/bin/env python3
"""FLAMANGO ortak defter — HUK yazma testi (Aşama 11 sağlamlaştırma).

Gerçek defter.db üzerine çalışır (yeniden kurmaz, silmez) — aynı denetim izi
ilkesiyle bu testin kayıtları da kalıcı bırakılır.

Bulgu (bu test yazılmadan önce schema.sql + defter.db bizzat okunarak
doğrulandı): mevcut Sozlesme#1 kaydı `olusturan_ajan='TSY'` ile yazılmış.
ana-is-akisi.md §6 açıkça "Sahip: Sözleşme ve Uyum rolü" (=HUK) diyor —
TSY'nin bu kaydı açması bir tutarsızlık (muhtemelen Aşama 5'in ilk uçtan uca
testinde iş akışını hızlı kurmak için basitleştirme yapılmış). Eski kayıt
süreç kuralı gereği SİLİNMEDİ (denetim izi, geçmiş test kanıtı) — yalnız
bu tutarsızlık ILERLEME.md'ye ve HUK/AJAN.md'ye not düşüldü. Bu test, HUK'un
GERÇEKTEN bu tabloya doğru şekilde yazabildiğini yeni bir kayıtla kanıtlıyor.

Senaryo: Teklif#3 (kapsam_id=2, durum='onay-bekliyor', K5 OnayTalebi#4
bekliyor) Kurucu tarafından onaylanır -> HUK, Teklif.kapsam_id ile beklenen
Kapsam#2 arasında çelişki kontrolü yapar (adım 6 kritik kural) -> Sozlesme
kaydı açar (olusturan_ajan='HUK').
"""
import sqlite3
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "defter.db")

if not os.path.exists(DB_PATH):
    raise SystemExit("defter.db yok — önce uctan-uca-test.py çalıştırılmalı")

con = sqlite3.connect(DB_PATH)
con.execute("PRAGMA foreign_keys = ON")

NOW = "2026-08-16T05:25:00+03:00"
hata_sayisi = 0


def eylem(ajan, tur, tablo, kayit_id, aciklama):
    con.execute(
        "INSERT INTO AjanEylemi (ajan_kod, eylem_zamani, eylem_turu, ilgili_kayit_tablosu, ilgili_kayit_id, aciklama) VALUES (?,?,?,?,?,?)",
        (ajan, NOW, tur, tablo, kayit_id, aciklama),
    )


# ---------------------------------------------------------------------------
# Ön koşul: Teklif#3 gerçekten 'onay-bekliyor' ve OnayTalebi#4 'bekliyor' mu?
# ---------------------------------------------------------------------------
teklif = con.execute("SELECT id, kapsam_id, durum FROM Teklif WHERE id=3").fetchone()
onay = con.execute("SELECT id, durum FROM OnayTalebi WHERE ilgili_kayit_tablosu='Teklif' AND ilgili_kayit_id=3").fetchone()
assert teklif == (3, 2, "onay-bekliyor"), f"Ön koşul hatalı: {teklif}"
assert onay[1] == "bekliyor", f"Ön koşul hatalı: {onay}"
print(f"ÖN KOŞUL DOĞRU — Teklif#3={teklif}, OnayTalebi#{onay[0]}={onay[1]}")

# ---------------------------------------------------------------------------
# Kurucu onaylıyor (K5) — gerçekçi karar, gerekçe kayıtlı
# ---------------------------------------------------------------------------
con.execute(
    "UPDATE OnayTalebi SET durum='onaylandi', karar_veren='Kurucu', karar_zamani=? WHERE id=?",
    (NOW, onay[0]),
)
con.execute(
    "UPDATE Teklif SET durum='onaylandi', son_degistiren='TIC', son_degisim_zamani=? WHERE id=3",
    (NOW,),
)
eylem("TIC", "durum-degistirdi", "Teklif", 3, "Kurucu onayı alındı (OnayTalebi K5), TIC durumu 'onaylandi' işledi ve HUK'a devretti")

# ---------------------------------------------------------------------------
# HUK: adım 6 kritik kural — kapsam-sözleşme çelişki kontrolü
# Teklif.kapsam_id (2) ile sözleşmeye referans verilecek Kapsam kaydının aynı
# olduğu doğrulanıyor (gerçek çelişki senaryosu değil — pozitif yol; negatif
# yol süreç kuralı gereği istisnası: bu testte simüle edilmedi çünkü şema düzeyinde
# zaten Teklif.kapsam_id tek bir Kapsam'a FK ile bağlı, çelişki yalnız HUK'un
# yanlış bir Kapsam id'sini elle seçmesiyle oluşabilir — bu bir süreç hatası,
# şema onu engellemiyor; bu gerçek bir tasarım açığı, aşağıda not edildi).
# ---------------------------------------------------------------------------
kapsam = con.execute("SELECT id, durum FROM Kapsam WHERE id=?", (teklif[1],)).fetchone()
assert kapsam is not None and kapsam[1] == "onaylandi", f"Kapsam çelişkisi: {kapsam}"
print(f"ADIM 6 ÇELİŞKİ KONTROLÜ GEÇTİ — Teklif#3.kapsam_id={teklif[1]} == Kapsam#{kapsam[0]} (durum={kapsam[1]})")

cur = con.execute(
    """INSERT INTO Sozlesme (teklif_id, taraflar, bedel, odeme_takvimi, teslim_takvimi,
        gizlilik, fikri_mulkiyet, sorumluluk_siniri, fesih, durum, olusturan_ajan,
        olusturma_zamani)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
    (3, "FLAMANGO (yüklenici) / Test Müşteri B Ltd. (müşteri)", 175000,
     "%50 peşin / %50 teslimde", "Kapsam belgesindeki adam-gün tahminine göre",
     "Karşılıklı standart gizlilik maddesi", "Üretilen kod müşteriye devredilir",
     "Sözleşme bedeliyle sınırlı", "30 gün önceden yazılı bildirimle",
     "imza-bekliyor", "HUK", NOW),
)
sozlesme_id = cur.lastrowid
eylem("HUK", "olusturdu", "Sozlesme", sozlesme_id, "Teklif#3 onaylandı, HUK sözleşmeye dönüştürdü (adım 6 çelişki kontrolü geçti)")

# ---------------------------------------------------------------------------
# Doğrulama
# ---------------------------------------------------------------------------
kayit = con.execute(
    "SELECT id, teklif_id, olusturan_ajan, durum FROM Sozlesme WHERE id=?", (sozlesme_id,)
).fetchone()
assert kayit == (sozlesme_id, 3, "HUK", "imza-bekliyor"), f"Sozlesme kaydı hatalı: {kayit}"
print(f"DOĞRULAMA GEÇTİ — Sozlesme#{sozlesme_id}: {kayit}")

log_sayisi = con.execute(
    "SELECT COUNT(*) FROM AjanEylemi WHERE ajan_kod='HUK' AND ilgili_kayit_tablosu='Sozlesme' AND ilgili_kayit_id=?",
    (sozlesme_id,),
).fetchone()[0]
assert log_sayisi == 1, f"AjanEylemi log sayısı hatalı: {log_sayisi}"
print(f"DOĞRULAMA GEÇTİ — HUK'un Sozlesme#{sozlesme_id} için AjanEylemi kaydı sayısı: {log_sayisi}")

# ---------------------------------------------------------------------------
# Negatif test: bedel NULL ile sözleşme açma denemesi (NOT NULL kısıtı)
# ---------------------------------------------------------------------------
try:
    con.execute(
        """INSERT INTO Sozlesme (teklif_id, taraflar, bedel, durum, olusturan_ajan, olusturma_zamani)
           VALUES (?,?,?,?,?,?)""",
        (3, "Eksik veri testi", None, "imza-bekliyor", "HUK", NOW),
    )
    hata_sayisi += 1
    print("BEKLENMEYEN: bedel NULL ile INSERT başarılı oldu, kısıt çalışmıyor")
except sqlite3.IntegrityError as e:
    print(f"NEGATİF TEST GEÇTİ — bedel NULL reddedildi: {e}")

con.commit()
print(f"\nToplam hata: {hata_sayisi} — kayıtlar defter.db'ye kalıcı yazıldı (denetim izi).")
con.close()
