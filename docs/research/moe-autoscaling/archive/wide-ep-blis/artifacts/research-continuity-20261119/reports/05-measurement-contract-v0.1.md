**P+D1 GPU Ölçüm Sözleşmesi v0.1 — İNCELEME TASLAĞI**

Bu sözleşme Q’dan fiziksel karakterizasyona geçişi tanımlar. **Kod değişikliği, GPU çalıştırma veya G0 onayı değildir.** Mevcut functional smoke tekrar kullanılabilir; karakterizasyon iddiaları için aşağıdaki sınırlı ölçüm ekleri ayrıca onaylanmalıdır.

**1. Kapsam ve desteklenebilir iddialar**

Hedef: Qwen3-30B-A3B BF16; bağımsız P ve D1 grupları; grup başına TP1/PP1/DP2/EP2; toplam dört eşzamanlı fiziksel GPU. P→D1 serial NIXL READ ve DeepEP HT kullanılacak.

İlk sözleşme şu ayrımları hedefler:

| İddia | Kabul edilebilir kanıt | Sınır |
|---|---|---|
| **Q — Functional doğruluk** | Dört rank-pair, gerçek EP2 kernel’leri, kimlikli NIXL READ ve geçerli terminal sonuç | Kapasite veya performans üstünlüğü değildir |
| **M — Scheduler kararı** | Aynı request/kararda readiness, allocation, bütçe ve grant kaydı | Yerel engel, sistemin tek darboğazı değildir |
| **M — Fiziksel execution** | Gerçek P/D işine bağlı all-rank diagnostic trace | Uzun operasyon tek başına kapasite sınırlaması değildir |
| **M — Serving davranışı** | Profiler kapalı request-level sonuçlar ve gerçekleşen yük | Yalnız ölçülen workload/layout koşullarına aittir |
| **Nedensel kapasite etkisi** | İlgili alternatifleri dışlayan kanıt veya ayrıca tanımlanmış kontrollü değişim | İlk M koşusundan otomatik çıkmaz |

C kalibrasyonu, S bağımsız doğrulaması, altı-GPU I müdahalesi ve KEDA/LWS bu sözleşmenin dışında kalır.

**2. Çalıştırmadan önce dondurulacak girdiler**

Aşağıdakiler run manifestinde bulunmalı; boş alanlar execution release’i engeller:

- vLLM kaynak tabanı: `db9527a46873454610df6dbedf79a36d6bf1a7f6`; kullanılan yerel patch’lerin ayrı diff/hash’i.
- Router tabanı: `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`; sidecar build kimliği.
- Benchmark tabanı: `dce3622d3af357ce528eebd5ae575c999cb8146b`; kullanılan research dosyalarının hash’leri.
- Model/tokenizer revision: `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39`; config, index ve shard checksum’ları.
- Immutable image digest’leri; gerçek Torch/CUDA/NCCL/DeepEP/NIXL/UCX/NVSHMEM sürümleri ve build receipt’i.
- GPU UUID/SKU/memory, node ve NVLink/peer-access kanıtı; P–D network yerleşimi.
- Gerçek endpoint eşlemesi: P `8000/8001`; D1 sidecar `8000/8001` → vLLM `8200/8201`; NIXL endpoint’leri ayrıca.
- Workload materyali/seed, planlanan offers, output sınırları, warmup/reset, tekrar ve gözlem süreleri.
- Harness sürümü ve ölçüm şeması; yetkili operatör, resource/time/retry bütçesi ve açık Q/M execution izni.

Mevcut adayda graph modu `NONE`, prefix caching kapalı, DBO/EPLB kapalı ve KV load failure politikası `fail` kalmalı. Değişiklik yeni ölçüm varyantıdır; sessizce aynı sonuç grubuna katılamaz. [Mevcut smoke ve pin gereksinimleri](/Users/ayberk/dev/llm-d/docs/research/wide-ep-blis/PD1_4GPU_SMOKE.md:9)

Mevcut G0 kuralı veya yalnız bounded diagnostic için verilmiş bir istisna, M çalıştırma izni olarak genişletilemez.

**3. Öncelikli kanıt tablosu**

“Dışa açık” üretici yolunun kaynakta var olduğunu belirtir; hedef GPU koşusunda toplandığını belirtmez.

| Öncelik / gözlem | Ölçülen nicelik, kapsam ve üretici | Kayıt/sampling/zaman | Korelasyon ve desteklediği iddia |
|---|---|---|---|
| **Zorunlu — Client ledger** | Offer/attempt, içerik teslimleri, terminal/error; request kapsamı | Her planlanan offer ve her streaming parçası; client monotonic saniye | Aynı attempt’in TTFT, TPOT ve terminali; serving sonucu |
| **Zorunlu — P/D join** | Sidecar UUID, frontend/internal child ID, rank endpoint, remote descriptor | Event/transaction bazlı; ham loglar korunur | Parent→P→D kimlik zinciri; numeric ID eşitliği varsayılmaz |
| **Zorunlu diagnostic — Scheduler** | Değerlendirildi/atlanıldı, readiness, bütçe/slot, pozitif grant; `Scheduler.schedule()` | Önceden sınırlandırılmış karar aralığı; core-local sıra/zaman | Yerel kararın nedeni; yalnız request state’inden çıkarılamaz |
| **Zorunlu diagnostic — KV** | Allocation attempt/result; gerekli, boş ve rezerve blok; preemption | İlgili allocation anında; blok birimi | O attempt’in neden reddedildiği; occupancy proxy’siyle ikame edilemez |
| **Zorunlu diagnostic — Batch/execution** | Gerçek üyelik, scheduled/computed token, context; worker trace’i | Aynı P/D işi sırasında; her ilgili EP rank’i | Grant→worker işi→output ilişkisi; profiler clock/birimi ayrıca doğrulanır |
| **Zorunlu — NIXL** | Descriptor, request/handle ilişkisi, DONE, byte/error farkları | Event ve before/after counter/histogram | Gerçek READ ve receive yolu; aggregate veri tek başına request timeline’ı değildir |
| **Derin attribution için** | Expert yerleşimi/token sayısı, kernel şekli/süresi, dispatch/combine bağımlılıkları | Katman/batch/rank; içeride veya profiler’da | Skew→execution→kritik yol ayrımı; ilk serving eğrisi için tamamı şart değildir |
| **Sonraki I için** | Authority incarnation/G/E, effective order, adaylar, seçim ve başarılı dispatch | Her command ve binding | Fiziksel E0/E1; dört-GPU kontratında uygulanmaz |

Kaynak dayanakları: [grant alanları](/Users/ayberk/dev/vllm/vllm/v1/core/sched/output.py:232), [allocation kontrolü](/Users/ayberk/dev/vllm/vllm/v1/core/kv_cache_manager.py:565), [HT expert/dispatch bilgisi](/Users/ayberk/dev/vllm/vllm/model_executor/layers/fused_moe/prepare_finalize/deepep_ht.py:125).

**4. Client outcome sözleşmesi**

Her planlanan offer için aşağıdaki kayıt zorunlu:

| Alan grubu | İçerik |
|---|---|
| Kimlik | `run_id`, workload/offer anahtarı, benzersiz `attempt_id`, varsa retry-parent; wire ve response ID’leri |
| Gönderim | Planlanan arrival, gerçek submission başlangıcı, submission sonucu; aynı client clock domain’i |
| Streaming | Parça sıra numarası, receive zamanı, ham SSE/delta, içerik/metadata ayrımı; varsa gerçek token ID/sayısı |
| Terminal | HTTP sonucu, stream-end, finish reason, usage/output sayısı, hata, timeout, cancellation ve bunların kaynağı |
| Zamanlar | İlk içerik, son içerik, terminal receive ve gözlem cutoff’u ayrı |
| Türetilenler | TTFT, mean TPOT, e2e; metric basis ve completeness durumu |

**Token ile parça ayrımı zorunlu.** Bir SSE parçası birden fazla token taşıyabilir. Token timestamp’i doğrudan elde edilmediyse parçalar arasına sentetik token zamanları yerleştirilmeyecek.

İlk sürüm için önerilen, onaya sunulan client ölçümleri:

\[
TTFT_{\text{delivery}}=t_{\text{ilk içerik}}-t_{\text{gerçek submission}}
\]

\[
TPOT_{\text{delivery}}=
\frac{t_{\text{son içerik}}-t_{\text{ilk içerik}}}{N_{\text{output}}-1}
\]

İkinci değer, output-count semantiği doğrulanmış ve \(N_{\text{output}}\ge2\) olduğunda hesaplanır. Bu **client delivery ölçümüdür**; GPU token üretim aralığı veya per-token ITL diye sunulmaz. Parça birleşmesi ayrıca kaydedilir.

Tek-token sonuçta TPOT `undefined` olmalı; sıfır yazılmamalı. Joint SLO’da nasıl değerlendirileceği önceden onaylanmalı. İstekler gerçekleşen uzunluklarına bakılarak sonradan denominator’dan çıkarılamaz.

Native server mean TPOT ayrı tutulur: kaynak ilk/son EngineCore token zamanları üzerinden hesaplıyor; client ölçümüyle eşit kabul edilemez. [Native hesap](/Users/ayberk/dev/vllm/vllm/v1/metrics/stats.py:535)

**Joint SLO ve goodput**

TTFT/TPOT limitleri, metric basis, valid terminal, uzunluk ve deadline politikası onaylandıktan sonra her offer için:

- `PASS`: Geçerli terminal ve bütün ortak SLO koşulları doğrulandı.
- `FAIL`: Açık hata/reject veya doğrulanmış SLO ihlali.
- `UNKNOWN`: Terminal/ölçüm eksikliği nedeniyle sonuç belirlenemiyor.

Timeout, sunucu hatasıyla eşitlenmez. Onaylı deadline/SLO kuralıyla başarısızlık kanıtlanıyorsa sıfır attainment; aksi durumda unresolved kaydı tutulur. Cleanup cancellation, doğal serving failure değildir.

Bilinen sonuçlarda:

\[
G=\frac{\text{joint SLO’yu sağlayan offer sayısı}}{H}
\]

Denominator planlanan offer penceresi \(H\)’dir; follow-up bunu büyütmez. Unknown sonuç varsa point estimate yerine alt/üst goodput sınırı verilir. Verifiably unsent offer, server failure olarak etiketlenmez; sender geçerliliği ayrıca değerlendirilir.

Mevcut preregistration’daki administrative follow-up süresi request timeout değildir. Bu taslak da yeni bir completion SLO belirlemiyor. [Kanonik ascertainment ve denominator kuralları](/Users/ayberk/dev/llm-d/docs/research/wide-ep-blis/PREREGISTRATION.md:17)

**5. Sınırlı diagnostic kayıt sözleşmesi**

**Scheduler/KV**

Blanket logging yerine önceden belirlenmiş request ve karar aralığı kapsanır. Aralık, hedef istekle kaynak yarışına giren diğer request’lerin etkisini de açıklayabilmeli.

Asgari karar kaydı:

- Core/rank kimliği ve yerel karar sırası.
- Request’in state’i, scan konumu ve gerçekten değerlendirilip değerlendirilmediği.
- Readiness sonucu; remote receive üyeliği.
- İlgili kontrol anındaki token bütçesi ve aktif sequence sayısı.
- Allocation denenmişse girdisi, sonucu ve reddeden branch.
- Pozitif grant; varsa preemption ve etkilediği request.
- Worker submission/sonuç ilişkisi.

Böylece aşağıdakiler ayrı tutulur:

`allocation reddi` / `allocation’a hiç ulaşılmadı` / `budget/slot kesti` / `remote deferred` / `running fakat grant yok`.

“Grant var, execution henüz görülmedi” ifadesi **“execution yapılmadı”** olarak etiketlenmez. Kesin pre-submission program noktası veya eksiksiz operation kaydı gerekir.

`capacity` waiting metriği bu kaydın yerine geçmez; native kaynakta non-deferred waiting popülasyonudur. [Popülasyon üretimi](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:2887)

**EP execution**

Diagnostic profiler, seçilen **gerçek disaggregated istek/batch’i** kapsamalı; P ve D1’in ilgili iki EP rank’i birlikte kaydedilmeli.

Mevcut ayrı direct-rank profiler propları Q için kalabilir; P/D request trace’i olarak kullanılamaz. [Mevcut profil yolu](/Users/ayberk/dev/llm-d/.github/scripts/e2e/research-1525-ep2-smoke.py:512)

Gerekli bağ:

`karar/grant kümesi → worker forward → GPU operasyonları → output ilerlemesi`.

İzole tek gerçek istek aralığında dışlama yoluyla sınırlı join kabul edilebilir. Çok-request batch için explicit batch-membership bağı gerekir.

Trace şu ayrımları desteklediği ölçüde raporlanır:

1. Expert token sayısı farkı.
2. Kernel iş şekli farkı.
3. Execution-time farkı.
4. Gerekli completion yolundaki gecikme.

Eksik basamak varsa sonraki basamak `UNSUPPORTED` kalır. Tek-rank uzun collective, transport darboğazı kanıtı değildir.

CPU `iteration elapsed` GPU süresi olarak kullanılmaz; non-blocking gönderim sonrası future beklemesini ölçebiliyor. [Native step](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:631)

**P/D ve zaman korelasyonu**

Kimlik zinciri:

`client attempt → sidecar/frontend ID → P child → remote descriptor → D child/core → receive tüketimi → ilk pozitif decode grant`.

Sidecar ayrı UUID üretiyor, vLLM internal suffix ekleyebiliyor. Textual eşitlik yerine actual header/response/descriptor ilişkisi doğrulanmalı. [Sidecar](/Users/ayberk/dev/llm-d-router/pkg/sidecar/proxy/connector_nixlv2.go:64), [internal request ID](/Users/ayberk/dev/vllm/vllm/v1/engine/input_processor.py:325)

Core incarnation iddiası güvenilir producer/başlatma kanıtına dayanmalı; salt PID yeterli değil. Eksik provenance uydurulmaz.

Ham timestamp, clock domain ve birim korunur. Yerel program sırası ve explicit event bağımlılıkları kullanılabilir; farklı process/GPU timestamp’leri doğrulanmış alignment olmadan çıkarılamaz. Native event dokümantasyonu da bu sınırı koyuyor. [EngineCore eventleri](/Users/ayberk/dev/vllm/vllm/v1/engine/__init__.py:180)

Source release için “Finished sending” logu free yoluna giriş kanıtıdır. Kesin release zamanı/blok sahipliği iddiası gerekiyorsa post-free kanıt gerekir; yoksa alt iddia unsupported kalır. [Receive/free yolu](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:3140)

**6. Asgari ölçüm fazları ve kabul kuralları**

| Faz | Giriş ve zorunlu gözlemler | Kabul | Durma/eksik kanıt |
|---|---|---|---|
| **0 — Release/ölçüm preflight** | Onay, immutable pins, endpoint/GPU haritası, clock/record schema, workload ve bütçe | Manifest tamam; eksik alanlar açık | Eksik approval, pin veya erişim: `BLOCKED` |
| **1 — Bounded Q** | Dört fiziksel GPU; iki bağımsız EP2 dünya; dört serial P→D1 rank-pair | Kernel, remote descriptor/READ, pozitif byte, hata farkları ve terminal join’leri geçer | Rank, transfer veya terminal çelişkisi: `FAIL`; kayıt yokluğu: alt iddia `BLOCKED` |
| **2 — Diagnostic M** | Q geçer; gerçek P/D işinde profiler ve sınırlı karar kaydı | Local engel ile execution/transfer sınırları ayrıştırılabilir | Blokaj hiç oluşmadıysa `NOT_OBSERVED`; yokluğu bottleneck-free kanıtı değil |
| **3 — Unprofiled M** | Profiler kapalı; tekrarlanabilir reset/warmup; request ledger ve gerçekleşen yük | Sonuç bütünlüğü ve ölçülen servis/latency raporu geçerli | Sender sapması, restart, join kaybı: ilgili ölçüm `INCONCLUSIVE/BLOCKED` |

Profiler koşuları repeated serving-performance sonuçlarıyla havuzlanmaz. Diagnostic sonrası temiz hazırlık koşulları tekrar uygulanır. Profiling overhead ölçülmediyse “ihmal edilebilir” denmez.

**SLO ve knee**

Sayısal limit seçilmiyor:

- Dışarıdan gerekçeli SLO varsa önceden onaylanır.
- D1-reference türetimi kullanılacaksa kural referans gözlemlerinden önce belirlenir; limitler scored ölçümlerden önce dondurulur.
- SLO-attainment hedefi ve knee belirleme yöntemi ayrıca onaylanır.
- İlk M sonuçları, bu seçimler yoksa descriptive servis eğrisidir; “SLO kapasitesi/knee PASS” değildir.
- Gözlenen eğri uygun sınırı bracket etmiyorsa knee tanımlanmış sayılmaz. Kararlılık sınırı ile SLO knee ayrı raporlanır.

Hiçbir ölçüm eksik kanıtı başarılı bir fiziksel iddiaya çeviremez. `FAIL` gözlenen çelişkiyi; `BLOCKED` gerekli koşul/kanıt yokluğunu; `UNSUPPORTED` kapsam dışı veya elde edilemeyen alt iddiayı belirtir.

**7. BLIS eşlemesi ve veri ayrımı**

| Ölçüm | İlgili BLIS bileşeni | Tanımlanabilirlik sınırı |
|---|---|---|
| Kapasite/rezervasyon ve karar/grant | Scheduler/KV state transitions | Konfigürasyon kapasitesi queue uyumu için serbest fit parametresi yapılmamalı |
| Batch/context + fiziksel execution | Şekle bağlı latency modeli | Tek toplam süreden attention/host/expert maliyetleri ayrı belirlenemez |
| Expert iş ve yerleşim kaydı | Imbalance profilleri | Retrospektif profile uyum bağımsız workload tahmini değildir |
| All-rank operation bağımlılıkları | Ortak EP progression | Aynı E0 süresi farklı E1 batch’lerinde farklı tepki veren maliyetlerle eşlenebilir |
| READ, receive/admission, hold/release | P/D ownership ve transfer modeli | Payload ve scheduler/notification gecikmesi tek sabite gömülmemeli |
| Client outcomes | Frontend/delivery ve terminal sonuç modeli | Server token zamanı client delivery zamanı yerine geçmez |

BLIS bu ayrımların bir kısmını açık durum, bir kısmını effective cost ile temsil ediyor. [Grant–execution ayrımı](/Users/ayberk/dev/blis-vllm/compat/engine/engine.go:920), [grup fiyatlaması](/Users/ayberk/dev/blis-vllm/compat/contract/dpgroup.go:176)

Bu sözleşmeyle kalibrasyon başlamaz:

- Q verisi fitting dışında kalır.
- M verisinin ileride training/reference olarak kullanımı açıkça kaydedilmeli; aynı veri bağımsız S diye sunulamaz.
- Tek payload/şekil, birden fazla transfer veya compute katsayısını ayrı belirlemeye yetmeyebilir.
- Bağımsız doğrulama yeni workload/trace lineage’ında yapılır.
- D2 counterfactual’ı ancak sonraki altı-GPU I ile sınanır.

**8. En küçük değişiklik açıkları, ortamlar ve son karar**

Yalnız şu dar açıklar kapatılmalı:

| Açık | En küçük önerilen çözüm | Yeri |
|---|---|---|
| Client timing/attempt kaydı | Mevcut inference-perf alanlarını doğrulamak; yetersizse yalnız eksik request/stream receipt’ini tamamlamak | Ayrı M harness/export adaptörü |
| Local karar nedeni | Sınırlı scheduler/allocator diagnostic receipt’i; tüm çalışma boyunca blanket log değil | Hedefli diagnostic hook |
| Gerçek P/D işiyle profil bağı | Mevcut profiler start/stop ve raw trace yolunu ilgili işe bağlamak; çok-request için batch üyeliği marker’ı | Diagnostic ölçüm yolu |
| Kimlik/ownership join’i | Mevcut descriptor/log/receipt’leri açık namespace’lerle birleştirmek; yalnız zorunlu eksik sınır için ek kayıt | Evidence adapter; gerektiğinde dar hook |

Functional smoke’un production-default veya genel collector’a dönüştürülmesi gerekmiyor. Mevcut wrapper’ın gereken bütün client alanlarını verdiği henüz doğrulanmış değil; `harness.name=inference-perf` bu kanıt değildir.

| Ortam | Bu sözleşme açısından durum |
|---|---|
| **Yetkili llm-d GPU ortamı** | Pinned release, dört uygun GPU/yerleşim, private endpoint/log/exec/profiler erişimi ve açık Q/M izniyle hedef ortam olabilir |
| **Bağımsız uyumlu GPU ortamı** | Aynı model/build/parallelism ve yerleşim kanıtıyla Q/M sağlayabilir; EPP, KEDA veya llm-d deployment davranışını kendiliğinden doğrulamaz |
| **Kaggle T4×2** | Tamamlanmış küçük-model NIXL diagnostik olarak korunur; bu dört-GPU BF16 EP2 sözleşmesini veya BLIS kalibrasyonunu karşılamaz |

Hedef aday H100 80 GB, grup içi iki GPU arasında NVLink/peer access kullanıyor. Başka SKU veya placement aynı ölçüm alanı kabul edilmeden ayrıca incelenmeli. Mevcut image/altyapı pinleri tamamlanmadan offline qualification GPU qualification sayılmaz.

**Son karar:** Sözleşme incelemeye hazır bir ilk taslaktır. Uygulama ve execution hâlâ onay bekliyor. Sonraki dar karar, üç ölçüm ekini — client ledger, sınırlı karar receipt’i ve gerçek P/D profil korelasyonu — hangi mevcut yollarda tamamlayacağımızdır. Expert-specific mediation ve D2 admission ilk P+D1 karakterizasyonunun önkoşulu yapılmamalıdır.

Dosya değiştirmedim, test veya deney çalıştırmadım. M1-002 **IN_PROGRESS**, G0 **NOT_ACCEPTED** kalıyor.
