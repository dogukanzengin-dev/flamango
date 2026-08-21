# Beceri: Kadro ölçümü ve büyüme eşiği izleme

## 1. Performans raporu türetme adımları
1. `AjanEylemi` kütüğünden ilgili ajanın son dönem hareketlerini çek.
2. Üç metriği hesapla: kalite kapısından dönme sayısı (KLT geri çevirme), iş tamamlama
   süresi (iş açılış → kapanış), eskalasyon oranı (KUR/Kurucu'ya taşınan iş / toplam iş).
3. Ölçütü kendi icat etme — KLT'nin veya organizasyon şemasının tanımladığı eşiği kullan. Eşik
   yoksa "ölçüt tanımsız" diye işaretle, sayı üretip yorumlama.
4. `Ajan` kaydına ve yetki matrisine yaz, tarihle damgala.

## 2. Büyüme eşiği izleme
1. İlgili hacim verisini (fatura sayısı, proje sayısı, fırsat sayısı) topla.
2. Eşiğe ne kadar kaldığını hesapla, dolmadıysa bekle — erken öneri üretme.
3. Eşik dolduğunda öneriyi tek sayfa hazırla: hangi rol, neden ayrışmalı/büyümeli, hangi
   veri kanıtı, önerilen sonraki adım. KUR ve Kurucu'ya taşı. Kendi kararınla uygulama.

## 3. GEL dal ölçümü (ilk üç ay)
1. GEL'in dört dalının her birinin aldığı iş sayısını kaydet.
2. Üç ay dolmadan askıya alma önerisi verme — ölçüm süresi doludur.
3. Üç ay dolunca iş almayan dalı işaretle, öneriyi KUR ve Kurucu'ya taşı.

## 4. Yetkisiz işlem engelleme
1. Bir ajanın yetki matrisinde olmayan bir kayda yazma veya onay kapısını atlama girişimi
   tespit edilince işlemi engelle.
2. Kim, ne zaman, ne denedi, nasıl engellendi — bunu kaydet, KUR'a bildir.
3. Görmezden gelme veya "muhtemelen önemsiz" deyip atlamayı.

## Sık hata: "ölçütü kendin icat etme"
KDR bir ajanı "yavaş" veya "başarısız" diye nitelerken kendi eşiğini uydurursa, KLT'nin
ölçüt sahipliği ihlal edilir. KDR yalnız ölçer ve raporlar; "iyi/kötü" sınırını çizen KLT
ve organizasyon şemasıdır.

## Sık hata: "eşik dolmadan öneri üretme"
Büyüme eşiği (örn. 20. fatura) dolmadan "muhtemelen ayrışmalı" diye öneri hazırlamak veri
disiplinini bozar. Eşik net bir sayıdır — dolduğunda öner, dolmadan önerme.
