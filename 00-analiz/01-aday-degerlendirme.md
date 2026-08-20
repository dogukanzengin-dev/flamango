# Aşama 1 — Aday Değerlendirme (Gerçeklik Denetimi)

Kaynak: GitHub API/arama, 2026-08-16 gece. Yıldız/tarih canlı çekildi (`gh api`, `gh search repos`).
Durum: KISMEN TAMAMLANDI — ERP tabanı ve muhasebe/vergi adayları doğrulandı, agent koleksiyonları doğrulandı.
Eksik: ClawKeeper'ın "agentic-first CRM" olarak uygunluğu incelenmedi (bulunanlar güvenlik/politika araçları,
CRM değil — muhtemelen konuşmada karışan bir isim), Autonoma net eşleşmedi.

---

## ERP / ortak defter tabanı

### frappe/frappe + frappe/erpnext — GÜÇLÜ ADAY
- frappe/frappe: 10.569 yıldız, MIT lisans, son push 2026-08-15 (BUGÜN), 2119 açık issue → aktif, canlı.
- frappe/erpnext: 38.124 yıldız, GPL-3.0, son push 2026-08-15, 1924 açık issue → aktif, canlı.
- Bize verdiği: tam ERP (satış, satın alma, stok, muhasebe, CRM, proje) + REST API + DocType şeması + rol/izin motoru hazır.
- Vermediği: agent-native arayüz değil, kurulum ağır (Docker/bench), Python/Frappe framework öğrenme eğrisi var.

### frappe/mcp (resmi) — GÜÇLÜ ADAY, doğrulandı
- "Frappe MCP allows Frappe apps to function as MCP servers" — Frappe'nin KENDİ ekibinin resmi reposu.
- 156 yıldız, son push 2026-05-29 → aktif, ölü değil.
- Bize verdiği: Frappe/ERPNext DocType'larını doğrudan MCP tool olarak agent'lara açma — konuşulan "MCP sunucusu var mı" sorusunun cevabı EVET, resmi ve bakımda.
- Alternatif üçüncü parti MCP sunucuları da var (rakeshgangwar/erpnext-mcp-server 115 yıldız, appliedrelevance/frappe-mcp-server 14 yıldız) ama resmi olan öncelikli.
- Vermediği: yazma/onay akışı (approval gate) MCP katmanında yok, bunu bizim üstüne kurmamız gerekiyor.

**Sonuç:** ERP taban adayı olarak Frappe/ERPNext + resmi frappe/mcp gerçek, aktif, iddia değil. Aşama 3 kararına aday.

---

## Muhasebe / vergi

### vas3k/TaxHacker — GÜÇLÜ ADAY, doğrulandı
- 6.610 yıldız, son push 2026-08-11 → çok aktif.
- Self-hosted AI muhasebe uygulaması: fiş/fatura/işlem LLM analizörü, özel prompt ve kategori.
- Bize verdiği: gelen fatura/fişi otomatik okuyup kategorize etme (fatura adımı için kullanılabilir).
- Vermediği: tam ERP değil, tek başına muhasebe defteri değil — tamamlayıcı araç, taban olamaz.

### openaccountants/openaccountants — doğrulandı, aktif
- 325 yıldız, son push 2026-08-15 (BUGÜN). "Open-source Tax Guides for AI agents... MCP server included."
- 190+ ülke için vergi rehberi + MCP sunucusu. Bize verdiği: vergi mevzuatı bilgisi agent'a MCP ile taşınabilir.
- Taban değil, bilgi kaynağı/eklenti.

### openaccountant/wilson — küçük, orta aktif
- 35 yıldız, son push 2026-07-06. Privacy-first AI bookkeeper, yerel SQLite, bütçe/rapor.
- Küçük ölçekli, taban için yeterli olgunlukta değil.

---

## Agent koleksiyonları

### wshobson/agents — GÜÇLÜ ADAY, doğrulandı
- 38.835 yıldız, MIT, son push 2026-08-15 (BUGÜN) → çok aktif, en büyük hazır ajan koleksiyonu.
- Bize verdiği: rol bazlı hazır Claude Code ajan tanımları (org şeması Aşama 2'de rollere eşlenebilir).

### wshobson/commands — orta aktif
- 2.612 yıldız, son push 2025-10-12 (~10 ay önce) → agents kadar aktif değil ama terk edilmiş sayılmaz.

### VoltAgent/voltagent — GÜÇLÜ ADAY, doğrulandı
- 10.365 yıldız, MIT, son push 2026-08-10 → aktif.
- TypeScript tabanlı agent framework (workflow, gözlemlenebilirlik). ERP değil, orkestrasyon katmanı adayı.

---

## Belirsiz / eşleşmeyen adaylar

### ClawKeeper — İSİM ÇAKIŞMASI VAR, netleştirme gerekiyor
GitHub'da "ClawKeeper" adında en az 4 farklı proje var, hiçbiri "agentic-first CRM" değil:
- SafeAI-Lab-X/ClawKeeper (1027 yıldız, son push 2026-06-15) — OpenClaw için güvenlik/politika/izleme aracı.
- Alexi5000/ClawKeeper (26 yıldız) — Claude agent kontrol düzlemi, politika motoru + harcama limiti + audit log.
- rad-security/clawkeeper (17 yıldız) — AI agent host güvenlik tarayıcısı.
- tallhamn/clawkeeper (3 yıldız) — görev/alışkanlık yönetim CLI'ı.
Hiçbiri CRM değil. Konuşmada "agentic-first CRM" ile "ClawKeeper" muhtemelen ayrı iki öneri karışmış olabilir.
**Aksiyon:** D'ye sabah özetinde sorulacak — hangi CRM kastedildi, yoksa ClawKeeper güvenlik katmanı olarak mı düşünülüyordu.

### Autonoma — ZAYIF/ÖLÜ, taban adayı değil
En yakın eşleşme Sebasbo/Autonoma: 11 yıldız, son push 2025-06-09 (>1 yıl önce) → durgun, küçük ölçekli.
"Agentic AI-powered framework for autonomous code modification" — konuşulan agentic CRM/şirket kurgusuyla örtüşmüyor.
Muhtemelen yanlış hatırlanan isim ya da farklı (belki kapalı/ticari) bir ürün. Taban kararına alınmayacak.

---

## Sıradaki adım
Aşama 2'ye geçilebilir: iş akışı (talep→teklif→sözleşme→geliştirme→test→teslim→fatura→tahsilat) ve org şeması,
Frappe/ERPNext + frappe/mcp + wshobson/agents + VoltAgent + TaxHacker (fatura okuma) bileşenlerini rollere bağlayarak.
