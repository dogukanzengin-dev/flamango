# FLAMANGO — D ile haberleşme altyapısı (Aşama 9)

GOREV.md kural 8 ve §2 Aşama 9: yeni kanal icat edilmez, **mevcut Telegram kanalı**
(D'nin OpenClaw ana oturumu) kullanılır. Bu klasör yeni bir bot/servis kurmaz —
mevcut ajan (bu gece nöbeti oturumu / ana oturum) ile D arasındaki Telegram
konuşmasını FLAMANGO'nun onay kuyruğuna bağlayan üç script içerir.

## 1. Tek yetkili kaynak: `OnayTalebi` tablosu

Onay kuyruğu ayrı bir dosya/servis değil — `omurga/schema.sql`'de Aşama 5'te zaten
kurulmuş olan `OnayTalebi` tablosudur (`durum`: bekliyor/onaylandı/reddedildi,
`karar_veren` her zaman sabit `'D'`). Bu doğru: her ajan paketi (`arac-yetkileri.yaml`)
zaten "hangi adımda D onayı şart" bilgisini kendi `AJAN.md`'sinde taşıyor; bir ajan
onay gerektiren bir işleme geldiğinde `OnayTalebi` satırı açar. Aşama 9'un işi bu
tabloyu **okunabilir ve karar verilebilir** hale getirmekti.

## 2. Akış

1. **Bildirim** — `onay_kuyrugu.py` çalıştırıldığında `OnayTalebi WHERE durum='bekliyor'`
   satırlarını ilgili kayıtla (Teklif/Sözleşme/Teslim/...) birlikte okur, Telegram'a
   yapıştırılabilir Türkçe metin üretir. Boşsa exit code 0, doluysa exit code 1 döner
   (çağıran taraf — cron/heartbeat/gece nöbeti turu — bu koda bakarak mesaj atıp
   atmayacağına karar verebilir).
2. **D'nin cevabı** — D Telegram'da düz metinle yanıtlar: `ONAYLA <id>` ya da
   `REDDET <id> <gerekçe>`. Ayrı bir bot/webhook yok; bu konuşmayı zaten yürüten
   ajan (ana oturum) D'nin mesajını okur ve `onay_uygula.py`'yi buna göre çağırır.
3. **Kayıt** — `onay_uygula.py` `OnayTalebi.durum`, `karar_veren='D'`, `karar_zamani`
   alanlarını günceller. Reddedilirse D'nin gerekçesi `gerekce` alanına eklenir.
   İkinci kez aynı id işlenmeye çalışılırsa hata verir (idempotent — kanıt: aşağıdaki
   test).
4. **Günlük özet** — `gunluk_ozet.py` o günkü tüm defter hareketini (Firsat→Tahsilat
   zincirindeki her tablo) ve bekleyen onay sayısını tek metne indirir. Aşama 12
   (`00-SABAH-OZETI.md`, 08:30) bu scripti veri girdisi olarak kullanabilir; ayrıca
   günün herhangi bir saatinde elle çalıştırılıp Telegram'a atılabilir.

## 3. Neden `AjanEylemi`'ne D için satır açılmıyor

İlk yazımda `onay_uygula.py`, D'nin kararını da `AjanEylemi` tablosuna
(`ajan_kod='D'`) yazmaya çalışıyordu. Test sırasında gerçek bir hata bulundu:
`AjanEylemi.ajan_kod`, `Ajan(kod)` FK'sine bağlı ve `Ajan` tablosu yalnızca yapay
zekâ ajanlarını tutuyor — `D` orada bir satır değil (ve olmamalı, D bir ajan değil,
insan karar verici). FK ihlaliyle `sqlite3.IntegrityError` fırlatıyordu. Düzeltme:
D'nin kararı için ayrı `AjanEylemi` satırı açılmadı — `OnayTalebi.karar_veren` +
`karar_zamani` + `durum` zaten kararın tam denetim izini taşıyor, ikinci kayıt çift
kaynak yaratırdı (GOREV çakışma önleme kuralı).

## 4. Uyarı akışı ve mesaj sıklığı istisnası

GOREV kural 13, gece nöbeti turlarında saatte bir ilerleme mesajı sınırı koyuyor
(`son-mesaj-epoch.txt`, 55 dk eşik). Bu sınır **rutin ilerleme** içindir. Kritik bir
durum — disk %80 üstü, bir scriptin veri bozan bir hata vermesi, `OnayTalebi`'nde
işlemi bloke eden bir kayıt — bu eşiği beklemeden anında bildirilir; `onay_kuyrugu.py`
exit code 1 döndüğünde de aynı mantık geçerli: bekleyen onay varsa eşik dolmamış olsa
bile kısa bir hatırlatma gönderilebilir (D'nin işi bekliyor olması "rutin ilerleme"
değildir).

## 5. Uçtan uca test (04:30 turu, kanıt)

```
$ python3 onay_kuyrugu.py         # 2 test kaydı (Sozlesme#1, Teklif#1) listelendi, EXIT=1
$ python3 onay_uygula.py onayla 2
OnayTalebi #2 -> onaylandi (Sozlesme#1)
$ python3 onay_uygula.py reddet 3 "Fiyat henuz netlesmedi, tekrar degerlendir"
OnayTalebi #3 -> reddedildi (Teklif#1)
$ python3 onay_uygula.py onayla 2   # tekrar deneme
HATA: OnayTalebi #2 zaten 'onaylandi' — tekrar islenemez   # EXIT=1, beklenen
$ python3 onay_kuyrugu.py
FLAMANGO onay kuyrugu bos. Bekleyen onay yok.              # EXIT=0
$ python3 gunluk_ozet.py
FLAMANGO gunluk ozet — 2026-08-16
Bugun deftere yazilanlar: Firsat:1 Gorusme:1 Kapsam:1 Teklif:1 Sozlesme:1 Proje:1 IsKaydi:1 Test:1
Bekleyen onay: 0
```

Test kayıtları (`OnayTalebi` id 2 ve 3) gerçek `Sozlesme#1` / `Teklif#1`'e bağlı,
Aşama 5'in uçtan-uca test verisi üzerine kuruldu — silinmedi, kalıcı kanıt olarak
deftere kaydı bırakıldı (Aşama 5/8'deki aynı desen: test verisi temizlenmiyor,
denetim izinin parçası oluyor).

## 6. Kapsam dışı (bilinçli)

- Otomatik Telegram gönderimi için ayrı bir bot/webhook **kurulmadı** — kural 8 (yeni
  kanal icat etme) ve kural 9 (üretime dokunma) gereği, gönderim hâlâ D ile zaten
  konuşan ajanın elinde. Bu bir eksik değil, bilinçli sınır: FLAMANGO'nun kendi
  Telegram botu olursa bu D'nin mevcut kanalını çoğaltır.
- Cron ile otomatik periyodik çalıştırma bu turda kurulmadı (mevcut gece nöbeti cron
  altyapısının `toolsAllow` tuzağı TOOLS.md'de belgeli — aynı deseni FLAMANGO için
  ayrı bir cron açmadan önce D'nin onayı gerekir, bu üretim cron altyapısına yeni bir
  iş eklemek anlamına gelir). Script'ler elle ya da gündüz ana oturum tarafından
  çağrılabilir durumda; otomatik tetikleme ayrı bir karar maddesi olarak
  `99_D_TARAFINDAN_DOLDURULACAK/BEKLEYEN-KARARLAR.md`'ye eklenmedi çünkü D zaten
  gece nöbeti üzerinden bu akışı biliyor — ilk gerçek kullanımda karar netleşecek.
