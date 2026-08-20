# Aşama 2 — Canlı İzleme Paneli / Simülasyon Görünümü: Aday Tarama ve Karar

Ölçüm zamanı: 2026-08-15 22:21 UTC (yerel 2026-08-16 gece).
Yöntem: Tüm yıldız sayıları ve son commit/push tarihleri GitHub REST API üzerinden canlı çekildi
(`gh api repos/<owner>/<repo>`). Lisanslar GitHub'ın tespit ettiği SPDX değerinden alındı;
"NOASSERTION" çıkan projelerde LICENSE dosyası ayrıca okundu. Pazarlama sayfalarındaki iddialar
kaynak olarak kullanılmadı, yalnızca doğrulama sonrası alıntılandı.

Aranan yetenek (bizim gereksinimimiz):
1. Tüm ajan kadrosunu tek ekranda görmek (roster görünümü).
2. Her ajanın o anki durumu (boşta / çalışıyor / bekliyor / hata).
3. İş devri: kim kimden iş aldı (delegasyon zinciri).
4. Kuyruk: hangi iş sırada, hangisi atanmamış.
5. Onay bekleyenler (human-in-the-loop kapıları).
6. Son eylemler akışı (canlı olay akışı).

Bu altı maddenin tamamını tek başına veren hiçbir açık kaynak proje bulunamadı. Detay aşağıda.

---

## 1. Ajan gözlemleme / izleme (observability)

| Proje | Repo | Yıldız (canlı) | Son push (canlı) | Lisans | Self-hosted | Bize ne verir | Neyi vermez | Karar |
|---|---|---|---|---|---|---|---|---|
| Langfuse | langfuse/langfuse | 33.155 | 2026-08-15 | MIT (çekirdek) + `ee/`, `web/src/ee/`, `worker/src/ee/` ticari lisans | Evet, birinci sınıf | Trace/span/session modeli, Agent Graph görünümü, maliyet ve token takibi, prompt yönetimi, olgun API | Canlı roster yok; grafik çalışma bittikten sonra üretiliyor (retrospektif). "Kim şu an ne yapıyor" ekranı yok. Onay kuyruğu yok | İLHAM (veri modeli) + AL (telemetri altyapısı) |
| Arize Phoenix | Arize-ai/phoenix | 11.064 | 2026-08-15 | **Elastic License 2.0 (ELv2)** — OSI onaylı değil | Evet (Docker) | OpenTelemetry tabanlı trace görüntüleme, deneysel değerlendirme, span ağacı | ELv2 yönetilen hizmet olarak sunmayı yasaklar. Canlı ajan durumu yok, onay yok | ELE (lisans riski, ihtiyaca uymuyor) |
| OpenLLMetry | traceloop/openllmetry | 7.377 | 2026-08-10 | Apache-2.0 | Panel değil, SDK | Standart OTel semantik konvansiyonları; hangi backend'i seçersek seçelim enstrümantasyon katmanı | Panel/UI yok. Tamamen enstrümantasyon | AL (enstrümantasyon standardı olarak) |
| Helicone | Helicone/helicone | 6.073 | 2026-07-25 | Apache-2.0 | Evet | LLM proxy + gözlemleme | **Mart 2026'da Mintlify tarafından satın alındı, bakım moduna geçti**; aktif özellik geliştirme durdu. Ajan bazlı durum zaten yoktu | ELE (bakım modu) |
| Laminar | lmnr-ai/lmnr | 3.170 | 2026-08-15 | Apache-2.0 | Evet (docker compose + Helm) | Ajan odaklı OTel gözlemleme, tüm veriye SQL erişimi (SQL editörü, CLI, MCP sunucusu, SQL API), tüm özellikler OSS imajda | Yine trace merkezli, roster/kuyruk/onay yok. Ekosistem Langfuse'a göre küçük | İLHAM (SQL erişim modeli çok değerli) |
| AgentOps | AgentOps-AI/agentops | 5.778 | **2026-06-25 (≈2 ay durgun)** | MIT | SDK açık; pratikte pano SaaS | Oturum tekrarı (session replay), şelale (waterfall) görünümü, oturum meta-analizi | Resmi dokümantasyon yalnızca bulut panosunu anlatıyor; backend self-host yolu belgelenmemiş. Ajan bazlı canlı durum ekranı yok | ELE (self-host belirsiz, durgunlaşma sinyali) |
| LangWatch | langwatch/langwatch | 3.492 | 2026-08-15 | Apache-2.0 | Evet | Trace + değerlendirme + optimizasyon | Aynı sınırlar: canlı ajan kadrosu yok | İLHAM |
| AgentScope Runtime | agentscope-ai/agentscope-runtime | 856 | 2026-06-04 | Apache-2.0 | Evet | Agent-as-a-Service API, sandbox, tam yığın gözlemleme | Genç, küçük topluluk | İLHAM |

### Kategori 1 hükmü
Bu araçların tamamı **trace/span merkezli, olay-sonrası (post-hoc) hata ayıklama** araçlarıdır.
Langfuse'un Agent Graph özelliği bile dokümantasyonunda açıkça "yürütmeden sonra üretilir"
denerek retrospektif olarak tanımlanıyor. Hiçbiri "12 ajanın kartı yan yana, birinin üstünde
ONAY BEKLİYOR rozeti" tipi bir operasyon panosu değildir. Bu araçlar **panelin altına telemetri
kaynağı olarak konur**, panelin kendisi olamaz.

Sektör konsolidasyonu notu (karar verirken bağlayıcı):
- Langfuse, Ocak 2026'da ClickHouse tarafından satın alındı; MIT lisansının korunacağı ve
  self-hosting'in birinci sınıf kalacağı taahhüt edildi. Risk düşük.
- Helicone, Mart 2026'da Mintlify tarafından satın alındı ve bakım moduna alındı. Risk yüksek.
- Phoenix ELv2 ile korumalı. Kendi müşterimize barındırılmış hizmet olarak satacaksak sorun çıkar.

---

## 2. Çok-ajanlı görselleştirme / simülasyon

| Proje | Repo | Yıldız (canlı) | Son commit (canlı) | Lisans | Self-hosted | Bize ne verir | Neyi vermez | Karar |
|---|---|---|---|---|---|---|---|---|
| AI Town | a16z-infra/ai-town | 10.315 | 2026-06-12 | MIT | Convex bağımlı | Kasaba haritasında karakterlerin gezip sohbet etmesi; PixiJS render; canlı çok oyunculu durum senkronu | **Oyun/demo.** README kendini "starter kit" diye tanımlıyor. İş takibi, kuyruk, onay, teslim kavramı yok. Convex'e mimari kilit | İLHAM (yalnızca görsel dil) |
| Generative Agents (Stanford) | joonspk-research/generative_agents | 21.936 | **2023-08-11 (≈3 yıl ölü)** | Apache-2.0 | Evet (yerel replay sunucusu) | Akademik referans: hafıza akışı, yansıma, planlama döngüsü | **Terk edilmiş.** Üretim kodu değil, makale eki. Kayıt oynatıcı, canlı pano değil | ELE (kod olarak), İLHAM (hafıza/plan modeli olarak) |
| ChatDev 2.0 / DevAll | OpenBMB/ChatDev | 34.003 | 2026-07-24 | Apache-2.0 | Evet (Docker Compose) | 1.0'daki "sanal yazılım şirketi" kurgusundan **sıfır-kod çok-ajan orkestrasyon platformuna** dönüşmüş. Vue3+Vite frontend, FastAPI server, Python runtime. Workflow tuvali, Launch sekmesinde gerçek zamanlı log, ara ürün inceleme ve human-in-the-loop geri bildirim | Roster ekranı ve iş kuyruğu yok; akış merkezli, kadro merkezli değil. Onay bir "kapı" değil, serbest geri bildirim | İLHAM (mimarisi bize en yakın olan) |
| AgentVerse | OpenBMB/AgentVerse | 5.108 | **2024-09-09 (≈2 yıl ölü)** | Apache-2.0 | Evet | Çok-ajan ortam simülasyonu ve görev çözme kıyaslaması | Terk edilmiş. Görselleştirmesi demo düzeyinde | ELE |
| CAMEL | camel-ai/camel | 17.589 | 2026-08-14 | Apache-2.0 | Evet | Rol oynatma tabanlı ajan çerçevesi, geniş topluluk | Pano yok. 471 açık issue | ELE (panel için) |
| OWL | camel-ai/owl | 20.079 | 2026-08-14 | LICENSE dosyası SPDX olarak tespit edilemiyor (`licenses/` klasörü var) | Evet | `owl/webapp.py` — Gradio tarzı tek dosyalık demo arayüzü (TR/EN/ZH/JA varyantları) | Bu bir demo arayüzü; çok kullanıcılı operasyon panosu değil. Son commit'i otomatik "WeChat QR güncelleme" botu, yani insan aktivitesi görünenden az | ELE |
| TinyTroupe | microsoft/TinyTroupe | 7.544 | 2026-07-03 | MIT | Evet | Persona simülasyonu, pazar araştırması senaryoları | README açıkça: "yalnızca araştırma ve simülasyon için", "ÇALIŞMA DEVAM EDİYOR", kararlı olmayan API, çıktıların doğrudan karar için kullanılmaması uyarısı. Pano yok, Jupyter widget var | ELE |
| Huly (virtual office) | hcengineering/platform | 27.352 | 2026-08-11 | EPL-2.0 | Evet (Docker Compose) | **Tek gerçek "virtual office"**: sanal ofis + gömülü sohbet/video + varlık (presence) + issue takibi + doküman + planlayıcı, hepsi tek üründe. Tipli API istemcisi var | Ajan-native değil, insan-native. Ağır yığın (CockroachDB, Elasticsearch, Redpanda, MinIO). Ajan durumu kavramı yok | İLHAM (kategori 4'te tekrar değerlendiriliyor) |

### Kategori 2 hükmü — net cevap
Sorulan soruya doğrudan yanıt: **AI Town, Generative Agents, AgentVerse ve TinyTroupe gerçek iş
takibi değildir; oyun/demo/araştırma eserleridir.** Bunların hiçbirinde "iş", "devir", "kuyruk",
"onay", "teslim" kavramları yoktur; olan şey ajanların birbiriyle konuşmasının görselleştirilmesidir.
İkisi (Generative Agents, AgentVerse) zaten teknik olarak ölüdür.

Bu kategoride ciddiye alınabilecek tek iki isim ChatDev 2.0 (gerçek orkestrasyon platformuna
dönüşmüş, canlı log ve HITL var) ve Huly'dir (gerçek sanal ofis, ama insanlar için).

---

## 3. Ajan orkestrasyon panoları

| Proje | Repo | Yıldız (canlı) | Son push (canlı) | Lisans | Self-hosted | Bize ne verir | Neyi vermez | Karar |
|---|---|---|---|---|---|---|---|---|
| CrewAI | crewAIInc/crewAI | 57.120 | 2026-08-15 | MIT | Evet (kütüphane) | Ekip/rol/görev soyutlaması; bizim org şemamıza kavramsal olarak en yakın çerçeve | Pano yok. 790 açık issue | AL (çerçeve olarak, panel olarak değil) |
| CrewAI Studio | strnad/CrewAI-Studio | 1.342 | 2026-08-03 | MIT | Evet (Docker Compose / conda) | Streamlit arayüzü ile kod yazmadan ekip tanımlama, SQLite'ta saklama, sonuç geçmişi | **Hangi ajanın o an ne yaptığını gösteren canlı görünüm dokümante edilmemiş.** Streamlit tek kullanıcılı, gerçek zamanlı push yok, 1.3k yıldızla tek geliştirici projesi | ELE |
| AutoGen Studio | microsoft/autogen | 60.436 | **2026-04-15 (≈4 ay)**; son sürüm python-v0.7.5, **2025-09-30** | GitHub CC-BY-4.0 tespit ediyor (lisans belirsizliği başlı başına risk) | Evet | Prototipleme arayüzü | **Ekim 2025'te bakım moduna alındı.** Microsoft Agent Framework (microsoft/agent-framework, 12.826 yıldız, MIT, son push 2026-08-15) Nisan 2026'da 1.0 GA ile halefi oldu; resmi göç kılavuzu var. Yeni proje bunun üstüne kurulmaz | ELE (halefi microsoft/agent-framework İLHAM) |
| Langflow | langflow-ai/langflow | 153.271 | 2026-08-15 | MIT | Evet | Görsel akış tuvali, çok aktif, temiz MIT | Akış-merkezli: düğümlerin çalışmasını gösterir, **ajan kadrosunu göstermez**. "Kim kimden iş aldı" kavramı yok | ELE (panel olarak) |
| Flowise | FlowiseAI/Flowise | 55.370 | 2026-08-13 | Apache-2.0 (çekirdek) + `packages/server/src/enterprise` ticari | Evet | — | **PROJE KAPANDI.** GitHub API `archived: true` döndürüyor. flowiseai.com/sunset: 29 Tem 2026 kod dondurma, 10 Ağu 2026 repo arşivi, 31 Ağu 2026 çekirdek ekip ayrılıyor. "Kod GitHub'da kalacak, Apache 2.0 sizindir" deniyor ama bakım yok | ELE (kesin) |
| Dify | langgenius/dify | 152.539 | 2026-08-15 | Dify Open Source License = Apache-2.0 + **çok kiracılı (multi-tenant) işletme yasağı** + LOGO/telif kaldırma yasağı | Evet | Olgun workflow motoru, gözlemleme sekmesi, RAG | Lisans kısıtı bizim için kritik: müşterilere çok kiracılı SaaS olarak sunacaksak yazılı izin gerekir. Yine akış-merkezli | ELE (lisans) |
| n8n | n8n-io/n8n | 200.768 | 2026-08-15 | **Sustainable Use License (fair-code, OSI açık kaynak DEĞİL)** | Evet | Devasa entegrasyon havuzu, yürütme geçmişi ekranı, zamanlayıcı, webhook | "Rakip ürün kurma" yasağı var. Yürütme-merkezli; kim kimden iş aldı bilgisi yok. Ajan kadrosu kavramı yok | AL (yardımcı otomasyon olarak), ELE (panel tabanı olarak) |
| AgentScope Studio | agentscope-ai/agentscope-studio | 637 | 2026-06-15 | Apache-2.0 | Evet, yerel web uygulaması | Proje/Run yönetimi, çalışan uygulamanın **runtime görselleştirmesi**, OTel tabanlı trace, token/model çağrı sayaçları, gömülü geliştirme asistanı | 637 yıldızla çok küçük; AgentScope çerçevesine bağlı. Roster/onay yok | İLHAM |
| Vibe Kanban | BloopAI/vibe-kanban | 27.810 | **2026-04-24 (≈4 ay durgun)**; son sürüm de aynı gün | Apache-2.0 | Evet | Kodlama ajanlarını kanban panosu üzerinden yönetme — konsept olarak tam istediğimiz metafor | 4 aydır commit yok, terk edilme sinyali güçlü. Yalnızca yerel kodlama ajanları için, çok rollü şirket kurgusu yok | İLHAM (UX metaforu) |
| Claude Squad | smtg-ai/claude-squad | 8.320 | 2026-07-30 | AGPL-3.0 | Evet | Birden çok kodlama ajanını paralel yönetme (terminal/tmux) | TUI, web panosu değil. AGPL bulaşıcı | ELE |

### Kategori 3 hükmü
Sorulan soruya doğrudan yanıt: **hiçbiri "kim ne yapıyor" görünümü vermiyor.** Langflow, Flowise,
Dify ve n8n **akış-merkezlidir** — ekranda düğümler ve kenarlar vardır, ajanlar ve roller yoktur.
Bir düğümün yandığını görürsünüz; "Satın Alma Uzmanı ajanı, Proje Müdürü'nden aldığı 3 işten
2'sini bitirdi, 1'i onayda" bilgisini göremezsiniz. AgentScope Studio ve ChatDev 2.0 en yakın
olanlardır ama ikisi de kendi çerçevelerine bağlıdır ve kadro görünümü sunmaz.

Ayrıca bu kategoride üç ciddi terk/kapanma vakası tespit edildi: Flowise (arşivlendi),
AutoGen Studio (bakım modu), Vibe Kanban (4 ay durgun). Bunlardan birini taban seçmek riskli olurdu.

---

## 4. İş takibi tarafı (kuyruk / board)

| Proje | Repo | Yıldız (canlı) | Son push (canlı) | Lisans | Self-hosted | Bize ne verir | Neyi vermez | Karar |
|---|---|---|---|---|---|---|---|---|
| Plane | makeplane/plane | 55.995 | 2026-08-13 | AGPL-3.0 | Evet (Docker Compose) | Her kaynak için REST uç noktası ve **her olay için webhook**; `X-API-Key` başlığıyla API anahtarı; iş/cycle/module/durum modeli hazır | AGPL-3.0 — ürünümüzü ona bağlarsak lisans yayılımı hukuk sorusu doğurur (ayrı süreç olarak konuşursa yönetilebilir). API ile oluşturulan issue'da webhook tetiklenmeme hatası raporlanmış (#6746) | İLHAM / şartlı AL |
| Huly | hcengineering/platform | 27.352 | 2026-08-11 | EPL-2.0 | Evet | Issue + sohbet + video + doküman + planlayıcı + sanal ofis tek pakette; tipli API istemcisi | Ağır altyapı (CockroachDB + Elasticsearch + Redpanda + MinIO); 8 GB RAM asgari. 846 açık issue | İLHAM |
| Kanboard | kanboard/kanboard | 9.797 | 2026-08-11 | **MIT** | Evet (PHP + SQLite/Postgres, çok hafif) | Sade kanban, olgun JSON-RPC API, çok düşük kaynak tüketimi, MIT ile hiçbir lisans sürtünmesi yok | Modern gerçek zamanlı UI yok (sayfa yenileme mantığı), ajan kavramı yok, WebSocket yok | İLHAM / şartlı AL |
| Taiga | taigaio/taiga-back (845) + taiga-front (376) | toplam ~1.2k | back 2026-08-04, front 2026-08-07 | MPL-2.0 (ana monorepo `kaleidos-ventures/taiga` **2023-12-13'ten beri ölü**) | Evet | Scrum/kanban, API | Proje çok parçalı, yıldız/enerji düşük, kurulum sancılı. Ekosistem Plane'e kaydı | ELE |

### Kategori 4 hükmü — "board ile birleştirmek mantıklı mı?"
**Kısmen mantıklı, ama taban olarak değil.** Gerekçe:

Lehine: iş kuyruğu, durum makinesi, atama, yorum, ek dosya, etiket, sprint gibi kavramlar
zaten çözülmüş; sıfırdan yazmak haftalar alır. Plane ve Kanboard'un API'leri ajanların iş
alması/kapatması için yeterlidir. İnsan yöneticinin (D) alıştığı bir arayüz kazanırız.

Aleyhine (belirleyici): Bu panoların hiçbirinde bizim ihtiyacımız olan **üç birinci sınıf kavram yoktur**:
1. **Ajan varlığı (presence/heartbeat)** — bir kartın "atanan"ı vardır ama atananın *şu an nefes alıp
   almadığı*, hangi adımda olduğu, kaç token harcadığı bilgisi yoktur.
2. **Devir zinciri (handoff)** — kart bir kişiden diğerine geçebilir ama "A ajanı B ajanına şu
   gerekçeyle şu alt işi doğurdu" ilişkisi modellenemez; ebeveyn-çocuk iş ağacı zayıftır.
3. **Onay kapısı (approval gate)** — "bu araç çağrısı insan onayı bekliyor, 4 dakikadır bloke"
   kavramı yoktur; en fazla bir sütun adı olarak taklit edilebilir ki bu denetlenebilir bir kayıt değildir.

Sonuç: board'u **iş kuyruğunun kalıcı deposu** olarak kullanmak makul; ama canlı izleme panelini
board'un üstüne inşa etmek yanlış olur. Panel kendi olay akışına sahip olmalıdır.

---

## Karar ve Gerekçe

### Tek öneri: Paneli KENDİMİZ YAZACAĞIZ; taban olarak hiçbir projeyi fork etmeyeceğiz. Ancak sıfırdan da yazmayacağız — üç hazır katmanı altına koyacağız.

**Neden hazır bir projeyi taban almıyoruz:**

1. **Kategori uyuşmazlığı temeldir, kozmetik değildir.** Gözlemleme araçları (Langfuse, Phoenix,
   Laminar) *trace* modeline dayanır: kök span, alt span, bitmiş çağrı. Bizim ihtiyacımız
   *durum* modelidir: ajan şu an ne halde, kuyrukta kaç iş var, kim kimi bekliyor. Bir trace
   veritabanının üstüne roster ekranı yazmak, veri modelini ters yönde zorlamaktır. Langfuse'un
   kendi dokümantasyonu Agent Graph'ı retrospektif olarak tanımlıyor — bu bir eksiklik değil,
   tasarım tercihidir.

2. **Akış editörleri (Langflow/Dify/Flowise/n8n) yanlış soyutlama seviyesindedir.** Bunlar
   "iş nasıl yapılır"ı tasarlatır; biz "iş kim tarafından, ne zaman, hangi devirle yapıldı"yı
   göstermek istiyoruz. Ayrıca Flowise arşivlendi, Dify çok kiracılı yasağı taşıyor, n8n fair-code.

3. **Simülasyon projeleri (AI Town, TinyTroupe, AgentVerse, Generative Agents) iş kavramını
   hiç içermez.** İkisi ölü. Bunları fork etmek görsel bir kabuk kazandırır, altında iş takibi
   yine sıfırdan yazılır — yani hiçbir şey kazandırmaz, üstüne Convex/PixiJS gibi gereksiz
   bağımlılık getirir.

4. **Board'lar (Plane/Huly/Kanboard) ajan varlığı, devir zinciri ve onay kapısı kavramlarını
   birinci sınıf taşımaz.** Ayrıca Plane AGPL-3.0, Huly EPL-2.0 ve çok ağır.

5. **Kritik yapı:** Panelin kalbi zaten bizim yazacağımız kısımdır — ajan durum makinesi, devir
   grafiği ve onay kuyruğu. Bunlar toplam işin belirleyici parçasıdır ve hiçbir projeden
   hazır gelmiyor. Geri kalan (trace toplama, WebSocket, tablo çizme) çözülmüş problemlerdir.

**Altına koyacağımız üç hazır katman (bunlar AL kararıdır):**

| Katman | Seçim | Gerekçe |
|---|---|---|
| Enstrümantasyon | **OpenTelemetry + traceloop/openllmetry** (Apache-2.0) | Standart semantik konvansiyon; backend'i sonra değiştirebiliriz, kilitlenmeyiz |
| Telemetri deposu ve derin hata ayıklama | **Langfuse** (MIT çekirdek, self-host, ClickHouse güvencesi altında) | 33k yıldız, bugün commit'lenmiş, MIT taahhüdü yazılı. Panelin "detaya in" bağlantısı buraya gider. Alternatif: Laminar (SQL erişimi daha iyi ama ekosistem küçük) |
| Ajan çerçevesi | **CrewAI** (MIT) ve/veya mevcut OpenClaw ajanlarımız | Ekip/rol/görev soyutlaması org şemamıza doğrudan oturuyor. AutoGen'e gidilmez (bakım modu) |
| İş kuyruğu kalıcı deposu (opsiyonel, Faz 2) | **Kanboard** (MIT, hafif) veya kendi tablomuz | MIT lisansı sürtünmesizdir, Plane'in AGPL riskini taşımaz. Sadece D'nin insan arayüzü ihtiyacı doğarsa eklenir |

**İlham alacağımız üç arayüz fikri (kod almadan):**
- **ChatDev 2.0 / DevAll** — Vue3 + FastAPI + ayrı runtime katmanı ayrımı ve "Launch" sekmesindeki
  canlı log + ara ürün inceleme + HITL geri bildirim akışı. Mimari olarak bize en yakın olan proje.
- **Vibe Kanban** — kodlama ajanlarını kanban kartı olarak gösterme metaforu (proje durgun, fikir sağlam).
- **LangChain Agent Inbox** (langchain-ai/agent-inbox, 1.070 yıldız, MIT, son push 2026-08-12) —
  onay kuyruğu UX'i: kabul et / düzenle / reddet / yanıtla dörtlüsü ve karar tipine göre hangi
  seçeneklerin açılacağının yapılandırılması. Onay ekranımızı bu kalıba göre tasarlayacağız.

---

## Asgari Veri Modeli (taslak)

Beş çekirdek varlık. Kimlikler ULID/UUIDv7 (zaman sıralı olsun ki olay akışı ucuz sıralansın).
Öneri: PostgreSQL (durum tabloları) + olay tablosu append-only; canlı yayın WebSocket/SSE.

### 1. `agent` — Ajan (kadro)
| Alan | Tip | Açıklama |
|---|---|---|
| `id` | ULID | Birincil anahtar |
| `slug` | text unique | `satin-alma-uzmani` |
| `display_name` | text | "Satın Alma Uzmanı" |
| `role` | text | Org şemasındaki rol |
| `reports_to` | ULID null | Amir ajan (org ağacı) |
| `capabilities` | text[] | Yetkin olduğu iş tipleri; yönlendirme bunu kullanır |
| `status` | enum | `idle` \| `busy` \| `waiting_approval` \| `blocked` \| `error` \| `offline` |
| `current_task_id` | ULID null | O an üzerinde çalıştığı iş |
| `last_heartbeat_at` | timestamptz | Bundan N saniye geçtiyse UI'da `offline` gösterilir |
| `concurrency_limit` | int | Aynı anda alabileceği iş sayısı |
| `cost_to_date` | numeric | Kümülatif token/para maliyeti |
| `model` | text | Kullandığı model kimliği |

`status` alanı türetilmiş değil, **yazılan** bir alan olmalı; ajan runtime'ı her geçişte günceller.
Heartbeat olmadan panel yalan söyler — bu, gözlemleme araçlarının veremediği asıl şeydir.

### 2. `task` — İş
| Alan | Tip | Açıklama |
|---|---|---|
| `id` | ULID | |
| `parent_task_id` | ULID null | Alt iş ağacı; devir zincirinin omurgası |
| `root_task_id` | ULID | Kök iş (tek sorguda tüm ağaç) |
| `title` | text | |
| `spec` | jsonb | Girdi/kabul kriteri |
| `type` | text | `teklif_hazirla`, `fatura_kes`, `kod_yaz` … |
| `state` | enum | `queued` \| `assigned` \| `running` \| `waiting_approval` \| `blocked` \| `done` \| `failed` \| `cancelled` |
| `priority` | int | Kuyruk sıralaması |
| `assignee_agent_id` | ULID null | Boşsa "atanmamış kuyruk"ta görünür |
| `created_by_agent_id` | ULID null | Null ise insan (D) yarattı |
| `queued_at` / `started_at` / `finished_at` | timestamptz | Kuyrukta bekleme ve işlem süresi metrikleri |
| `due_at` | timestamptz null | Gecikme rozeti |
| `depends_on` | ULID[] | Bağımlılıklar; hepsi `done` olmadan `queued`dan çıkamaz |
| `result` | jsonb null | Çıktı / hata |
| `attempt` | int | Yeniden deneme sayacı |
| `external_ref` | text null | Board veya ERP'deki karşılığı (ör. Kanboard task id) |

### 3. `handoff` — Devir
| Alan | Tip | Açıklama |
|---|---|---|
| `id` | ULID | |
| `task_id` | ULID | Devredilen iş |
| `from_agent_id` | ULID null | Null ise insan/sistem kaynaklı |
| `to_agent_id` | ULID | |
| `kind` | enum | `delegate` (alt iş doğurma) \| `reassign` (aynı iş el değiştirdi) \| `escalate` (amire yükseltme) \| `return` (geri iade) |
| `reason` | text | Neden devredildi — denetim için zorunlu |
| `at` | timestamptz | |

Bu tablo "kim kimden iş aldı" sorusunun tek kaynağıdır. Panelde org şeması üzerine
canlı akan oklar bu tablodan çizilir. `task.assignee_agent_id` yalnızca *şu anki* durumu tutar;
tarihçe burada durur.

### 4. `event` — Olay (append-only, asla UPDATE edilmez)
| Alan | Tip | Açıklama |
|---|---|---|
| `id` | ULID | Zaman sıralı; akış bununla sayfalanır |
| `at` | timestamptz | |
| `agent_id` | ULID null | |
| `task_id` | ULID null | |
| `type` | text | `task.created`, `task.assigned`, `agent.status_changed`, `tool.called`, `tool.failed`, `llm.call`, `handoff.created`, `approval.requested`, `approval.decided`, `task.completed`, `note` |
| `severity` | enum | `debug` \| `info` \| `warn` \| `error` |
| `summary` | text | Tek satır, insan okur (panelin "son eylemler" şeridi bunu gösterir) |
| `payload` | jsonb | Detay |
| `trace_id` / `span_id` | text null | **Langfuse/OTel bağlantısı** — panelden tek tıkla derin trace'e iner |
| `cost` / `tokens_in` / `tokens_out` | numeric/int null | Maliyet toplamı buradan çıkar |

`trace_id` alanı kritik: panel "operasyonel gerçek"i, Langfuse "adli detay"ı tutar. İkisini
bu alan birleştirir. Böylece gözlemleme aracını sonra değiştirsek bile panel ayakta kalır.

### 5. `approval` — Onay
| Alan | Tip | Açıklama |
|---|---|---|
| `id` | ULID | |
| `task_id` | ULID | |
| `requested_by_agent_id` | ULID | |
| `gate` | text | `harcama_limiti`, `sozlesme_imza`, `disari_mail`, `kod_merge` … |
| `payload` | jsonb | Onaylanacak somut eylem (araç çağrısı argümanları dahil) |
| `options` | text[] | Agent Inbox kalıbı: `accept`, `edit`, `reject`, `respond` alt kümesi |
| `state` | enum | `pending` \| `approved` \| `edited` \| `rejected` \| `expired` |
| `requested_at` | timestamptz | Panelde "N dakikadır bekliyor" sayacı |
| `decided_at` | timestamptz null | |
| `decided_by` | text null | İnsan kullanıcı kimliği veya yetkili ajan |
| `decision_note` | text | Reddedilme gerekçesi ajana geri beslenir |
| `expires_at` | timestamptz null | Süre dolarsa `expired` + ilgili task `blocked` |

Kural: `approval.state = pending` iken ilgili `task.state` zorunlu olarak `waiting_approval`
ve `agent.status` zorunlu olarak `waiting_approval` olmalıdır. Bu üçlü tutarlılık panelin
doğruluk garantisidir; tetikleyici (trigger) ile zorlanmalıdır.

### Ekran karşılıkları
| Panel bölümü | Sorgu kaynağı |
|---|---|
| Kadro ızgarası (kim ne yapıyor) | `agent` + `task` join, `last_heartbeat_at` ile canlılık |
| Devir grafiği (kim kimden aldı) | `handoff`, son N saat |
| Kuyruk | `task where state in (queued, assigned)` priority sırayla |
| Onay bekleyenler | `approval where state = pending` bekleme süresine göre |
| Son eylemler akışı | `event` ters kronolojik, SSE ile canlı push |
| Maliyet paneli | `event` üzerinde cost toplamı, ajan ve iş kırılımı |

### Uygulama notları
- Canlı yayın için WebSocket yerine **SSE** yeterli ve daha basit; panel tek yönlü tüketici.
- `event` tablosu hızla büyür: 30 gün sonrası için özet tabloya rollup, ham veri Langfuse'ta kalsın.
- Ajan runtime'ı ile panel arasındaki sözleşme tek bir `POST /events` uç noktası olmalı;
  ajan çerçevesini (CrewAI, OpenClaw, kendi kodumuz) değiştirsek bile panel değişmez.
- İlk sürümde board entegrasyonu yapılmasın; `task.external_ref` alanı ileride Kanboard/ERPNext
  bağlamak için boş bırakılsın.

---

## Doğrulama özeti (canlı ölçüm, 2026-08-15 22:21 UTC)

Ölü veya kapanmış: `joonspk-research/generative_agents` (son commit 2023-08-11),
`OpenBMB/AgentVerse` (2024-09-09), `kaleidos-ventures/taiga` (2023-12-13),
`FlowiseAI/Flowise` (arşivlendi, `archived: true`).

Durgunlaşan: `BloopAI/vibe-kanban` (2026-04-24), `microsoft/autogen` (2026-04-15, bakım modu),
`AgentOps-AI/agentops` (2026-06-25).

Sahiplik değişimi: Langfuse → ClickHouse (Oca 2026, MIT korunuyor), Helicone → Mintlify
(Mar 2026, bakım modu).

Lisans uyarısı: Phoenix ELv2, Dify çok kiracılı yasağı, n8n fair-code (OSI değil),
Plane AGPL-3.0, Claude Squad AGPL-3.0.

## Gerçekleşme notu (2026-08-16 05:40 turu — Aşama 11 madde 2 gözden geçirmesi)

Yukarıdaki "Asgari Veri Modeli (taslak)" bölümü (5 varlık: `agent`/`task`/`handoff`/`event`/
`approval`, PostgreSQL+ULID) **fiilen kurulmadı.** `flamango/panel/veri_katmani.py` bizzat
okunarak doğrulandı (kural 4): panel gerçekte Aşama 5'te kurulan omurga şemasının
(`Ajan`/`IsKaydi`/`OnayTalebi`/`AjanEylemi`) üstünde çalışıyor — ayrı bir gözlemleme şeması
açılmadı. Bu bir hata değil, GOREV §2 Aşama 5'in "önce hafif bir yerel defter ile uçtan uca
akışı çalıştır" talimatıyla tutarlı bilinçli bir sadeleştirme; ama taslak ile gerçek arasında
fark var ve bu daha önce hiçbir yerde yazılı değildi (kural 4/11 gereği burada kayda geçirildi).
Somut karşılıklar: `agent`→`Ajan` (ancak `status`/`current_task_id`/`cost_to_date`/`model` alanları
yok — durum `IsKaydi`+`OnayTalebi`'den her sorguda türetiliyor, ayrı yazılan bir alan değil),
`task`→`IsKaydi` (parent/depends_on/attempt yok), `approval`→`OnayTalebi` (gate/options/expires_at
yok), `event`→`AjanEylemi` (trace_id/cost/tokens yok — Langfuse/OTel bağlantısı hiç kurulmadı),
`handoff`→ ayrı tablo yok, devir bilgisi `AjanEylemi.aciklama` serbest metninde. Sonuç: panel
çalışıyor ve gerçek veriden besleniyor (Aşama 8'de kanıtlandı), ama taslaktaki zengin alan
seti (heartbeat, maliyet takibi, trace bağlantısı, resmi devir kaydı) **yok** — ölçek büyürse
bu taslak yeniden gündeme gelebilir, şimdilik gerek görülmedi (kural 1). Yeni Bekleyen Karar
açılmadı, bu bir tasarım notu.

## Kaynaklar
- GitHub REST API (`gh api repos/*`) — tüm yıldız, lisans, `pushed_at`, `archived` değerleri
- [Flowise Sunset](https://flowiseai.com/sunset)
- [ClickHouse acquires Langfuse](https://clickhouse.com/blog/clickhouse-acquires-langfuse-open-source-llm-observability)
- [Helicone is joining Mintlify](https://www.helicone.ai/blog/joining-mintlify)
- [Migrate Semantic Kernel and AutoGen to Microsoft Agent Framework](https://devblogs.microsoft.com/agent-framework/migrate-your-semantic-kernel-and-autogen-projects-to-microsoft-agent-framework-release-candidate/)
- [Langfuse Agent Graphs](https://langfuse.com/docs/observability/features/agent-graphs)
- [Arize Phoenix LICENSE (ELv2)](https://github.com/Arize-ai/phoenix/blob/main/LICENSE)
- [Langfuse LICENSE (MIT + ee/)](https://github.com/langfuse/langfuse/blob/main/LICENSE)
- [Dify LICENSE](https://github.com/langgenius/dify/blob/main/LICENSE)
- [n8n Sustainable Use License](https://docs.n8n.io/sustainable-use-license/)
- [Laminar self-hosting](https://laminar.sh/docs/self-hosting/overview)
- [AgentScope Studio](https://doc.agentscope.io/tutorial/task_studio.html)
- [Plane webhooks](https://developers.plane.so/dev-tools/intro-webhooks)
- [Huly self-hosting](https://docs.huly.io/getting-started/self-host/)
- [LangChain human-in-the-loop / Agent Inbox](https://docs.langchain.com/oss/python/langchain/human-in-the-loop)
- [ChatDev README](https://github.com/OpenBMB/ChatDev)
- [AI Town README](https://github.com/a16z-infra/ai-town)
- [TinyTroupe README](https://github.com/microsoft/TinyTroupe)
