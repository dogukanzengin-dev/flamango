# FLAMANGO — Kurucu ile haberleşme

Ajanlar önemli kararları kendi başına vermez; onay gerektiren her adım ortak defterdeki
`OnayTalebi` tablosuna düşer ve kararı Kurucu (insan) verir. Bu klasördeki üç script o
akışın araçlarıdır:

## 1. `onay_kuyrugu.py` — bekleyen onayları listele

Defterdeki `durum='bekliyor'` onay taleplerini ilgili kayıtla (Teklif/Sözleşme/Teslim...)
birlikte okur ve mesaj olarak gönderilebilir kısa bir Türkçe metin üretir:

```bash
python3 iletisim/onay_kuyrugu.py
```

## 2. `onay_uygula.py` — Kurucu kararını deftere işle

Kurucunun verdiği `ONAYLA <id>` / `REDDET <id> <gerekçe>` kararını deftere geçirir.
Script karar vermez; yalnız verilen kararı kayda işler ve denetim izi bırakır:

```bash
python3 iletisim/onay_uygula.py ONAYLA 4
python3 iletisim/onay_uygula.py REDDET 5 "Bütçe uygun değil"
```

## 3. `gunluk_ozet.py` — günlük durum özeti

Deftere o gün giren kayıtları ve bekleyen onayları tek paragraflık özet metne çevirir:

```bash
python3 iletisim/gunluk_ozet.py
```

Üç script de yalnız ortak defteri okur/yazar; ayrı servis, bot ya da ağ bağlantısı
gerektirmez. Hangi mesajlaşma kanalını kullandığınızdan bağımsızdır — çıktıyı istediğiniz
kanala yapıştırabilir ya da zamanlanmış görevle otomatik gönderebilirsiniz.
