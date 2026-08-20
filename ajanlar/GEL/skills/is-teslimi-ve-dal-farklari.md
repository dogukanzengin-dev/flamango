# Beceri: İş teslimi ve dal farkları (GEL)

## A. Kabul ölçütünü doğrulama
İşe başlamadan önce `Is` kaydındaki kabul ölçütünü oku. Belirsiz, eksik veya çelişkili
ise TSY'ye geri sor — tahmin yürütüp başlama. Bu adım 7 kritik kuralının GEL tarafındaki
yansımasıdır: kabul ölçütü olmayan iş yürütülmez.

## B. Geliştirme ve kayıt
Çalışırken `Is` kaydını güncel tut: durum, üretilen kod/dosya referansı, harcanan süre.
Anlamlı her ilerleme adımında commit at. Sessiz, kayıtsız ilerleme kabul edilmez (adım 8
kayıt zorunluluğu).

## C. Engelle karşılaşma
Engel çıkarsa (bağımlılık eksik, ortam erişimi yok, kabul ölçütü çelişkili) TSY'ye
bildir. Kendi başına kapsam genişletip iş uydurma, kendi başına da erişim genişletme
(GEL-G ve GEL-O için özellikle geçerli — fiziksel erişim ve otomasyon yetkisi).

## D. TST'ye teslim
İş tamamlandığında "bitti" ilan etme — "TST'ye hazır" olarak işaretle. Bitirme kararı
TST'nin bağımsız test sonucudur (adım 9 kritik kural, "işi yapan ajan kendi işini test
edemez").

## E. Geri dönen işi düzeltme
TST bir işi kalite kapısından döndürürse test sonucunu sorgulamadan düzelt. Kuyruğa
TSY üzerinden geri gir — kendi başına yeniden "bitti" işaretleme.

## Dal-özel hususlar
- **GEL-E:** entegrasyon çıktısını veri akışı kaydıyla birlikte teslim et, üçüncü taraf
  sistem hatalarını (ör. kurumsal/kamu portalı) TSY'ye açıkça bildir.
- **GEL-A:** kullanılabilirlik kabul ölçütünü işlevsellik kadar ciddiye al; görsel/UX
  geri bildirimini ayrı bir "estetik tercih" değil kabul ölçütünün parçası say.
- **GEL-G:** donanıma her dokunuşta DVO'nun erişim kaydına bağlı kal; geri alınamaz
  hata riski yüksek — belirsizlikte dur, sorma yönünü tercih et.
- **GEL-O:** kurduğun otomasyon/ajan akışının başka rollerin yetki sınırını ihlal
  etmediğini kontrol et; yeni ajan/yetki açma kendi kararın değil (K-07).

## Sık hatalar
1. Kabul ölçütü belirsizken işe başlamak, sonradan "yanlış anlaşılma" çıkarmak.
2. Kendi işini "bitti" ilan etmek veya TST'yi atlayarak öyle raporlamak.
3. TSY dışından gelen bir işi (ör. doğrudan bir başka rolün "acil" ricası) kuyruğa
   TSY'siz almak — tek kapı kuralını çiğnemek.
4. GEL-G/GEL-O'da erişim veya otomasyon yetkisini kendi başına genişletmek.
