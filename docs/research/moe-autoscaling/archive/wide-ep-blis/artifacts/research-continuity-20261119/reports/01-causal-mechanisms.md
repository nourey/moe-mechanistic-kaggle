**Temel problem, D1’de gözlenen baskının hangi fiziksel bağımlılıktan doğduğunu ve D2’ye yeni istek kabul ettirmenin bu bağımlılığı değiştirip değiştirmeyeceğini belirlemek.** Aynı queue veya KV yüzdesi, D2’nin faydalı olacağı ve olmayacağı durumlarda görülebilir.

Kaynak incelemesi, özellikle bir varsayımımızı daraltıyor: DP2/EP2 grubunu iki bağımsız decode sunucusu olarak düşünemeyiz. İstek sahipliği ve KV rank-local; expert hesabı ve ilerleme ise grup içinde bağlıdır. BLIS’in ek değeri varsa, bu bağlantıların gelecekteki servis davranışını basit modellerden daha iyi açıklamasında olmalıdır.

**A. Düzeltilmiş problem tanımı**

Araştırma sorusunu şöyle formüle etmeyi öneriyorum:

> Sabit model, yerleşim, routing ve SLO koşullarında; D1’in gözlenebilir geçmişinden hangi durumlarda ek bir resident EP2 decode grubuna yeni binding açılmasının SLO-goodput’u artıracağı ayırt edilebilir?

Hedef:

\[
\Delta G(H)=G(E1,H)-G(E0,H)
\]

Burada \(H\), müdahaleden sonraki değerlendirme ufkudur. Her iki durumda P, D1 ve D2 resident kalır; değişen unsur yeni decode binding’lerinin D2’ye erişebilmesidir.

Bu tanımın önemli sonuçları var:

- D2, D1’in mevcut isteklerini veya KV’sini devralmaz.
- Etki yeni binding dağılımı üzerinden başlar; D1’in mevcut işlerinin boşalması zaman alır.
- Aynı başlangıç durumu kısa ve uzun ufukta farklı \(\Delta G\) üretebilir.
- Ek compute kapasitesi, aynı oranda ek **SLO-compliant** kapasite anlamına gelmez.
- Resident D2 müdahalesi cold-start, GPU satın alma veya güvenli scale-down sorularını cevaplamaz.

Bu turda fiziksel EP2 kapasite ilişkilerine dair yeni ampirik kanıt bulunmuyor. Mevcut CPU doğrulamaları mekanikleri; Kaggle kaydı küçük-model NIXL işlevini destekliyor. Hedef Qwen EP2 performansının nedensel açıklaması henüz hipotez düzeyinde. [Mevcut kanıt sınırı](/Users/ayberk/dev/llm-d/docs/research/wide-ep-blis/EVIDENCE.md:962)

**B. Mimari ve yürütme semantiği**

İncelediğim temel kaynak kimlikleri:

| Bileşen | Kaynak |
|---|---|
| Gerçek vLLM | `db9527a46873454610df6dbedf79a36d6bf1a7f6`, v0.31.0 |
| Hedef DeepEP | `d4f41e4e93602a15e95f55f6ee8df8f1aaa0e4bb`, legacy Buffer yolu |
| Yerel BLIS engine kütüphanesi | `99d3fd73d0814bfcb54ff263d7f79accbaccba2e` ve mevcut yerel patch |
| BLIS host | `5281fc964fb6053af40ffea24ddb3307374f1943` ve mevcut yerel patch |
| Latency kernel | v0.4.0, `726f64b8327fcdff932c51cd84053b13141ed997` |
| Router | `3ee50d490cd99a5c7c1046b2171f4602e4c133b2` ve mevcut yerel patch |

BLIS modülünün native sürüm kimliği 0.32.0; araştırmanın 0.31 yolu ayrı compatibility constructor’ından geçiyor. Bunlar birbirine eşit kabul edilmemeli. [Sürüm kimliği](/Users/ayberk/dev/blis-vllm/provenance.go:25), [compatibility factory](/Users/ayberk/dev/inference-sim/cmd/engine_build.go:782)

**İstek rank’i ile expert rank’i farklı sorumlulukları anlatıyor.**

- Her DP EngineCore kendi scheduler’ına, request popülasyonuna ve KV yöneticisine sahip.
- TP1/PP1/DP2 ve expert parallel açıkken MoE expert dünyası iki cihazı kapsıyor. `FusedMoEParallelConfig.make()` DP/TP boyutlarını birleştirip EP boyutuna dönüştürüyor.
- Qwen’in MoE katmanında her rank yerel expert kümesini tutuyor. Tokenların seçtiği expertler, tokenın isteğini sahiplenen DP rank’inde bulunmak zorunda değil.
- Dolayısıyla D0’ın isteği, D1 GPU’sunda expert hesabı yaptırabilir. D1’in kendi request kuyruğu boş olsa bile bu GPU grup işi yapabilir. [Parallel config](/Users/ayberk/dev/vllm/vllm/model_executor/layers/fused_moe/config.py:1182), [Qwen expert yerleşimi](/Users/ayberk/dev/vllm/vllm/model_executor/models/qwen3_moe.py:133)

**Dispatch/combine fiziksel bağımlılık yaratıyor.**

Pinned HT yolu `get_dispatch_layout()` ile token/expert hedeflerini çıkarıyor, `dispatch()` ile girdileri taşıyor, expert sonuçlarını `combine()` ile kaynak token düzenine döndürüyor. Hedefe ulaşan token miktarı, expert yerleşimi ve bağlantı yolu birlikte maliyeti belirliyor. [vLLM HT adaptörü](/Users/ayberk/dev/vllm/vllm/model_executor/layers/fused_moe/prepare_finalize/deepep_ht.py:104), [pinned DeepEP Buffer](https://github.com/deepseek-ai/DeepEP/blob/d4f41e4e93602a15e95f55f6ee8df8f1aaa0e4bb/deep_ep/buffers/legacy.py#L293)

**Grup ilerlemesi de bağlı.**

`DPEngineCoreProc.run_busy_loop()` uygun durumda boş rank’e dummy forward yaptırıyor. DP koordinasyonu token sayısını ve graph modunu eşliyor; graph padding etkin olduğunda küçük batch büyük rank’in token sayısına pad edilebiliyor. Her koşulda aynı padding uygulanmıyor. [DP busy loop](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:2276), [padding](/Users/ayberk/dev/vllm/vllm/v1/worker/dp_utils.py:99)

Bu nedenle:

- **DP dengesizliği:** İstek, context, KV ve scheduler işinin kaynak rank’lere dağılımı.
- **Expert dengesizliği:** Bir katmandaki routed işin expertlere ve bunları tutan cihazlara dağılımı.
- **Zaman dengesizliği:** Compute, iletişim ve beklemenin kritik yolu.

Bunlar ilişkili olabilir; birbirinin ölçüsü değildir.

D2 admission, D1’in EP dünyasını büyütmez veya expertlerini yeniden shard etmez. Ayrı bir expert kopyası ve ayrı scheduler/KV sahipleri yeni iş almaya başlar.

**C. Nedensel darboğaz haritası**

Önce dört kavramı ayırmalıyız:

| Kavram | Anlamı |
|---|---|
| Baskı | Queue, ayrılmış blok veya bekleyen transfer gibi durum |
| Darboğaz | İlerlemeyi o koşulda sınırlayan kaynak/bağımlılık |
| Efektif kapasite | Belirli workload ve SLO altında sürdürülebilen servis |
| D2 faydası | Müdahalenin karşı-olgusal goodput etkisi |

Aşağıdaki altı mekanizma bence yeterli bir ilk model oluşturuyor.

**1. Rank-local admission ve servis bütçesi**

`Arrival/binding dağılımı → yerel scheduler popülasyonu → token/sequence sınırları → bekleme → TTFT/TPOT`

Bir rank’e uzun veya çok sayıda istek bağlanması, diğer rank’te boş slot bulunmasına rağmen yerel admission’ı sınırlayabilir. KV yeterliyken token bütçesi, aktif sequence sınırı veya queue sırası da bekleme yaratabilir.

D2 doğrudan yeni admission alanları sağlar. D1’in mevcut binding’lerini taşımaz; rahatlama dolaylı ve gecikmelidir. Eğer sınır başka bir ortak kaynaksa ek scheduler kuyruğu fayda sağlamayabilir.

**Ayırt edici kanıt:** Bekleyen uygun iş, gerçekleşen token grant’leri ve hangi admission sınırına çarpıldığı. Yalnızca queue uzunluğu neden göstermez.

Özellikle v0.31 `capacity` sayacı **non-deferred waiting** anlamına geliyor; “KV yetersizliğinden bekliyor” anlamına gelmiyor. [Scheduler scan](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:875), [istatistik üretimi](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:2887)

**2. KV allocation ve preemption**

`Uzun canlı context / eşzamanlı istek / receive rezervasyonu → kullanılabilir blok azalması → allocation reddi veya preemption → bekleme/yeniden iş → SLO kaybı`

Buradaki kritik kaynak ayrılabilir KV bloklarıdır. Yüksek occupancy tek başına allocation baskısı kanıtlamaz. Scheduler mevcut batch’i problemsiz sürdürüyor olabilir.

Kaynakta allocation mevcut boş blokları, rezervasyonları ve gerektiğinde watermark’ı kontrol ediyor. Preemption ise blokları bırakıp hesaplanmış ilerlemeyi sıfırlayabiliyor. [Allocation](/Users/ayberk/dev/vllm/vllm/v1/core/kv_cache_manager.py:519), [preemption](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:1538)

D2 yeni isteklere ayrı KV kapasitesi sağlar. Tek isteğin bir rank’e sığmamasını veya D1’e zaten bağlı context’i çözmez.

Burada “fragmentation”ı genel açıklama olarak kullanmamalıyız. İncelenen blok allocator’ı için önce blok yuvarlama, referanslar, rezervasyon ve tahsis uygunluğu ayrıştırılmalı.

**Çürüten gözlem:** Occupancy yükselirken allocation/preemption baskısı ve servis davranışı değişmiyorsa occupancy→kapasite kaybı açıklaması desteklenmez.

**3. Context maliyeti ve batch verimliliği**

`Aktif context/batch şekli → attention okumaları, weight amortizasyonu ve kernel şekli → adım süresi → token servisi → TPOT`

Bu mekanizma allocation’dan farklıdır. Az sayıda uzun-context istek düşük occupancy altında pahalı attention üretebilir. Büyük batch throughput’u artırırken adım süresini ve TPOT’u kötüleştirebilir.

D2 işi böler; context başına maliyeti kaldırmaz. Daha küçük batch’ler gecikmeyi azaltabilir, fakat GPU başına verimliliği düşürebilir. Bu yüzden iki grup toplamda iki kat kullanışlı kapasite sağlamayabilir.

**Ayırt edici kanıt:** Aynı context dağılımında batch şekli–adım süresi–yararlı token servisi ilişkisi. GPU utilization yüzdesi tek başına yeterli değildir.

**4. Expert işinin kritik yolda yoğunlaşması**

`Token içeriği/routing + expert yerleşimi → bazı expert/rank’lerde fazla veya pahalı iş → combine öncesi gecikme → grup ilerlemesinin yavaşlaması`

“Hot expert” ancak ek maliyeti kritik yolu uzatıyorsa darboğazdır. Fazla tokenın tek expertte toplanması bazen daha iyi GEMM amortizasyonuyla kısmen dengelenebilir; token sayısı ile execution time aynı ölçü değildir.

D2 expertlerin ek kopyalarını sunarak grup başına işi azaltabilir. Aynı routing oranları D2’de de sıcak expert yaratabilir. D2’nin bu dengesizliği ortadan kaldıracağını varsayamayız.

**Ayırt edici kanıt:** Katman bazlı expert işi, gerçek yerleşim ve expert/dispatch/combine süreleri. Benzer queue boyutları farklı expert işini dışlamaz.

**Çürüten gözlem:** Expert token skew değiştiği hâlde kritik yol veya SLO kapasitesi değişmiyorsa, skew o rejimde faydalı scaling açıklaması değildir.

**5. Dispatch/combine, senkronizasyon ve padding**

`Yerleşim / iletişim hacmi / rank gecikmesi / graph modu → taşıma ve bekleme → grup adım süresi → TPOT`

Dengeli expert token sayıları iletişim darboğazını dışlamaz. Kaynak–hedef dağılımı, linkler ve rank’in collective’e ne zaman ulaştığı önemlidir.

D2 grup başına trafiği azaltabilir. Ortak NIC veya fabric üzerinde ek eşzamanlı trafik de yaratabilir. Yeni grup bağımsız bir EP dünyasıdır; mevcut grubun yavaş bağlantısını iyileştirmez.

**Ayırt edici kanıt:** Token hacmi sabitken iletişim/bekleme payının değişmesi. Bir rank’te uzun collective süresi, o rank’in ağı mı yoksa geciken peer’i mi beklediğini tek başına söylemez.

**6. Prefill–transfer–decode bağlılığı**

`P servis süresi / destination allocation / NIXL gecikmesi → source hold + destination rezervasyonu → decode readiness/admission gecikmesi → TTFT ve dolaylı KV baskısı`

Pinned scheduler remote KV için allocation yapıp isteği deferred durumda tutabiliyor. Worker receive tamamlanması, scheduler’ın bunu işlemesi ve pozitif token işi vermesi ayrı geçişler. [Remote allocation](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:1259), [receive sonrası geçiş](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:3052)

D2 destination allocation baskısını azaltabilir; P’nin hesaplama kapasitesini artırmaz. Ortak transfer bağlantısı sınırlıysa ek D2 trafiği faydayı azaltabilir. Transfer hızlanırsa P hold’larının erken bırakılması P kapasitesini **dolaylı** iyileştirebilir.

**Rakip açıklama:** “D kuyruğu büyüyor” görünümü, D compute yetersizliğinden değil remote KV beklemesinden kaynaklanabilir.

Bu ilişkiler zaman içinde birbirini besler. Örneğin yavaş expert adımı, request’lerin KV’yi daha uzun tutmasına yol açabilir. Böyle bir durumda yüksek KV, ilk nedenin downstream belirtisidir.

**D. Gözlem ve instrumentation değerlendirmesi**

Öncelik aşağıdaki ayrımları yapabilmek olmalı; tek bir birleşik “pressure score” seçmek için erken.

| Gözlem | Sınıf, birim ve kapsam | Kaynak durumu ve sınırı |
|---|---|---|
| Offered work | **1:** work-token/s, giriş/pool | #1610’da mevcut. Router sayımı ve uzunluk tahminine bağlı; gelecekteki gerçek output uzunluğu bilinmez. |
| Waiting/deferred/running | **1:** request, engine/rank | vLLM’de mevcut. Neden teşhisinin tamamını vermez. Running ile o adımda pozitif token alan popülasyon ayrı. |
| KV kullanım ve preemption | **1:** kullanım oranı; olay sayısı/rank | Mevcut. Occupancy fiziksel HBM utilization değildir; allocation baskısını tek başına kanıtlamaz. |
| Yararlı token servisi, batch ve context | **1/2:** token/s, request/token/adım | Generation counter ve iteration bilgileri var. Context dağılımı ve scheduler grant’leri standart aggregate gauge’dan tam çıkmaz. |
| Expert hedefleri ve execution zamanları | **2:** token/expert/katman; µs/kernel | DeepEP içinde sayılar var; hedef EPLB-off modunda hazır, ucuz bir online exporter doğrulamadım. |
| Dispatch/combine ve rank bekleme | **2:** süre, byte, grup/rank | Profiler ile incelenebilir. Standart queue/GPU yüzdesinden türetilemez. |
| NIXL transfer | **1/2:** byte, transfer, saniye, hata/engine | Mevcut histogram/counter’lar var. Request-level ownership join’i ayrıca gerekir. |
| Terminal ve token zamanları, admission epoch | **3:** request, zaman ve kimlik | Gerçek goodput ve müdahale etkisi için gerekli; post-intervention kayıtlar predictor girdisi olamaz. |

Doğruladığım metric adları arasında:

- `vllm:num_requests_waiting_by_reason`
- `vllm:num_requests_running`
- `vllm:kv_cache_usage_perc`
- `vllm:num_preemptions`
- `vllm:iteration_tokens_total`
- `vllm:nixl_xfer_time_seconds`
- `vllm:nixl_bytes_transferred`
- `vllm:nixl_num_failed_transfers`

`kv_cache_usage_perc` kaynağında değer 0–1 oranıdır. NIXL byte metriği histogramdır; byte toplamı için `_sum`, başarılı kayıt sayısı için `_count` semantiği korunmalıdır. [Scheduler metrikleri](/Users/ayberk/dev/vllm/vllm/v1/metrics/loggers.py:509), [NIXL metrikleri](/Users/ayberk/dev/vllm/vllm/distributed/kv_transfer/kv_connector/v1/nixl/stats.py:178)

Üç önemli gözlem sınırı var:

- **Aggregation:** Aynı iki rank için `sum=2×mean`; eşik kalibre edildiğinde ayrı bilgi sağlamazlar. `max` sıcak rank’i korur, ama baskının nedenini kaybeder. KV yüzdeleri veya rank p95 değerleri toplanamaz.
- **Freshness:** Engine üretimi, frontend yayını, scrape ve rate penceresi farklı gecikmeler ekler. Eşzamanlı scrape, eşzamanlı fiziksel snapshot garantisi değildir. #1610’un bir dakikalık sinyali kısa transient’leri yumuşatır.
- **Overhead:** Iteration elapsed değeri `time.monotonic()` ile ölçülen CPU kapsamıdır; CUDA kernel süresi değildir. Per-expert tensor’ı CPU’ya taşımak synchronization yaratabilir. NVTX/profiler ve ayrıntılı loglar calibration içindir; etkileri ölçülmeden online sinyal sayılmamalı. [Iteration timer](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:588), [observability seçenekleri](/Users/ayberk/dev/vllm/vllm/config/observability.py:71)

EPLB’nin load-recording ve balancedness mekanizmaları var. Fakat hedef konfigürasyon EPLB-off iken bunları açmak yalnızca ölçüm eklemek olmayabilir; expert yerleşimini değiştirebilir. Önce mevcut çalışma yolundan hangi gözlemin davranışı değiştirmeden çıkarılabildiği belirlenmeli.

**E. BLIS mekanizma boşlukları**

Mevcut BLIS’i basit queue simülatörü olarak nitelemek yanlış olur. Ancak temsil kapsamı ile fiziksel doğruluk ayrı.

| Mekanizma | Mevcut temsil | Kritik sınır |
|---|---|---|
| Rank-local scheduler/KV | Açıkça modelleniyor | Compatibility semantiğinin hedef fiziksel rejimde yeterliliği ayrıca doğrulanmalı |
| DP lockstep/dummy | `DPGroup` içinde açık | Gerçek katman içi iletişim/beklemenin zamanlaması yaklaşık |
| Graph padding | Grup batch şekillerinden modelleniyor | Her backend/mod için doğru maliyet kalibrasyonu gerekli |
| Context ve batch maliyeti | Latency kernelde attention, compute ve memory terimleri | Gerçek GPU davranışının sadeleştirmesi; host `NoOverlap` tahminini kullanıyor |
| Expert imbalance | Verilen routing profilleriyle yaklaşık | Promptlardan gerçek model gating’i üretilmiyor |
| DeepEP | Backend/width’e bağlı floor+rate modeli; uygun veri yoksa bildirilen generic fallback | Hedefte hangi katsayının seçildiği ve yeterliliği doğrulanmadan calibrated sayılamaz |
| P/D ownership ve transfer | Hold, reservation, landing; isteğe bağlı link contention | Fiziksel notification/scheduler geçişleri ve ortak EP–NIXL kaynak yarışı tam eşdeğer değil |

Kaynaklar: [DPGroup](/Users/ayberk/dev/blis-vllm/compat/contract/dpgroup.go:176), [padding/pricing](/Users/ayberk/dev/blis-vllm/compat/kernelmodel/dp_lockstep.go:72), [routing profili](/Users/ayberk/dev/blis-vllm/compat/kernelmodel/routing.go:24), [DeepEP maliyet modeli](https://github.com/inference-sim/blis-latency-kernel/blob/726f64b8327fcdff932c51cd84053b13141ed997/deepep.go#L60), [paylaşılan P/D link modeli](/Users/ayberk/dev/inference-sim/sim/cluster/pd_links.go:12).

İki özel boşluk araştırma açısından önemli:

1. **Expert profili öngörü mü, açıklayıcı girdi mi?** Tutulan GPU sonucundan expert skew ölçüp aynı sonucu tahmin etmek için BLIS’e verirsek fiziksel maliyeti açıklayabiliriz; prospective scaling tahminini doğrulamış olmayız. Profil C’den öğrenilebilir veya karar öncesi ölçülebilir olmalı.
2. **Asimetrik batch’lerin ortak expert işi:** Adaptör batch’leri grup padding’i için birlikte görüyor, ardından rank başına fiyatlıyor. Kernelde DP expert işi için DP katsayısı kullanılıyor. Özellikle eşit olmayan eager batch’lerde gerçek ortak token dağılımının maliyetini ne kadar doğru yakaladığı bağımsız bir doğrulama sorusu. Bu inceleme bunu bir üretim hatası olarak kanıtlamıyor. [Kernelde DP/expert yaklaşımı](https://github.com/inference-sim/blis-latency-kernel/blob/726f64b8327fcdff932c51cd84053b13141ed997/step.go#L475)

Ayrıca BLIS’in P-release ve D-landing’i aynı modeled completion olayına bağladığı yerde gerçek worker notification ve scheduler tüketimi ayrı olabilir. Bu fark KV bekleme döngüsü baskınsa önem kazanabilir. [Simülatör completion olayı](/Users/ayberk/dev/inference-sim/sim/cluster/pd_events.go:328)

Dolayısıyla dört iddia bağımsız kalmalı:

**Mekanizma temsili → kalibrasyon → bağımsız tahmin → karar değeri.**

Birindeki başarı sonrakini sağlamaz.

**F. Karşı örnekler ve başarısızlık koşulları**

Aşağıdaki durumlar hedef sistemde ölçülmüş sonuçlar değildir. Sınıflandırma, incelenen mekanizmalardan çıkan koşullu beklentiyi gösteriyor.

| Durum | Değerlendirme |
|---|---|
| Aynı toplam work, farklı DP dağılımı | Yerel KV/attention/scheduler ve padding nedeniyle farklı sonuç mekanik olarak beklenebilir; etki büyüklüğü doğrulanmadı |
| Benzer queue, farklı expert routing | Mümkün; queue sayıları expert kritik yolunu tanımlamaz |
| Hot expert, değişmeyen grup süresi | Mümkün; hot expert kritik yol değilse veya kernel amortizasyonu dengeliyorsa |
| Yüksek KV, allocation/preemption yok | Uygulamayla uyumlu; occupancy’nin tek başına kapasite kaybı olmadığını gösterir |
| Düşük KV, kötü decode | Küçük batch, iletişim, host veya expert maliyetiyle uyumlu |
| Dengeli expert sayısı, yavaş adım | İletişim/straggler veya farklı kernel maliyetiyle uyumlu |
| Rank dengesizliği, SLO kaybı yok | Headroom veya aynı padding/servis rejimi içinde mümkün |
| D2 sonrası queue azalıyor, goodput artmıyor | Zaten SLO içinde olma, gecikmiş binding rahatlaması veya başka darboğazla uyumlu |
| D2 sonrası performans kötüleşiyor | Küçük batch verimsizliği veya ortak NIC/fabric yarışı nedeniyle makul; hedefte doğrulanmadı |
| “DP kuyruğu boşsa o GPU expert işi yapmaz” | Seçilen DP2/EP2 mimarisiyle uyumsuz |
| “D2 açılması D1’in mevcut KV’sini boşaltır” | Kabul edilmiş yeni-binding müdahalesiyle uyumsuz |

Ek bir karşı açıklama da routing’dir: D1’deki asimetri kötü binding politikasından doğuyorsa daha iyi dağıtım, yeni GPU grubu olmadan rahatlama sağlayabilir. Bu, D2’nin faydasını sıfırlamaz; görülen kazancın nedenini değiştirir.

**G. Önerilen bilimsel problem tanımı**

En savunulabilir soru şu:

> D1’in servis durumunu açıklamak için offered work-rate’e hangi ek durum bilgisi gerekir ve bu bilgi, bağımsız bir decode grubuna yeni admission açmanın marjinal SLO-goodput etkisini tahmin etmeye yeterli midir?

D1 gözlemlerinden tek başına her zaman belirli bir \(\Delta G\) çıkarılamaz. Aynı D1 durumuna sahip iki sistemde D2 farklı bağlantıya, kaynak paylaşımına veya servis kapasitesine sahip olabilir. Gelecekteki arrivals ve output uzunlukları da farklılaşabilir.

Tahmin bu nedenle en azından şu fiziksel varsayımlara koşullu olmalı:

- D2’nin servis kapasitesi ve yerleşimi hakkında bilinen/kalibre edilmiş sınırlar.
- Routing, binding ve paylaşılmış kaynakların tanımı.
- Gelecek workload için açık bilgi veya dağılım varsayımı.
- Sabit SLO, değerlendirme ufku ve geçerli outcome gözlemi.

Lionel’in **merge edilmiş** #1610 yaklaşımı güçlü başlangıç baseline’ıdır: girişte offered work, token maliyeti ve SLO kapasite kalibrasyonu. Sabit mix ve dengeli rejimde bu yeterli olabilir. Rank-aware service-rate veya basit queue/KV modeli ikinci güçlü alternatiftir. Qwen EP2 için katsayılar yeniden belirlenmeli; mevcut NPD katsayı ve eşiği doğrudan taşınmamalı. [PR #1610](https://github.com/llm-d/llm-d-autoscaling/pull/1610)

BLIS’in olası ek değeri, **gelecek batch, KV ve transfer durumlarının birbirini nasıl değiştirdiğini** yürütmesidir. Bu bağımlılıklar ölçülen sonuçları anlamlı biçimde değiştirmiyorsa veya basit model aynı doğrulukta açıklıyorsa BLIS gerekli değildir.

Hipotez üç farklı biçimde yanlışlanabilir:

- Ek rank/expert bilgisi, work-rate’in açıklayamadığı anlamlı fark sağlamaz.
- Fark vardır, basit rank-aware model bunu yeterince açıklar.
- BLIS’in temsil ettiği mekanizma bağımsız workload’da doğru sonucu üretmez.

İlk iki sonuç bilimsel olarak değerlidir. Mevcut protokolün “eşit karar yeterliliğinde basit modeli tercih et” ilkesi korunmalı. [Preregistration karşılaştırma ilkesi](/Users/ayberk/dev/llm-d/docs/research/wide-ep-blis/PREREGISTRATION.md:240)

Maintainer geri bildirimleri de bu çerçeveye oturuyor: per-pool SLO knee kapasite tanımını koşullandırır; rank aggregation bilgi kaybını sınar; fresh standup eski seri/cache etkilerini ayırır; artan/azalan staircase aynı anlık rate’in farklı geçmiş durumlarıyla karşılaşmasını sağlar. Bunlar henüz bir benchmark protokolü seçmemizi gerektirmiyor.

**H. Bir sonraki tartışmada çözmemiz gereken sorular**

1. **İlk nedensel ayrımımız hangisi?** Rank-local admission/KV baskısı mı, ortak MoE adımının expert/iletişim kritik yolu mu? Bunların aynı ilk iddiaya yüklenmesini önermiyorum.
2. **Tahmin anında hangi bilgi gerçekten mevcut olacak?** Bilinen workload karşı-olgusu mu değerlendiriyoruz, belirsiz gelecekte çevrimiçi admission kararı mı?
3. **D2 için hangi değişmezliği varsayabiliriz?** Aynı servis eğrisi, bağımsız fabric ve yeterli headroom kabul edilebilir mi; hangi yerleşimde?
4. **Faydanın ufku ve anlamı ne?** Yeni binding’lerin rahatlamasını bekleyen hangi \(H\) ve hangi SLO-goodput tanımı sorumuzu temsil ediyor?
5. **Basit model yeterliyse araştırmayı nasıl daraltacağız?** Rank-aware bir service modelinin yeterli çıkmasını kabul edilen sonuç olarak baştan benimsemeliyiz.

Bence önce özellikle ilk iki soruyu netleştirmeliyiz. Bunlar çözülmeden expert instrumentation veya yeni BLIS kabiliyeti istemek, henüz hangi açıklamayı sınadığımızı belirlemeden araç geliştirmeye dönüyor.

Bu turda kaynak veya belge değiştirmedim; test, kurulum veya GPU çalıştırmadım. M1-002 **IN_PROGRESS**, G0 **NOT_ACCEPTED** olarak kalıyor.
