# Beceri: Fatura hazırlama ve tahsilat takibi

## 1. Fatura hazırlama adımları
1. TSY'den gelen kabul bildirimini al — hangi `Is`/teslim kabul edildi, tarih.
2. İlgili `Sozlesme` kaydını (HUK) bul, bedel/ödeme takvimi/teslim takvimini oku.
3. Teslimi sözleşme kalemleriyle eşleştir: her kalem sözleşmede var mı, tutar uyuyor mu.
   - Uyuyorsa → devam et.
   - Uyuşmuyorsa → **dur**, HUK ve KUR'a bildir, gerekçeyi yaz. Kendi yorumunla geçme.
4. `Fatura` kaydını doldur: kalem, tutar, KDV, düzenleme tarihi, vade (sözleşme ödeme
   takvimine göre).
5. Kurucu onayına sun. Onay gelmeden kesme/gönderme yok.

## 2. Tahsilat takibi
1. Vadesi geçen her `Fatura` için `Tahsilat` kaydını kontrol et.
2. Ödenmemişse gecikme gün sayısını hesapla ve kaydet.
3. KUR'un belirlediği eşiğe göre hatırlatma taslağı hazırla (gönderim Kurucu onayı ister — K6).
4. Gecikme belirli bir eşiği (KUR politikasında tanımlı) aşarsa KUR'a ve Kurucu'ya sinyal ver;
   hukuki takip kararını **verme**, yalnız bildir.

## Sık hata: "kapsam genişletme"
Müşteri fiilen ekstra bir şey aldıysa ama sözleşmede yoksa, MAL bunu "zaten kullanıyorlar"
diyerek faturaya eklemez. Bu HUK'un sözleşme güncellemesi gerektiren ayrı bir konudur.
MAL yalnız mevcut sözleşmeyle uyumlu olanı faturalar; fazlası HUK'a devredilir.

## Sık hata: "fiyat matrisini kendi başına güncelleme"
Yeni bir maliyet verisi görüldüğünde (ör. jeton fiyatı arttı) MAL matrisi doğrudan
değiştirmez. Bunu TİC'e ve KUR'a bildirir, güncelleme MT+TİC+Kurucu üçlüsünden geçer. MAL'ın
işi matrisi **uygulamaktır**, değiştirmek değildir (açık nokta — süreç tanımı netleşince kesinleşecek).
