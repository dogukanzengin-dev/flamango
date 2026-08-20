# Bilinen tasarım eksikleri — özet (05:50 turu)

Amaç: Aşama 4-11 arasında 16 ajan paketinin `AJAN.md` "Bağımlılık"/"Doğrulama"
bölümlerine dağılmış, gerçek testle doğrulanmış ama şema düzeyinde henüz karşılığı
olmayan noktaları tek yerde toplamak. Bu belge **yeni karar açmaz** — süreç kuralları
gereği hiçbiri fonksiyonel hata değil, hepsi "iş fiilen yürüyor ama şema/vokabüler tam
oturmuyor" tipi netleştirme notu. Amaç Aşama 12 (sabah özeti) yazılırken dağınık notları
tek tek taramak zorunda kalmamak.

Her madde: hangi ajan, ne eksik, hangi kanıtla bulundu, önerilen (uygulanmamış) çözüm.

## 1. KUR — ÇÖZÜLDÜ (07:15 turu)
`flamango/ajanlar/KUR/AJAN.md`. Bu madde önceden "KUR hiç somut tabloya yazmıyor,
16 rolün test edilmemiş listesinden hariç" diyordu — bu iddia iki noktada yanlış çıktı:
(1) 06:40 turunda (rol emekliliği senaryosu) KUR zaten `AjanEylemi`'ye gerçek bir kayıt
yazmıştı (`eylem_turu='guncelledi'`, KDR'nin emeklilik önerisini Kurucu'ya iletme adımı) —
fark edilmemiş, belge güncellenmemişti. (2) Bu turda önerilen çözüm (aşağıda) fiilen
uygulandı ve test edildi: `flamango/omurga/test-senaryo-kur-politika.py`, KUR'un
"aylık mali/uyum rapor kaydı" ve "politika sürüm güncellemesi" yeteneklerini
`AjanEylemi`'ye `eylem_turu='politika-guncelledi'` ile (Proje#1 ve Sozlesme#1'e bağlı)
yazdı — TÜMÜ GEÇTİ. Şema değişikliği gerekmedi. **16/16 rolün tamamı artık gerçek
`defter.db` üzerinde en az bir kez test edilmiş durumda.**
**Önerilen (uygulanmamış):** `AjanEylemi`'ye `eylem_turu='politika-guncelledi'` gibi
serbest-metin bir kayıt tipiyle loglama — şema değişikliği gerektirmez, KDR/DVO'nun
kullandığı desenle aynı.

## 2. GK — çakışma çözme/eskalasyon devri hiçbir tabloya oturmuyor
`flamango/ajanlar/GK/AJAN.md` §Doğrulama madde 2. `OnayTalebi`'de GK'nin
doldurabileceği "yönlendirme/öncelik" alanı yok; `AjanEylemi`'de GK'ye ait 0 kayıt.
İki somut çözüm önerildi (uygulanmadı): (a) `OnayTalebi`'ye `devreden_ajan`/
`eskale_zamani` alanı, (b) `AjanEylemi`'ye `eylem_turu='eskalasyon-devraldi'` (şema
değişikliği gerektirmeyen).

## 3. DVO — iki ayrı boşluk
`flamango/ajanlar/DVO/AJAN.md` §Bağımlılık. (a) "Ortam/erişim kaydı" (kim hangi ortama
ne zaman erişti) durağan bir kayıt, `AjanEylemi`'nin zorunlu `ilgili_kayit_tablosu/
ilgili_kayit_id` alanlarına oturmuyor — tek bir iş kaydına bağlı değil. (b)
`AjanEylemi.eylem_turu`'nun önerilen 4 değeri (olusturdu/guncelledi/durum-degistirdi/
onay-talep-etti) DVO'nun veto/durdurma eylemini tam karşılamıyor; testte
`durum-degistirdi` + `aciklama`'da "VETO" etiketiyle geçici çözüldü.

## 4. KDR — üç ayrı ölçüt boşluğu
`flamango/ajanlar/KDR/AJAN.md` §Doğrulama sonu. (a) "Kalite kapısından dönme sayısı"
ölçütü `KaliteKapisiKarari` ile JOIN gerektirir, test edilmedi. (b) "Eskalasyon oranı"
ve "iş tamamlama süresi" için `IsKaydi.baslama/bitis` gibi zaman damgalı ham veri
gerekir, şu an yalnız `eylem_zamani` var. (c) `Ajan` tablosunda "yetki matrisi" için
sütun/tablo yok — `arac-yetkileri.yaml` dosyaları statik YAML, KDR'nin bunları dinamik
güncellediği bir mekanizma yok.

## 5. HUK — iki ayrı boşluk
`flamango/ajanlar/HUK/AJAN.md` §Doğrulama. (a) Mevcut `Sozlesme#1` kaydı yanlışlıkla
`olusturan_ajan='TSY'` ile yazılmış (ana-is-akisi.md §6 sahibi HUK diyor) — denetim izi
olduğu için düzeltilmedi, yalnız not düşüldü; yeni `Sozlesme#2` doğru sahiplikle yazıldı.
(b) Adım 6 kapsam-sözleşme çelişki kontrolü şema düzeyinde zorlanmıyor, yalnız
`Teklif.kapsam_id`'nin tek bir `Kapsam`'a FK bağlılığına dayanıyor — süreç kontrolü
olarak kalıyor, gerçek çelişki senaryosu simüle edilmedi.

## 6. PZ — iki ayrı kavramsal alan
`flamango/ajanlar/PZ/AJAN.md` §53-57. (a) "Kampanya kaydı" ve "vaka çalışması taslağı"
için ayrı tablo yok. (b) `Firsat` tablosunun hangi Proje/Teslim'den türediğine dair FK
referansı yok, yalnız serbest metinde belirtilebiliyor.

## 7. Şema tip tutarsızlığı (K7 senaryosunda ortaya çıktı)
`flamango/omurga/schema.sql` yorumu. `OnayTalebi.adim_no`/`.ilgili_kayit_id` INTEGER
tanımlı, ama K7 (kadro onayı) harfle ('B') ve `Ajan.kod` TEXT — SQLite gevşek
tiplemesiyle çalışıyor (`typeof()` ile doğrulandı) ama katı tipli bir motora geçişte
kırılır. Şemaya açıklayıcı yorum eklendi, tablo değiştirilmedi.

## Ortak desen
Yukarıdaki 7 maddenin hiçbiri şu an işi durdurmuyor — hepsi ya serbest-metin alanlarla
(`aciklama`, `eylem_turu`) geçici çözülüyor ya da düşük hacimde olduğu için henüz
gerekmiyor. Hepsi aynı çözüm ailesine giriyor: `AjanEylemi`'nin serbest-metin
`eylem_turu`/`aciklama` alanlarını yeni sabit değerlerle genişletmek (şema değişikliği
gerektirmez) **veya** ölçek büyüyünce (K-06/K-07'nin pazar bulgularıyla tutarlı şekilde
gerçek müşteri hacmi oluşursa) yeni tablo/sütun açmak. Şimdilik erken optimizasyon
olur (süreç kuralları) — Kurucu'nun kararı ya da somut hacim artışı beklenmeli, yeni Bekleyen
Karar açılmadı.

## Kapsam dışı bırakılan (bilinçli, tekrar test edilmeyecek)
KUR madde 1 ile aynı aile ama ayrı: yukarıdaki liste "iş fiilen test edildi ama şema tam
oturmadı" durumları içindir. KUR ise "iş hiç test edilemedi çünkü yazacağı somut bir şey
yok" durumu — kategorik olarak farklı, ayrı ele alınmalı (madde 1'de işaretlendi).

## 8. Omurga test script'leri idempotent DEĞİL — `defter.db` üzerinde körü körüne tekrar çalıştırılmamalı
07:20 turunda 10 test script'i (`omurga/test-senaryo-*.py` + `uctan-uca-test.py`) statik
olarak (çalıştırmadan) incelendi: 8'i `defter.db`'ye INSERT yapıyor, bunlardan **7'si**
eklemeden önce "bu kayıt zaten var mı" kontrolü yapmıyor (yalnız `test-senaryo-kur-
politika.py` mevcut satır sayısını okuyup üstüne ekliyor). Otomatik artan `id`'li
tablolara (`AjanEylemi`, `Teklif`, `Teslim`, `Fatura`, `Sozlesme`, `Gorusme`, `Kapsam`,
`IsKaydi`, `Firsat`) yazan script'ler ikinci kez çalıştırılırsa **hatasız ama sessizce**
yinelenen satırlar üretir — bu, KDR'nin performans agregasyonunu (`ajan_kod,eylem_turu`
sayımı) ve ileride yapılacak gerçek/test verisi ayrımını bozar. İstisna:
`test-senaryo-teklif-red-ve-kadro.py`'nin `Ajan(kod='STJ')` eklemesi PK çakışmasıyla
**gürültülü** başarısız olur (güvenli, ama kasıtlı değil, tesadüfen PK'lı bir tabloya
yazdığı için). Ölçüm: bu turda `AjanEylemi` = 36 satır, `Firsat` = 3 satır (temel değer,
gelecek turlar karşılaştırabilir). **Sonuç:** yeni tablo/kontrol AÇILMADI (kural 1 —
düşük hacimde, tek geliştiricili ilk geliştirme sürümünde risk düşük); bunun yerine kural kondu:
bir script'i "yeniden doğrulamak" gerekirse `defter.db`'yi önce bir kopyaya
(`cp defter.db /tmp/defter-test-kopya.db`) alıp orada çalıştır, gerçek defteri kirletme.

**Kapsam netleştirmesi (07:35 turu):** yukarıdaki bulgu yalnız `omurga/test-senaryo-*.py` +
`uctan-uca-test.py` script'lerini kapsıyor. `flamango/panel/` ve `flamango/iletisim/`
script'leri **ayrı incelendi ve bu açığı taşımıyor**: `panel/veri_katmani.py`,
`panel/sunucu.py`, `iletisim/onay_kuyrugu.py`, `iletisim/gunluk_ozet.py` dördü de
`defter.db`'ye `file:...?mode=ro` ile bağlanıyor (hiç yazma yok, idempotency sorusu
geçersiz). Tek yazan script `iletisim/onay_uygula.py`; kodu okununca (satır 41-45) UPDATE'ten
önce `mevcut_durum != "bekliyor"` kontrolü yapıp aksi halde hiç yazmadan `ValueError`
fırlattığı görüldü — ikinci çağrıda sessiz yineleme değil, gürültülü ve güvenli hata. Yani
gerçek üretim yolunda (panel + iletisim) bu tasarım açığı yok; yalnız ilk geliştirme sürümünün kendi
test script'lerinde var.
