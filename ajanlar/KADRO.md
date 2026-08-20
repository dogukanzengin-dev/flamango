# FLAMANGO Ajan Kadro Kütüğü

Bu dosya `Ajan` ortak defter tablosunun (flamango/omurga/schema.sql) insan-okunur özetidir.
İçerik yalnız rol/sorumluluk/rapor hattı/onay noktalarını özetler — **system prompt ve
skill dosyalarının kendisi burada yoktur** (GOREV.md talimatı). Ayrıntı için her rolün
`flamango/ajanlar/<KOD>/AJAN.md` dosyasına, kaynağı için `01_ORGANIZASYON/rol-kartlari/<KOD>.md`
dosyasına bakın. Bu özet 07_AJAN_KADRO_YONETIMI klasörüne Drive kopyası olarak yüklenir.

16 rol, 16/16 paket tamamlandı (Aşama 4). Hepsi `durum=aktif`.

| Kod | Ad | Rapor eder | D (insan) onayı gereken adımlar | Skill dosyası |
|---|---|---|---|---|
| GK | Genel Koordinatör | D (doğrudan) | Yok (rutin serbest akar); çözülemeyen eskalasyon (2 tur sınırı) zorunlu D'ye gider | 1 |
| TİC | Ticaret Direktörü | GK | K2 (teklif/fiyat — D imzalar), K8 (yayın onayının dolaylı parçası) | 1 |
| TES | Teslim Direktörü | GK | K4 (üretime çıkış/teslim — TSY+DVO hazırlar, TES gözetir, D onaylar) | 1 |
| KUR | Kurumsal İşler Direktörü | GK | K3, K5, K6, K7'nin gözetim/koordinasyon tarafı (asıl imza/onay D'nindir) | 1 |
| SG | Satış Geliştirme | TİC | Yok — nitelendirme (adım 1-2) tamamen onaysız | 1 |
| MT | Müşteri Temsilcisi | TİC | K1 (ilk dış temas), K2 (teklif/fiyat) | 1 |
| PZ | Pazarlama ve İçerik | TİC | K8 (şirket adına yayın; müşteri adı geçiyorsa ayrıca müşteri izni) | 1 |
| ÇM | Çözüm Mimarı | TES | Yok — kapsam üretimi (adım 4) onaysız, yalnız KLT denetler | 1 |
| TSY | Teslim Yöneticisi | TES | K4 (üretime çıkış — TSY+DVO hazırlar, D onaylar) | 1 |
| TST | Test | TSY (doğrudan) | Yok — geçti/başarısız kararı onaysız | 1 |
| DVO | Altyapı ve Güvenlik | TES (günlük) / KUR (güvenlik, çift bağ) | K4'ün parçası; güvenlik nedenli durdurma ise onay GEREKMEZ (veto, sonradan kütüğe yazılır) | 1 |
| GEL | Geliştirici (4 dal) | TSY (tek kapı) | Yok — geliştirme (adım 8) serbest akar | 1 |
| MAL | Mali İşler | KUR | K5 (fatura/para hareketi), K6 (tahsilat hatırlatması müşteriye gidiyorsa) | 1 |
| HUK | Sözleşme ve Uyum | KUR | K3 (sözleşme imzası — D imzalar, devredilemez), K6 (hukuki takip) | 1 |
| KDR | Kadro ve Yetki | KUR | K7 (yeni rol açma/yetki genişletme/rol kapatma — KDR önerir, D onaylar) | 1 |
| KLT | Kalite Kapısı | KUR | Yok — rutin geçti/döndü onaysız; yalnız D'nin KLT kararını gerekçeyle geçersiz kılması kütüğe yazılır | 1 |

## Yapısal notlar
- **Çift bağ (kasıtlı):** DVO — günlük işte TES'e, güvenlik konusunda doğrudan KUR'a rapor
  eder. Çakışma çözümü ve gerekçe: `flamango/ajanlar/DVO/AJAN.md`.
- **Paralel bağımsız üçlü:** MAL, HUK, KDR — hepsi KUR'a bağlı, birbirine iş devretmez.
- **Ortak gövde + dal deseni:** GEL tek rol kartı/paket ama 4 beceri dalına ayrılır (dallar
  görev tanımı değil beceri seti farkı olduğu için ayrı AJAN.md açılmadı).
- **Denetleyen ≠ rapor edilen zinciri:** KLT, denetlediği TİC/TES hattına değil KUR'a rapor
  eder — çıkar çatışmasını yapısal olarak engellemek için (KLT.md gerekçesi).

## Kaynak ve doğrulama
- Kaynak: her satır ilgili `flamango/ajanlar/<KOD>/AJAN.md` dosyasının "Kime rapor eder" ve
  "İnsan (D) onayı gereken adımlar" bölümlerinden alındı (2026-08-16 03:35 turu).
  ile birebir eşleşir.
- 16 kayıt `flamango/omurga/defter.db` → `Ajan` tablosuna işlendi (bkz. ILERLEME.md,
  bu turun kaydı). Doğrulama: `sqlite3 defter.db "SELECT COUNT(*) FROM Ajan;"` → 16.
