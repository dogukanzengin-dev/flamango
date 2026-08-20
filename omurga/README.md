# FLAMANGO omurga — ortak defter

## Karar (Aşama 5, süreç kuralları)

Ağır kurulum riskli olduğu için **önce hafif bir yerel defter** kuruldu: SQLite,
tek dosya (`defter.db`), şema `schema.sql`. Amaç 09:00'a kadar uçtan uca çalışan bir
şey olsun. ERPNext + frappe/mcp (Aşama 1'de güçlü aday olarak işaretlendi,
`flamango/00-analiz/01-aday-degerlendirme.md`) bu defterin yerini alabilir ya da
buradan veri devralabilir — henüz bağlanmadı, karar Kurucu'ya bırakıldı
(bkz. `99_D_TARAFINDAN_DOLDURULACAK/BEKLEYEN-KARARLAR.md`).

## Şema kaynağı

"Deftere yazılan kayıt türleri" listesinden türetildi: Firsat, Gorusme, Kapsam,
Teklif, Sozlesme, Proje, IsKaydi (SQL'de `Is` ayrılmış kelimeyle çakıştığı için
yeniden adlandırıldı), Test, Teslim, Fatura, Tahsilat, DestekTalebi, Ajan,
AjanEylemi, OnayTalebi.

**Ek (Aşama 7'de fark edilen boşluk, 04:15 turu):** `KaliteKapisiKarari` bu listede yoktu
ama `flamango/ajanlar/KLT/AJAN.md` (Aşama 4) KLT'nin bu tabloya yazacağını zaten
varsayıyordu. Şema o zaman eksik bırakılmıştı — `09_KALITE_DENETIM/01-tamamlanmis-tanimi-
kalite-kapisi-denetim-performans.md` yazılırken eklendi (karar gecti/dondu, gerekçe,
Kurucu'nun iptal yolu). Bkz. o belgenin §5-6.

Ortak desen: her kayıt türü ayrı tablo (tablo adı = tür, ayrı "tur" sütunu yok),
her tabloda `durum`, `olusturan_ajan`, `olusturma_zamani`, `son_degistiren`,
`son_degisim_zamani`. `AjanEylemi` her hareketi kütüğe yazar — Aşama 8 (izleme
paneli) bu tablodan beslenecek.

## İş akışındaki kritik kurallar → şemada nasıl uygulandı

- Adım 4 "kapsam dışı boş bırakılamaz" → `Kapsam.kapsam_disi` NOT NULL.
- Adım 5/6/10/11 insan onayı zorunlu adımlar → `OnayTalebi` tablosu, `durum`
  'bekliyor' başlar, yalnız `karar_veren='Kurucu'` ile 'onaylandi' olabilir (uygulama
  katmanında zorunlu kılınır — SQLite düzeyinde D dışı onay verilmesini engelleyen
  bir CHECK yok, bu bilinçli: onay veren her zaman "D" sabit değeri, ajan kodu değil).
- Adım 7 "kabul ölçütü olmayan iş açılmaz" → `IsKaydi.kabul_olcutu` NOT NULL
  (test edildi, bkz. `uctan-uca-test.py` sonu).
- Adım 9 "işi yapan ajan kendi işini test edemez" → şemada CHECK yok (iki ayrı
  ajan kodu farklı olmalı), bu kural uygulama/ajan sistem promptu seviyesinde
  zorunlu kılınıyor (TST/GEL system-prompt.md dosyalarına bakınız); şemaya
  eklenmedi çünkü `IsKaydi.atanan_rol` ile `Test.olusturan_ajan` karşılaştırması
  trigger gerektirir, bu aşamada gereksiz karmaşıklık — not düşüldü.
- Adım 13 "SLA dışı talep yeni iştir" → `DestekTalebi.kapsam_disi_mi` bayrağı;
  1 ise yeni `Firsat` kaydı açılması gerektiğini işaretler (otomatik açmıyor,
  bilinçli — kapsam dışı karar insan/ajan değerlendirmesi gerektirir).

## Uçtan uca test

`uctan-uca-test.py` sıfırdan `defter.db` kurar, gerçekçi bir zincir işler:
Firsat → Gorusme → Kapsam → Teklif (+OnayTalebi, Kurucu onayı simülasyonu) → Sozlesme
→ Proje → IsKaydi → Test. Sonunda:
1. Zincirin JOIN ile tek satırda, kayıpsız okunabildiğini doğrular.
2. `AjanEylemi` kayıt sayısını basar (panel besleme kanıtı).
3. `kabul_olcutu=NULL` ile iş açmayı dener, NOT NULL kısıtının reddettiğini doğrular.

Çalıştırma: `python3 uctan-uca-test.py` (defter.db'yi sıfırdan kurar, tekrar
çalıştırılabilir).

Ek senaryo testleri (`test-senaryo-*.py`) `uctan-uca-test.py`'nin bıraktığı GERÇEK
defter.db üzerine çalışır, silmez/yeniden kurmaz — kayıtları denetim izi olarak kalıcı
bırakılır. **Kural: bir senaryo `Ajan.durum` değiştiriyorsa (aktif↔pasif) gerçek/aktif bir
role değil, sentetik bir test koduna (`STJ`, `STJ2`, ...) dokunmalı** — aksi halde test,
gerçek 16 rollük kadro anlatısını (panel/sabah özeti) bozar. Bu kural `test-senaryo-rol-
emeklilik.py`de bir tasarım hatası yapılıp commit'ten önce fark edilerek geri alındıktan
sonra eklendi (06:40 turu, ILERLEME.md).

## Bilinen tablo adı tutarsızlığı — düzeltildi (06:55 turu)

`flamango/ajanlar/*/arac-yetkileri.yaml` dosyalarının 16'sı taranıp `schema.sql`'deki
gerçek tablo adlarıyla karşılaştırıldı. İki tür sorun bulundu, ikisi de düzeltildi:

1. **Yanlış ad (rename kaçmış):** KDR, MAL, TST dosyalarında `Is_tablosu` yazıyordu; asıl
   tablo `IsKaydi` (bkz. yukarıdaki not — "Is" SQL ayrılmış kelimesiyle çakıştığı için
   `IsKaydi` oldu, ama bu üç yaml o rename'den sonra hâlâ eski adı kullanıyordu). Üçü de
   `IsKaydi_tablosu` olarak düzeltildi.
2. **Var olmayan tabloya "aktif" erişim iddiası:** KDR (`yetki_matrisi_tablosu`), MAL
   (`muhasebe_kaydi_tablosu`), HUK (`uyum_kontrol_kaydi_tablosu`), PZ (`kampanya_tablosu`,
   `icerik_tablosu`, `vaka_calismasi_tablosu`) — bu 6 tablo `schema.sql`'in 16 tablosunda
   yok, ama `ortak_defter: statu: aktif` bloğunun altında listelenip fiilen var gibi
   gösteriliyordu. Her biri kendi dosyasında ayrı bir `statu: planlandi` alt bloğuna
   taşındı (dosyadaki `performans_esikleri`/`fiyat_matrisi`/`uyum_sablonlari`/`yayin_kanali`
   ile aynı desen), gerçek durum netleşti: bu 6 kayıt türü Aşama 5'in bir sonraki
   sürümünde şemaya eklenmeyi bekliyor, şu an ortak deftere yazılamıyor.

Doğrulama: `python3 -c "import yaml; yaml.safe_load(open(f))"` ile 5 dosyanın tamamı
sözdizimi olarak geçerli, ardından `grep` ile `Is_tablosu` ve "aktif" bloğu altında kalan
şema-dışı tablo adı kalmadığı doğrulandı.

## Kapsam dışı (bu turda yapılmadı)

- Ajan kadrosunun 16 rolünün tamamı `Ajan` tablosuna işlenmedi — testte yalnız
  zincirde kullanılan 6 rol eklendi. Sıradaki adım bunu `flamango/ajanlar/KADRO.md`
  dosyasından okuyup topluca eklemek olabilir.
- Panel (Aşama 8) bu deftere henüz bağlanmadı.
- Kurucu onayı akışı gerçek bir bildirim/onay mekanizmasına bağlanmadı — bu turda
  yalnız veri modeli ve tek yönlü test var.
