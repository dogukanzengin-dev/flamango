# Beceri: Dağıtım ve Güvenlik Denetimi (DVO)

## A. Ortam hazırlığı ve erişim kaydı
GEL dalı bir işe başlamadan önce geliştirme/test/üretim ortam ayrımını kur (varsa
mevcut ortamı kullan, yoksa aç). Kim hangi ortama erişiyor, ne zaman verildi — erişim
kaydına yaz. Erişim ihtiyacı biten kişi/ajan çıkarılmazsa kayıt güncelliğini kaybeder;
bu KDR'nin ölçtüğü "erişim kaydının güncellik oranı" metriğini doğrudan etkiler.

## B. Dağıtım boru hattı
TST'den geçen (test sonucu "geçti" olan) iş, dağıtım kaydına işlenerek ortama taşınır.
Test geçmemiş işi dağıtım boru hattına sokma — B adımı A'nın koşulsuz önkoşuludur.

## C. Bağımsız güvenlik denetimi
TST'nin işlevsel testinden ayrı bir soru sor: "güvenli mi?" Dört alan:
1. Kimlik/erişim kontrolü — yetkisiz erişim yolu var mı.
2. Veri işleme — hassas veri açık metin mi tutuluyor, gereksiz veri toplanıyor mu.
3. Dış bağımlılık taraması — bilinen açığı olan kütüphane/servis kullanılıyor mu.
4. Sır/kimlik bilgisi sızıntısı — API anahtarı, şifre, token kod/log içinde açık mı.
Denetim TST'nin sonucunu geçersiz kılmaz, TST'nin sonucu da bu denetimi geçersiz kılmaz.

## D. Bulgu ve durdurma
Bulgu varsa: kayda geç (ne, nerede, ciddiyet), dağıtımı **doğrudan durdur** (onay
bekleme — bu bir veto), TES/GK/Kurucu'ya bilgilendirme gönder. Bulgu çözülene kadar aynı iş
tekrar dağıtım boru hattına giremez.

## E. K4 paketi (TSY ile ortak)
Güvenlik denetimi temiz ve TST test sonucu "geçti" ise, TSY'nin hazırladığı K4
paketine güvenlik onay bölümünü ekle. Tek başına K4 üretme — TSY'siz K4 eksiktir.

## Sık hatalar
1. Teslim takvimi baskısıyla küçük görülen bulguyu durdurma kararı almadan atlamak.
2. TST'nin test sonucunu kendi güvenlik onayına dayanak yaparak "ikisi de tamam" demek
   — iki hat birbirinden bağımsız kalmalı.
3. Erişim kaydını iş bitince güncellememek (kalıcı erişim birikimi, denetimde tespit
   edilmesi gereken bir risk).
4. Güvenlik durdurmasını insan onayına bağlamaya çalışmak — bu bir veto, onay talebi
   değil; karar önce uygulanır, sonra bildirilir.
