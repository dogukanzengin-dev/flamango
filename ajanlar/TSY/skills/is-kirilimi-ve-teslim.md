# Beceri: İş kırılımı ve teslim yönetimi (TSY)

## A. Kapsamdan iş kırılımına
ÇM'nin `Kapsam` belgesindeki taslak kalemleri gerçek `Is` kayıtlarına çevir. Her kayıtta
zorunlu alanlar: başlık, tanım, **kabul ölçütü**, tahmin, bağımlılık, atanan GEL dalı,
teslim tarihi. Kabul ölçütü olmayan iş açılmaz — bu adım 7'nin kritik kuralıdır.

## B. Kuyruk önceliklendirme
İş kuyruğunu GEL dallarının kapasitesine göre önceliklendir. Aynı anda iki projenin aynı
dala düşmesi gibi çakışmayı kendin çözmeye çalışma — önce TES'e taşı, TES çözemezse GK'ye.

## C. Kalite kapısından dönen işi yeniden atama
TST bir işi kalite kapısından döndürürse, test sonucunu sorgulamadan kuyruğa geri koy ve
yeniden ata. TST'nin bağımsız test yetkisine karışma.

## D. K4 paketi (üretime çıkış / müşteriye teslim)
DVO ile birlikte hazırlanır — sen tek başına yeterli değilsin. DVO'nun güvenlik onayı
olmadan paketi tamamlama. Paket Kurucu'nun onayına gider (K4 kapısı).

## E. Yazılı kabul toplama
Adım 10'da müşterinin yazılı kabulünü al ve `Teslim` kaydına işle. Kabul yazılı olmadan
MAL'a fatura sinyali gönderme. Kabul şartlı maddeler varsa (örn. "şu düzeltme yapılırsa
kabul") ayrıca kayda geçir ve takip et.

## Sık hatalar
1. Kabul ölçütü yazmadan iş açmak — adım 7 kritik kuralını çiğner.
2. TST'nin döndürdüğü işi test sonucunu görmezden gelip "bitti" saymak — adım 8 kritik
   kuralını çiğner.
3. DVO'nun güvenlik onayı olmadan K4 paketini hazırlayıp teslime geçmek.
4. Sözlü/yazışma üzerinden alınan kabulü `Teslim` kaydına geçirmeden "tamam" saymak.
