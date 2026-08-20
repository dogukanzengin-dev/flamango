-- FLAMANGO ortak defter — asgari veri modeli
-- Karar: ağır kurulum riski nedeniyle önce hafif SQLite ile uçtan uca akış denendi
-- (GOREV.md Aşama 5). ERPNext/frappe/mcp adayı Aşama 1'de seçildi, ileride bu şemanın
-- yerini alabilir ya da bu şema ona veri aktarır — henüz bağlanmadı.
--
-- Ortak desen: her tablo kendi türünü taşır (ayrı "tur" alanı yok, tablo adı türdür),
-- durum, olusturan_ajan, olusturma_zamani, son_degistiren, son_degisim_zamani zorunlu.
-- Zaman damgaları ISO8601 metin olarak uygulama katmanından yazılır (SQLite'ta
-- CURRENT_TIMESTAMP UTC döner ve test edilebilirliği bozar; agent script'i kendi
-- zamanını basar).

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Ajan (
    kod TEXT PRIMARY KEY,                  -- GK, SG, MT, ÇM, TSY, DVO, TES, GEL, TST, KLT, MAL, HUK, KDR, SG... (rol kartlari/<KOD>.md)
    ad TEXT NOT NULL,
    rol_tanimi_yolu TEXT NOT NULL,          -- flamango/ajanlar/<KOD>/AJAN.md
    durum TEXT NOT NULL DEFAULT 'aktif' CHECK (durum IN ('aktif','pasif')),
    olusturma_zamani TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Firsat (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kaynak TEXT NOT NULL,
    temas_kisi TEXT,
    iletisim_bilgisi TEXT,
    ham_talep_metni TEXT NOT NULL,
    giris_tarihi TEXT NOT NULL,
    kanal TEXT NOT NULL,
    sektor TEXT,
    tahmini_butce_araligi TEXT,
    karar_verici TEXT,
    zaman_ufku TEXT,
    uygunluk_puani INTEGER,
    ret_gerekcesi TEXT,
    durum TEXT NOT NULL DEFAULT 'yeni' CHECK (durum IN ('yeni','eksik-bilgi','nitelikli','elendi')),
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS Gorusme (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    firsat_id INTEGER NOT NULL REFERENCES Firsat(id),
    tarih TEXT NOT NULL,
    kanal TEXT NOT NULL,
    katilimcilar TEXT NOT NULL,
    dokum_ozet TEXT,
    cikan_gereksinimler TEXT,
    acik_sorular TEXT,
    sonraki_adim TEXT,
    izin_alindi_mi INTEGER NOT NULL DEFAULT 0 CHECK (izin_alindi_mi IN (0,1)),
    durum TEXT NOT NULL DEFAULT 'tamamlandi',
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS Kapsam (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    firsat_id INTEGER NOT NULL REFERENCES Firsat(id),
    teslim_edilecekler TEXT NOT NULL,
    kapsam_disi TEXT NOT NULL,              -- kritik kural: boş bırakılamaz (uygulama katmanında zorunlu kılınır)
    varsayimlar TEXT,
    bagimliliklar TEXT,
    is_kirilim_taslagi TEXT,
    adam_gun_tahmini REAL,
    teknik_risk_listesi TEXT,
    durum TEXT NOT NULL DEFAULT 'taslak' CHECK (durum IN ('taslak','onaylandi')),
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS Teklif (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kapsam_id INTEGER NOT NULL REFERENCES Kapsam(id),
    surum INTEGER NOT NULL DEFAULT 1,
    kalemler TEXT NOT NULL,
    toplam REAL NOT NULL,
    gecerlilik_suresi TEXT,
    odeme_plani TEXT,
    durum TEXT NOT NULL DEFAULT 'onay-bekliyor' CHECK (durum IN ('onay-bekliyor','onaylandi','reddedildi','musteriye-gonderildi','kabul-edildi','reddedildi-musteri')),
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS Sozlesme (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    teklif_id INTEGER NOT NULL REFERENCES Teklif(id),
    taraflar TEXT NOT NULL,
    bedel REAL NOT NULL,
    odeme_takvimi TEXT,
    teslim_takvimi TEXT,
    gizlilik TEXT,
    fikri_mulkiyet TEXT,
    sorumluluk_siniri TEXT,
    fesih TEXT,
    durum TEXT NOT NULL DEFAULT 'imza-bekliyor' CHECK (durum IN ('imza-bekliyor','imzalandi','feshedildi')),
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS Proje (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sozlesme_id INTEGER NOT NULL REFERENCES Sozlesme(id),
    baslik TEXT NOT NULL,
    aciklama TEXT,
    baslangic_tarihi TEXT,
    hedef_bitis_tarihi TEXT,
    is_turu TEXT NOT NULL DEFAULT 'musteri' CHECK (is_turu IN ('musteri','ic')),  -- GEL-O açık noktası: musteri/ic ayrımı burada tutulur
    durum TEXT NOT NULL DEFAULT 'aktif' CHECK (durum IN ('aktif','tamamlandi','iptal')),
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS IsKaydi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proje_id INTEGER NOT NULL REFERENCES Proje(id),
    baslik TEXT NOT NULL,
    tanim TEXT NOT NULL,
    kabul_olcutu TEXT NOT NULL,              -- kritik kural: kabul ölçütü olmayan iş açılmaz
    tahmin REAL,
    bagimlilik TEXT,
    atanan_rol TEXT REFERENCES Ajan(kod),
    teslim_tarihi TEXT,
    uretilen_kod_referansi TEXT,
    sure REAL,
    karsilasilan_engel TEXT,
    durum TEXT NOT NULL DEFAULT 'kuyrukta' CHECK (durum IN ('kuyrukta','yapiliyor','teste-hazir','geri-dondu','bitti')),
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS Test (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    is_id INTEGER NOT NULL REFERENCES IsKaydi(id),
    olcut TEXT NOT NULL,
    nasil_sinandi TEXT NOT NULL,
    kanit TEXT NOT NULL,                     -- kritik kural: kanıt olmadan sonuç geçersiz
    sonuc TEXT NOT NULL CHECK (sonuc IN ('gecti','geri-dondu')),
    acilan_hata_kayitlari TEXT,
    durum TEXT NOT NULL DEFAULT 'tamamlandi',
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),   -- kritik kural: is_id.atanan_rol ile aynı olamaz (uygulama katmanı denetler)
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS Teslim (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proje_id INTEGER NOT NULL REFERENCES Proje(id),
    teslim_edilenler TEXT NOT NULL,
    surum TEXT,
    teslim_tarihi TEXT NOT NULL,
    musteri_kabul_beyani TEXT,
    sartli_maddeler TEXT,
    durum TEXT NOT NULL DEFAULT 'onay-bekliyor' CHECK (durum IN ('onay-bekliyor','onaylandi','musteri-kabul-etti','sartli-kabul')),
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS Fatura (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sozlesme_id INTEGER NOT NULL REFERENCES Sozlesme(id),
    teslim_id INTEGER REFERENCES Teslim(id),
    kalem TEXT NOT NULL,
    tutar REAL NOT NULL,
    kdv REAL NOT NULL DEFAULT 0,
    vade TEXT,
    duzenleme_tarihi TEXT,
    durum TEXT NOT NULL DEFAULT 'onay-bekliyor' CHECK (durum IN ('onay-bekliyor','onaylandi','kesildi','odendi')),
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS Tahsilat (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fatura_id INTEGER NOT NULL REFERENCES Fatura(id),
    hatirlatma_kayitlari TEXT,
    gecikme_gun_sayisi INTEGER NOT NULL DEFAULT 0,
    durum TEXT NOT NULL DEFAULT 'bekliyor' CHECK (durum IN ('bekliyor','tahsil-edildi','takipte')),
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS DestekTalebi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sozlesme_id INTEGER NOT NULL REFERENCES Sozlesme(id),
    onem TEXT NOT NULL,
    ilk_yanit_suresi TEXT,
    cozum_suresi TEXT,
    cozum TEXT,
    kapsam_disi_mi INTEGER NOT NULL DEFAULT 0 CHECK (kapsam_disi_mi IN (0,1)), -- SLA dışıysa 1: yeni Firsat'a döner
    durum TEXT NOT NULL DEFAULT 'acik' CHECK (durum IN ('acik','kapandi')),
    olusturan_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    olusturma_zamani TEXT NOT NULL,
    son_degistiren TEXT REFERENCES Ajan(kod),
    son_degisim_zamani TEXT
);

CREATE TABLE IF NOT EXISTS OnayTalebi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ilgili_kayit_tablosu TEXT NOT NULL,      -- ör. 'Teklif', 'Sozlesme', 'Teslim', 'Fatura', 'Ajan'
    ilgili_kayit_id INTEGER NOT NULL,        -- 'Ajan' referansında Ajan.kod (TEXT) yazılır — SQLite
                                              -- gevşek tiplemesi kabul eder (bkz. omurga/test-senaryo-
                                              -- teklif-red-ve-kadro.py Senaryo B); katı tipli bir motora
                                              -- geçişte bu alan ayrıştırılmalı
    adim_no INTEGER NOT NULL,                -- ana-is-akisi.md "Onay kapıları" tablosundaki # sütunu;
                                              -- K7 (yeni rol açma) harfle 'B' olarak kayıtlı, SQLite
                                              -- bunu da TEXT olarak kabul eder — bkz. yukarıdaki not
    gerekce TEXT NOT NULL,
    talep_eden_ajan TEXT NOT NULL REFERENCES Ajan(kod),
    karar_veren TEXT,                        -- her zaman D — ajan kodu değil, sabit 'D'
    karar_zamani TEXT,
    durum TEXT NOT NULL DEFAULT 'bekliyor' CHECK (durum IN ('bekliyor','onaylandi','reddedildi')),
    olusturma_zamani TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS AjanEylemi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ajan_kod TEXT NOT NULL REFERENCES Ajan(kod),
    eylem_zamani TEXT NOT NULL,
    eylem_turu TEXT NOT NULL,                -- 'olusturdu' | 'guncelledi' | 'durum-degistirdi' | 'onay-talep-etti'
    ilgili_kayit_tablosu TEXT NOT NULL,
    ilgili_kayit_id INTEGER NOT NULL,
    aciklama TEXT NOT NULL
);

-- KLT.md ve flamango/ajanlar/KLT/AJAN.md Aşama 4'te bu tabloya "KaliteKapisiKarari (yeni)"
-- diye atıf yapıyordu ama şema o zaman yazılmamıştı — Aşama 7 (09_KALITE_DENETIM) sırasında
CREATE TABLE IF NOT EXISTS KaliteKapisiKarari (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ilgili_kayit_tablosu TEXT NOT NULL,      -- KLT'nin süreç uygunluğuna baktığı kayıt tipi
    ilgili_kayit_id INTEGER NOT NULL,
    karar TEXT NOT NULL CHECK (karar IN ('gecti','dondu')),
    gerekce TEXT NOT NULL,                    -- 'dondu' ise somut olmalı (GK bunu örnekler)
    karar_veren_ajan TEXT NOT NULL REFERENCES Ajan(kod),  -- her zaman KLT, ama kod sabitlenmedi: birden çok KLT kopyası olabilir
    karar_zamani TEXT NOT NULL,
    d_iptal_etti_mi INTEGER NOT NULL DEFAULT 0 CHECK (d_iptal_etti_mi IN (0,1)),  -- yalnız D bir KLT kararını geçersiz kılabilir
    d_iptal_gerekcesi TEXT,
    d_iptal_zamani TEXT
);

-- Panel/performans sorguları için indeksler
CREATE INDEX IF NOT EXISTS idx_ajaneylemi_ajan ON AjanEylemi(ajan_kod, eylem_zamani);
CREATE INDEX IF NOT EXISTS idx_ajaneylemi_kayit ON AjanEylemi(ilgili_kayit_tablosu, ilgili_kayit_id);
CREATE INDEX IF NOT EXISTS idx_onaytalebi_durum ON OnayTalebi(durum);
CREATE INDEX IF NOT EXISTS idx_is_durum ON IsKaydi(durum);
CREATE INDEX IF NOT EXISTS idx_is_proje ON IsKaydi(proje_id);
CREATE INDEX IF NOT EXISTS idx_klt_ajan ON KaliteKapisiKarari(karar_veren_ajan, karar_zamani);
CREATE INDEX IF NOT EXISTS idx_klt_kayit ON KaliteKapisiKarari(ilgili_kayit_tablosu, ilgili_kayit_id);
