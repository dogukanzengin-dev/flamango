# FLAMANGO

**Yapay zeka ajanlarından oluşan bir şirket iskeleti.** 16 tanımlı rolüyle (koordinasyon,
satış, hukuk, geliştirme, kalite, İK...) bir hizmet şirketinin tamamını ajan kadrosuyla
modelleyen, ortak bir defter (SQLite) üzerinde çalışan açık kaynak çerçeve.

*An open-source scaffold for running a services company with a staff of AI agents:
16 role-defined agent packages, a shared SQLite ledger, approval-gate workflow and a
model-agnostic runner (Claude, OpenAI, Gemini, Ollama or any OpenAI-compatible endpoint).
Docs are currently in Turkish; contributions welcome.*

## Ne var?

- **`ajanlar/`** — 16 ajan paketi. Her paket: `AJAN.md` (görev tanımı, sorumluluk
  sınırı, eskalasyon kuralları), `system-prompt.md` (modele verilen kimlik),
  `arac-yetkileri.yaml` (hangi araca/tabloya dokunabilir), `skills/`.
- **`omurga/`** — ortak defter: 16 tablolu SQLite şeması (fırsat → teklif → sözleşme →
  proje → iş kaydı → test → teslim → fatura → tahsilat zinciri + onay kapıları) ve
  uçtan uca test senaryoları.
- **`calistirici/`** — model-bağımsız koşturucu: bir ajanı seç, modelini seç, konuş.
- **`iletisim/`** — kurucu-ajan haberleşmesi: onay kuyruğu, onay uygulama, günlük özet.
- **`panel/`** — defteri okuyan basit izleme paneli (yerel web).
- **`00-analiz/`, `testler/`** — tasarım notları, bilinen eksikler, senaryo testleri.

## Hızlı başlangıç

```bash
git clone <repo>
cd flamango
pip install -r calistirici/requirements.txt
cp .env.example .env        # anahtarını yaz (yerel model için gerek yok)

# Yerel model ile (ücretsiz, anahtarsız — önce https://ollama.com kur):
ollama pull llama3.1
python calistirici/calistir.py --ajan GK

# Claude ile:
python calistirici/calistir.py --ajan GK --model anthropic/claude-sonnet-4-5
# OpenAI ile:
python calistirici/calistir.py --ajan TIC --model openai/gpt-4o
# Gemini ile:
python calistirici/calistir.py --ajan HUK --model gemini/gemini-2.0-flash
```

Koşturucu ilk açılışta ortak defteri (`omurga/defter.db`) şemadan oluşturur; her oturumun
kaydı `calisma/oturumlar/` altına düşer.

## Model desteği

Koşturucu [LiteLLM](https://github.com/BerriAI/litellm) üzerinden çalışır: Anthropic
(Claude), OpenAI, Google Gemini, Ollama (tamamen yerel) ve tüm OpenAI-uyumlu uçlar
(LM Studio, Groq, vLLM...). Model tek parametre: `--model sağlayıcı/model-adı`.

## Tasarım ilkeleri

1. **İnsan onay kapıları:** Fiyat, sözleşme, fatura gibi kararlar ajanlarda değil,
   kurucudadır (belgelerde "D" olarak geçer — şirket sahibini temsil eder). 8 onay
   kapısı (K1-K8) tanımlıdır; ajanlar bu kapıları kendi başına geçemez.
2. **Sorumluluk sınırları:** Her ajanın "yapar / yapmaz / sınır ihlali örneği" üçlüsü
   yazılıdır; eskalasyon 2 tur kuralıyla yukarı taşınır, sessizce bekletmek yasaktır.
3. **Tek gerçek kaynak:** Bütün iş, ortak defterdeki kayıtlar üzerinden yürür; ajan
   eylemleri iz bırakır.

## Durum ve yol haritası

Bu ilk sürüm **tek ajanla sohbet + ortak defter** deneyimi sunar. Ajanların birbirine
iş devrettiği tam orkestrasyon katmanı yol haritasındadır; `00-analiz/04-bilinen-tasarim-
eksikleri.md` dürüst eksik listesidir. Katkı memnuniyetle karşılanır.

## Lisans

Apache-2.0 — bkz. `LICENSE`.
