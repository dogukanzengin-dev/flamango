# Aşama 8 — kısa araştırma notu (04:20 turu)

5 dakikalık web taraması: Langfuse, Arize Phoenix, AgentCenter, W&B Weave incelendi.
Hepsi "LLM çağrısı izleme / trace" odaklı; iş kuyruğu + devir zinciri + onay bekleme
kutusu gibi operasyonel yönetim ekranı nadir — kendi tasarımımızı yazmak makul.

Alınan 3 fikir:
1. **Heartbeat yerine türetilmiş durum**: Ajan tablosuna "meşgul/boşta" alanı eklemek
   yerine (durum çift kaynaklı olur, tutarsızlık riski), durumu her sorguda
   `IsKaydi` + `OnayTalebi`'den **türet**. Omurga zaten "kayıt türü = tablo" ilkesini
   kullanıyor (schema.sql satır 7) — aynı ilkeye uyuyoruz, yeni alan açmıyoruz.
2. **Son eylemler akışını düz liste tut**, parent-child ağacı şimdilik gerekmiyor —
   14 adımlık iş akışımız zaten IsKaydi.proje_id → Proje.sozlesme_id zinciriyle
   izlenebiliyor, ayrı bir trace şeması gereksiz karmaşıklık (GOREV kural 1).
3. **Onay kutusu = ayrı bölüm**, OnayTalebi.durum='bekliyor' direkt sorgu ile.

Kaynak: general-purpose agent araştırması, bkz. ILERLEME.md 04:20 turu kaydı.
