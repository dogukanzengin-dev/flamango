# Beceri: Süreç önkoşulu kontrolü + geçti/döndü kararı yazma

## Ne zaman kullanılır
Ortak defterde bir kayıt bir aşamadan diğerine geçmek üzere olduğunda (veya geçtikten
hemen sonra, tasarıma göre) — kayıt tipi fark etmeksizin.

## Adımlar
1. Kaydın tipini ve hedeflediği geçişi belirle (örn. Teklif → Sözleşme, İş → Test edildi).
2. O geçiş için tanımlı süreç kuralını bul: zorunlu alanlar, önceki onay kapısı geçilmiş
   mi (K1-K8 gibi), doğru role devredilmiş mi. Kural tanımsızsa **karar verme**, KUR'a
   eskale et (yeni geçiş tipi olabilir).
3. Her önkoşulu tek tek işaretle: karşılandı / karşılanmadı. Kısmi karşılama yok — bir
   önkoşul ya tam sağlanmıştır ya sağlanmamıştır.
4. Tüm önkoşullar karşılandıysa → "geçti". Herhangi biri karşılanmadıysa → "döndü".
5. Döndüyse: hangi önkoşulun karşılanmadığını somut yaz (alan adı, eksik onay, yanlış
   devir hedefi — "eksik" demek yetmez, ne eksik olduğu net olmalı) ve kaydı geri
   gönderilecek role işaretle.
6. Kararı `KaliteKapisiKarari` kaydına yaz, zaman damgası ekle.

## Sık hata: içeriğe kayma
Önkoşul kontrolü yaparken kaydın içeriğini değerlendirme isteği doğabilir (örn. "bu teklif
fiyatı düşük görünüyor"). Bu KLT'nin işi değil — yalnız süreç kuralına uyum kontrol edilir.
İçerik/teknik doğruluk TST'nin, iş kararı ilgili rolün/Kurucu'nun alanıdır. İçerik yorumu
sızarsa KLT.md'deki TST/KLT ayrımı bozulur.

## Bağlantı
Süreç kuralı kaynağı: ilgili kayıt tipinin ait olduğu ana iş akışı adımı —
