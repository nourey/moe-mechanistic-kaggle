**Karar: Dar bir P+D1 GPU ölçüm sözleşmesi yazmaya hazırız; mevcut smoke’u değiştirmeden nedensel kapasite karakterizasyonu yaptığımızı söylemeye hazır değiliz.** Kaynakta gerekli bilgilerin önemli bölümü var, ancak request → scheduler kararı → GPU işi → terminal sonuç ilişkisi mevcut dışa aktarımlarda tamamlanmıyor.

Bu turda üç somut sınır doğrulandı:

- DeepEP profilleri, dört P→D isteğinden **önce, ayrı doğrudan rank istekleriyle** alınıyor.
- Smoke istemcisi `stream=false` kullanıyor; HTTP sonucu ve body saklıyor, istemci token zamanlarını saklamıyor.
- NIXL “Finished sending” kaydı, ardından blok bırakma çağrısının yapıldığı noktayı gösteriyor; bağımsız bir post-release blok/refcount ölçümü değil.

Bunlar functional smoke’un değerini azaltmıyor. Destekleyebileceği iddiayı sınırlandırıyor.

**A. Ölçüm hazırlığı kararı**

| Kapsam | Değerlendirme |
|---|---|
| Fiziksel EP2/NIXL functional qualification | Kaynak ve offline hazırlık mevcut; gerçek GPU sonucu henüz yok |
| İlk servis karakterizasyonu | **Koşullu hazır:** istemci sonuç kaydı ve ilgili işin execution/transfer kayıtları eşlenmeli |
| KV reddi–token bütçesi–remote deferral ayrımı | **Mevcut exportlarla yetersiz:** karar ayrıntıları içeride |
| Expert compute–transport kritik yol ayrımı | **Profiling ve ek korelasyon gerekli** |
| Fiziksel E0/E1 | Sonraki kapsam; Real readiness ve production admission yolu hâlâ ayrıca açık |

İncelenen checkout tabanları:

- vLLM: `db9527a46873454610df6dbedf79a36d6bf1a7f6`
- blis-vllm: `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`
- inference-sim: `5281fc964fb6053af40ffea24ddb3307374f1943`
- router: `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`
- benchmark: `dce3622d3af357ce528eebd5ae575c999cb8146b`
- llm-d: `4722fa3984dd4ec5cdb264adc16afbd6194d549b`

Scheduler, metrics ve incelenen DeepEP/sidecar yolları upstream tabanda; EngineCore incarnation üreticisi yerel patch. Research authority ve dört-GPU driver/config dosyaları da yerel değişikliklerdir. Bunları yayımlanmış upstream özellikler olarak değerlendirmiyorum.

Mevcut adayın `cudagraph_mode=NONE`, DeepEP HT, prefix caching kapalı ve DBO kapalı başlangıç davranışı korunmalı. Bu koşullarda graph kaynaklı DP padding açıklaması kullanılamaz. [Driver argümanları](/Users/ayberk/dev/llm-d/.github/scripts/e2e/research-1525-ep2-smoke.py:143)

**B. Asgari nedensel kanıt matrisi**

Aşağıdaki iki tablo aynı altı ölçüm ihtiyacını tamamlıyor. “Dışa açık”, üretici yolunun kaynakta bulunduğunu ifade ediyor; hedef GPU koşusunda toplandığını ifade etmiyor.

| No / nedensel soru | Gerekli gözlem, üretici ve kayıt noktası | Birim / kapsam | Erişilebilirlik |
|---|---|---|---|
| **S — İstek neden grant alamadı?** | `Scheduler.schedule()` scan sırası, readiness kontrolü, kalan token/sequence bütçesi; `SchedulerOutput.num_scheduled_tokens` | Request/karar; token ve request sayısı | Grant içeride. Queue/running sayıları dışa açık. Tam karar nedeni dışa aktarımı doğrulanmadı |
| **K — Allocation gerçekten reddedildi mi?** | `KVCacheManager.allocate_slots()` girdileri, gerekli/boş/rezerve bloklar, reddeden kontrol; preemption sonucu | Request/attempt; blok | İçeride. Occupancy ve preemption aggregate olarak dışa açık |
| **B — Hangi batch hangi fiziksel işi yaptı?** | Gerçek request üyeliği, scheduled/computed token ve context; worker CPU/CUDA trace’i | Rank/batch/request; token, süre | Batch bilgisi içeride; fiziksel zamanlama profiler’a bağlı. Tam join yok |
| **X — Expert işi mi, iletişim/bekleme mi uzadı?** | HT dispatch layout, receiver expert token sayıları, yerleşim, expert ve dispatch/combine operasyonları ve bağımlılıkları | Katman/expert/rank/stream | Sayılar içeride; kernel zamanları profiler’a bağlı; bütünlüklü attribution doğrulanmadı |
| **T — Remote KV’nin hangi aşaması gecikti?** | Allocation, READ/handle, worker DONE, notification, scheduler receive tüketimi, ilk grant, source free | Request/transfer/engine; blok, byte, saniye | Bazı debug logları ve aggregate telemetry mevcut; tam olay zinciri yok |
| **O — İç ilerleme istemci başarısına dönüştü mü?** | Offered attempt, gerçek binding, ilk/son içerik, token sayısı, terminal/error/timeout | Parent request/attempt; istemci süresi | Smoke terminal body saklıyor. İstemci TTFT/TPOT kaydı yok. Native server histogram/span yolları mevcut |

Karar ve grant alanları [scheduler çıktısında](/Users/ayberk/dev/vllm/vllm/v1/core/sched/output.py:232), allocation sınırları [allocator’da](/Users/ayberk/dev/vllm/vllm/v1/core/kv_cache_manager.py:565) bulunuyor.

| No | Gerekli korelasyon | Desteklediği çıkarım | Desteklemediği çıkarım / kritik sınır |
|---|---|---|---|
| **S** | Aynı core incarnation, rank, karar ve request; allocation’a ulaşıp ulaşmadığı | **L1:** İstek değerlendirildi, atlandı veya grant aldı | Waiting state tek başına neden değildir; budget’ın dolması fiziksel kapasite sınırı değildir |
| **K** | Aynı allocation attempt’in girdisi, sonucu ve sonraki karar | **L1:** Bu allocation şu koşulla reddedildi | GPU’nun boş kaldığı, grubun KV-limited olduğu veya ek KV’nin goodput artıracağı çıkmaz |
| **B** | Batch üyeliği → worker işi → output ilerlemesi | **L2:** Belirli iş fiziksel execution süresine katkı yaptı | Uzun kernel kritik yol dışında örtüşebilir; sürelerin toplamı grup süresi değildir |
| **X** | Bütün ilgili rank’lerde aynı katman/iş; token yerleşimi, stream bağımlılıkları ve completion | **L2:** Dengesizlik veya gecikme execution yolunda görüldü | Token skew tek başına bottleneck değildir; tek-rank collective süresi transport nedenini seçmez |
| **T** | P child ↔ descriptor ↔ D child; engine/worker/handle namespace; receive ve grant | **L1–L2:** Transfer ve scheduler geçişlerinin hangi sınırları geçtiği | Payload süresi notification/polling/admission gecikmesini içermez |
| **O** | Client attempt ↔ response ↔ child/binding; aynı request’in ortak SLO alanları | Tam kayıt varsa request-level outcome | Ayrı TTFT/TPOT histogramlarından joint SLO attainment veya goodput çıkarılamaz |

Buradaki **L3 kapasite sınırlaması**, mekanizmanın tanımlı koşullarda yararlı servisi gerçekten kestiğini göstermeyi gerektirir. **L4 müdahale etkisi**, uygun karşılaştırmada rahatlatmanın veya D2 admission’ının sonucu değiştirdiğini göstermeyi gerektirir. L1/L2 bu iki iddianın yerine geçmez.

Özellikle başarılı allocation, yalnızca remote pull başlatmış olabilir. Pozitif token grant’i de henüz teslim edilmiş decode tokenı değildir.

**C. Bileşenler arası olay korelasyonu**

Önerilen korelasyon yapısı bir **kanıt gereksinimidir**; mevcut birleşik bir schema veya collector değildir.

**İstek kimliği zinciri**

1. Client/run kimliği ve attempt ID.
2. Varsa EPP request ID, captured G/E ve seçilen endpoint.
3. Sidecar’ın P/D proxy kimliği.
4. P ve D frontend kimlikleri.
5. P ve D internal EngineCore request kimlikleri.
6. Transfer descriptor’ındaki remote request/engine ilişkisi.
7. Client terminal sonucu.

Bu isim alanları eşit kabul edilemez:

- Sidecar `handleNIXLV2()` ayrı UUID üretip P/D header’larına ekliyor. Gelen header’larla birleşme davranışı nedeniyle nihai frontend kimliği ayrıca doğrulanmalı. [Sidecar üreticisi](/Users/ayberk/dev/llm-d-router/pkg/sidecar/proxy/connector_nixlv2.go:64)
- vLLM frontend `X-Request-Id` kullanabiliyor. [Frontend seçimi](/Users/ayberk/dev/vllm/vllm/entrypoints/serve/engine/serving.py:120)
- Input processor external kimliği tutup internal kimliğe rastgele suffix ekleyebiliyor. [Internal kimlik üretimi](/Users/ayberk/dev/vllm/vllm/v1/engine/input_processor.py:325)

Mevcut `verify_pair()` response kimliği, P/D child logları, producer engine ve remote descriptor üzerinden **functional bir join** kurmayı hedefliyor. Kaynakta yararlı bir başlangıç var; gelecekteki fiziksel kayıtların formatı ve eşsizliği henüz qualification gerektiriyor. [Verifier](/Users/ayberk/dev/llm-d/.github/scripts/e2e/research-1525-ep2-smoke.py:405)

**Scheduler–GPU bağlantısı**

Gerekli anahtar kabaca:

`run + core incarnation + DP rank + yerel karar sırası → request/grant kümesi → worker operation`

Mevcut iteration numarası global batch kimliği değildir. `SCHEDULED` eventi de her decode grant’inin kaydı değildir; scheduler admission/resumption yollarında üretiliyor. Frontend timing hesabı ilk scheduled timestamp’i koruyor. [Event üretimi](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:1291), [event tüketimi](/Users/ayberk/dev/vllm/vllm/v1/metrics/stats.py:510)

Tek gerçek isteğin bulunduğu, diğer işlerin dışlandığı bir diagnostic aralıkta **dışlama yoluyla sınırlı ilişkilendirme** yapılabilir. Bu yöntem çok-request batch’lerde tam üyelik kanıtı sağlamaz.

**Transfer ve ownership bağlantısı**

| Geçiş | Kaynak üretici | Eksik veya dar kalan kanıt |
|---|---|---|
| P completion → hold | NIXL scheduler `request_finished()` | Callback’in dönmesi, blokların bırakıldığı anlamına gelmez |
| D allocation → pull | Scheduler allocation ve connector metadata | Post-allocation blok sahipliği receipt’i standart export değil |
| READ → DONE | Worker handle polling ve telemetry | Telemetry aggregate olduğunda request/handle ilişkisi kaybolur |
| DONE → scheduler readiness | `finished_recving` worker çıktısı ve scheduler tüketimi | İşleme gecikmesi için iki sınır ayrı kaydedilmeli |
| Readiness → ilk grant | Scheduler kararı | Receive logu ilk pozitif grant’i kanıtlamaz |
| Notification → P release | `finished_sending` tüketimi ve `_free_blocks()` | Mevcut log free çağrısından önce; post-free ownership bağımsız gözlenmiyor |

[NIXL completion üretimi](/Users/ayberk/dev/vllm/vllm/distributed/kv_transfer/kv_connector/v1/nixl/base_worker.py:3108), [scheduler tüketimi/free yolu](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:3140).

NIXL histogram count’u telemetry kaydı yapılan tamamlanmış transfer handle’larını sayar; genel durumda request sayısıyla eşit olmak zorunda değildir.

**Saat ve sıralama sınırı**

- Yerel program sırası ve explicit dependency, clock alignment olmadan da bazı “önce oldu” ilişkilerini kurar.
- Native EngineCore eventleri monotonic zaman taşır; kaynak bunların başka process timestamp’leriyle karşılaştırılmamasını açıkça söylüyor. [Event semantiği](/Users/ayberk/dev/vllm/vllm/v1/engine/__init__.py:180)
- Client süresi, server süresi ve GPU trace clock’u ayrı tutulmalı.
- Farklı host saatlerini çıkarmadan önce offset/belirsizlik doğrulanmalı. Aksi hâlde yalnız yerel süreler ve nedensel kısmi sıra raporlanmalı.
- Her join incarnation ve attempt sınırını içermeli; restart veya retry üzerinden çıplak ID eşleştirilmemeli.

Yerel incarnation üreticisi nonce ve rank sağlayabiliyor; endpoint opt-in ve utility responsiveness kapsamındadır. NIXL engine kimliğiyle otomatik bir birleşik receipt üretmiyor. [Yerel producer](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:1637)

**D. GPU profiling gereksinimleri**

Mevcut PyTorch worker profiler yolu CPU/CUDA activity ve rank-qualified trace üretimini destekliyor. Shape kaydı seçeneği var, varsayılanı kapalı. [Profiler factory](/Users/ayberk/dev/vllm/vllm/profiler/wrapper.py:675), [ayarlar](/Users/ayberk/dev/vllm/vllm/config/profiler.py:50)

İlk diagnostic için gerekli fiziksel bilgi:

- İlgili iki EP rank’inde CPU submission ve GPU operation aralıkları.
- Attention, expert compute, dispatch/combine operation kimlikleri.
- Stream/event bağımlılıkları ve önceki iş.
- Ham trace timestamp/duration birimleri ve clock metadata’sı.
- İlgili gerçek batch ile ilişki.

Mevcut smoke parser’ı kernel adı ve `dur>0` kontrolü yapıyor. Süre, overlap, dependency veya expert yükü analizi yapmıyor. [Trace doğrulayıcı](/Users/ayberk/dev/llm-d/.github/scripts/e2e/research-1525-ep2-smoke.py:438)

Ayrıca profil alınan doğrudan rank istekleri ile dört disaggregated çift isteği ayrı. Dolayısıyla mevcut tasarımdan “bu NIXL isteğinin expert kritik yolu” sonucu çıkmaz. [Profil çağrısı](/Users/ayberk/dev/llm-d/.github/scripts/e2e/research-1525-ep2-smoke.py:512), [çift istekleri](/Users/ayberk/dev/llm-d/.github/scripts/e2e/research-1525-ep2-smoke.py:568)

**Expert skew için dört ayrı basamak gerekir:**

`token count farkı → kernel iş şekli farkı → execution time farkı → gerekli completion yolunda gecikme`

EPLB-off HT yolunda token sayıları içeride var. Bunları toplamak için EPLB açmak doğru bir ölçüm kısayolu değildir; çalışma davranışını değiştirebilir. Tam per-expert süre hazır exporter olarak doğrulanmadı.

Diagnostic profiling ile tekrar edilen performans koşuları ayrılmalı. Shape/stack kaydı, tensor kopyası, logging ve synchronization ölçülen davranışı değiştirebilir. Operation süreleri toplanarak kritik yol hesaplanmamalı.

Native `iteration elapsed` ise GPU süresi yerine CPU future bekleme kapsamıdır; bu açığı kapatmaz. [Native step](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:631)

**E. D2 nedensel kanıtı**

İlerideki altı-GPU müdahalesi için asgari zincir:

1. Aynı resident kaynaklar ve geçerli kimlikler.
2. Authoritative E0/E1 commit ve effective order.
3. Her request’in captured epoch’u ve gerçek aday/seçim sonucu.
4. Gerçek dispatch ve D2 execution.
5. Eski D1 binding’lerinin korunması.
6. Aynı offered cohort için geçerli terminal ve joint SLO sonucu.

Authority receipt’i, D2’ye trafik gittiğini kanıtlamaz. Seçim receipt’i de başarılı dispatch’i kanıtlamaz.

Toplam E0/E1 farkını belirlemek için her expert kernel’in etkisini ayrıştırmak zorunlu olmayabilir. Ancak “kazanç KV rahatlamasından geldi” denecekse allocation reddi/rezervasyon değişimi ve bunun grant/servis etkisi; “expert rahatlaması” denecekse gerçek expert execution ve completion yolu gerekir.

Baskı azalması gerekli bir ara sonuç da değildir: Daha çok yararlı iş kabul eden sistem daha çok KV tutabilir.

Production Real treatment şu anda ayrıca kapalı; kaynak `LIVE_READINESS_UNAVAILABLE` döndürüyor. Bunu measurement hazırlığıyla tamamlanmış saymıyorum. [Real readiness sınırı](/Users/ayberk/dev/llm-d-router/cmd/epp/runner/research_control.go:314)

**F. BLIS kanıt eşlemesi**

| Bileşen | Fiziksel hedef ve gerekli ölçüm | Mevcut temsil | Tanımlanabilirlik ve bağımsız kontrol |
|---|---|---|---|
| Scheduler/KV | Gerçek blok kapasitesi, sınırlar, allocation/grant sonuçları | Açık durum/kararlar | Kapasite ve flags önce konfigürasyondan alınmalı; queue uyumu için serbestçe fit edilmemeli. Ayrı request/context bileşiminde karar uyumu sınanmalı |
| Batch/context | Gerçek batch şekli ve execution süresi | Şekle bağlı yaklaşık maliyet | Aynı toplam süre attention/host/expert maliyetlerinin farklı birleşimleriyle eşlenebilir; bağımsız şekiller gerekli |
| Expert dağılımı | Yerleşim, per-layer token işi ve ilgili kernel maliyeti | Harici imbalance profili | Sonradan gözlenen dağılımla explanatory uyum, bağımsız workload tahmini değildir |
| EP progression | Rank/stream bağımlılıkları ve tamamlanma yolu | Grup-step maliyetine indirgeme | Aynı E0 süresini veren modeller farklı batch dağılımında farklı E1 üretebilir |
| NIXL/ownership | Payload ile allocation, notification, admission ve release sürelerinin ayrılması | Hold/reservation/landing; bazı sınırlar birleşik | Toplam transfer gecikmesi, yanlış ownership zamanlamasını gizleyebilir |
| Shared contention | Eşzamanlı trafik, yerleşim ve servis değişimi | İsteğe bağlı P/D link arbitrajı | NIXL-only uyum EP–NIXL ortak kaynak yarışını doğrulamaz |

BLIS scheduled işi running üyeliğinden ayırıyor ve KV kararıyla maliyet hesabını ayrı yürütüyor; bu yararlı bir mekanik temel. [Engine yolları](/Users/ayberk/dev/blis-vllm/compat/engine/engine.go:699), [pozitif işin fiyatlanması](/Users/ayberk/dev/blis-vllm/compat/engine/engine.go:920).

Ancak physical calibration için dört ayrı kanıt korunmalı:

**Mekanik doğrulama → fiziksel parametre ölçümü → bağımsız davranış doğrulaması → D2 intervention doğrulaması.**

Basit bir rank-aware admission ve ortak servis eğrisi aynı gözlemleri yeterince açıklıyorsa ayrıntılı BLIS gerekli olmayabilir. E0 queue/KV uyumu tek başına karar vermeye yetmez.

**G. Öncelikli kanıt edinme kapsamı**

| Öncelik | En küçük boşluk | Gereklilik ve sınır |
|---|---|---|
| **İlk karakterizasyon için temel** | Client attempt/response/terminal kaydı ve zaman semantiği | Mevcut non-streaming smoke yeterli değil. Seçilen harness’in request-level alanları ve kimlik taşıması doğrulanmalı; yoksa yalnız bu alanları tutan küçük ek gerekir |
| **İlk execution açıklaması için temel** | Aynı ilgili işin bütün EP rank’lerindeki ham profili ve batch bağı | Mevcut profiler kullanılabilir. Ayrı direct-request profilini disaggregated execution’a eşdeğer saymamak gerekir |
| **Local constraint iddiası için gerekli** | Sınırlı scheduler-decision receipt’i | Aggregate metrik yetmez. Değerlendirildi/ulaşılmadı, readiness, allocation attempt/result, bütçe ve grant ayrımı gerekir; bir blocked interval’e odaklanabilir |
| **Transfer/readiness ayrımı için gerekli** | Mevcut descriptor/log/telemetry join’i ve eksik geçiş sınırları | Önce mevcut kayıtlar kullanılmalı. Kesin receive→grant veya release gecikmesi iddiası için eksik sınır kaydı gerekir |
| **Derin MoE attribution için** | Expert sayıları, yerleşim ve kritik yol eşlemesi | İlk kernel çalışması/servis eğrisi için zorunlu değil; expert-skew açıklaması veya parametresi için gerekli |
| **Daha sonra D2 için** | Live readiness, effective epoch, binding ve dispatch zinciri | İlk P+D1 ölçümünü buna bağlamamalıyız; Real E1 iddiası bu olmadan kapalı |
| **Belirli belirsizlik çıkarsa** | İnce NIC/fabric ve ayrıntılı operation attribution | Her koşuda blanket instrumentation gerekmiyor; transport-specific açıklama yapılacaksa gerekli |

Benchmark harness’i mevcut inference-perf’i çalıştırıp sürümünü ve stage raporlarını kaydediyor. Ancak incelediğim wrapper, gereken parent/attempt ID ve client token timeline sözleşmesini tek başına doğrulamıyor. `traffic_complete` kaydı stage sonudur; request terminal kaydı değildir. [Harness](/Users/ayberk/dev/llm-d-benchmark/workload/harnesses/inference-perf-llm-d-benchmark.sh:39), [lifecycle marker](/Users/ayberk/dev/llm-d-benchmark/workload/harnesses/inference-perf-lifecycle.sh:15)

Mevcut dört-GPU scenario da render metadata’sıdır; `harness.name=inference-perf` bulunması bütün bu ölçümleri gerçekleştirdiğini göstermez. [Scenario](/Users/ayberk/dev/llm-d-benchmark/config/scenarios/research/wide-ep-blis-pd1-4gpu.yaml)

**H. Açık engeller ve sonraki karar**

**Yeni geniş bir araştırma turu gerekmiyor. Dar GPU ölçüm sözleşmesinin ilk sürümü artık yazılabilir.** Şunları içermeli:

- Client-level outcome ve kimlik sözleşmesi.
- P/D descriptor–child–rank korelasyonu.
- İlgili disaggregated iş için all-rank diagnostic execution kaydı.
- Local blocking iddiası yapılacaksa sınırlı scheduler karar kanıtı.
- Hangi sürelerin aynı clock domain’de olduğu ve hangi join’lerin henüz desteklenmediği.
- Functional smoke, performans karakterizasyonu ve nedensel attribution için ayrı sonuç sınırları.

İlk sürüm **tam expert/transport mediation**, **production E1**, **BLIS doğruluğu** veya **SLO-goodput superiority** iddiası taşımamalı. Bu iddialar için gereken ek kanıtlar yukarıda belirli; hepsini ilk GPU çalışmasının önkoşulu yapmak gereksiz kapsam yaratır.

**En küçük sonraki adım:** Bu sınırları ve eksik birkaç receipt’i açıkça belirten P+D1 ölçüm sözleşmesini hazırlamak. Mevcut smoke’un aynen yeterli olduğunu varsaymadan, gereken dar değişiklikleri daha sonra ayrı onaya sunmak.

Bu turda hiçbir dosya değiştirmedim; test, render, kurulum veya GPU çalıştırmadım. M1-002 **IN_PROGRESS**, G0 **NOT_ACCEPTED** kalıyor.
