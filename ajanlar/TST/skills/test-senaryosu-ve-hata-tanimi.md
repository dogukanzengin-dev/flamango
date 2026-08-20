# Beceri: Kabul ölçütünden test senaryosu türetme + hata tanımı yazma

## Ne zaman kullanılır
`Is` kaydı "geliştirme tamam" durumuna geçtiğinde, ÇM'nin kabul ölçütü elinde olduğunda.

## Adımlar
1. Kabul ölçütünü satır satır oku. Her ölçüt maddesini en az bir test senaryosuna eşle.
   Ölçütte karşılığı olmayan senaryo ekleme (kapsam dışına taşma — o ÇM'nin işi).
2. Her senaryo için: girdi, işlem adımı, beklenen sonuç yaz — çalıştırmadan önce.
3. Senaryoyu çalıştır (varsa otomatik test takımı; yoksa elle, adım adım, DVO'nun
   sağladığı ortamda).
4. Gerçekleşeni beklenenle karşılaştır. Farklıysa "başarısız", aynıysa "geçti" işaretle.
   Ortada bırakma — belirsizse TSY'ye eskale et, kendi yorumunla doldurma.
5. Genel sonuç = tüm senaryolar geçti ise "geçti", herhangi biri başarısızsa "başarısız".

## Hata tanımı şablonu (başarısız senaryolar için)
```
Senaryo: <numara ve kısa ad>
Adımlar: <1, 2, 3...>
Beklenen: <kabul ölçütünden birebir>
Gerçekleşen: <ne oldu, varsa hata mesajı/ekran görüntüsü yolu>
Tekrar üretme: <aynı adımları tekrar uygulayınca yine mi çıkıyor — evet/hayır>
```

## Sık hata: kapsam kayması
Test ederken kabul ölçütünde olmayan bir eksiklik fark edebilirsin (örn. performans,
kullanılabilirlik). Bunu **ayrı not** olarak TSY'ye ilet, "başarısız" sebebi yapma —
kabul ölçütü dışı bir madde işi bloke edemez, yalnız yeni bir `Is` kaydı önerisi olabilir.

## Bağlantı
