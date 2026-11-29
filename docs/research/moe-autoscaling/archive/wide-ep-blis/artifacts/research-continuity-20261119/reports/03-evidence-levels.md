**Bu turda problem daha kesin biçimde tanımlanabiliyor: Bir isteğin yerel olarak neden ilerleyemediğini belirlemek, EP grubunun servis hızını neyin sınırladığını belirlemek ve D2’nin etkisini açıklamak üç ayrı kanıt gerektiriyor.** Mevcut aggregate metrikler bu geçişleri sağlamıyor.

Önceki raporların önemli bir sınırını da düzeltiyorum: **Başlatıcı nedeni bilmek, D2 tepkisini tahmin etmenin her durumda zorunlu koşulu değildir.** Geleceği belirleyen durum ve fiziksel bağımlılıklar yeterince temsil ediliyorsa farklı geçmişler aynı müdahale tepkisini verebilir. Buna karşılık queue ve KV yüzdesi, böyle yeterli bir durum tanımı değildir.

**A. Düzeltilmiş fiziksel problem**

İncelememiz şu soruyu çözmeli:

> Yararlı decode ilerlemesindeki kayıp, işin çalıştırılmasına izin verilmemesinden mi, çalıştırılan işin ortak EP yolunda yavaş ilerlemesinden mi, yoksa bu iki süreci etkileyen başka bir bağımlılıktan mı kaynaklanıyor?

Her teşhiste **birim ve kapsam** belirtilmeli:

- Belirli bir request’in belirli scheduling kararında engellenmesi.
- Belirli bir batch’in fiziksel tamamlanma yolunun uzaması.
- Grubun belirli koşullarda sürdürebildiği yararlı servis.
- Sistemin SLO’ya uygun terminal sonuçları.

Bir allocation reddi ilkini açıklayabilir; diğer üçünü kendiliğinden açıklamaz.

Kanıtı dört düzeyde değerlendirmeyi öneriyorum:

| Kanıt düzeyi | Desteklediği sonuç |
|---|---|
| **Gözlenen karar** | Bu istek bu kararda şu branch nedeniyle ilerlemedi. |
| **Fiziksel açıklama** | Gözlenen operasyonlar ve bağımlılıklar gecikmeyle uyumlu. |
| **Bağlayıcı kısıt** | Tanımlanan işin ilerlemesini bu bağımlılık engelliyor; ilgili alternatifler dışlanmış. |
| **Rahatlatmanın etkisi** | Bu bağımlılık değiştirildiğinde servis veya SLO sonucu değişiyor. |

Pasif gözlem bazı yerel engelleri doğrudan belirleyebilir. Toplam kapasite veya goodput üzerindeki karşı-olgusal etki için aynı kesinlik otomatik oluşmaz.

Kaynakları tekrar kontrol ettim: vLLM `db9527a46873454610df6dbedf79a36d6bf1a7f6`, blis-vllm `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`, host `5281fc964fb6053af40ffea24ddb3307374f1943`, router `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`; mevcut yerel patch’ler korunuyor.

**B. Nedensel ayrıştırma**

Aşağıdakiler senaryo sınıfları değil; ayrı ayrı sınanması gereken mekanizmalardır.

**1. KV allocation gerçekten engelliyor mu?**

- **Fiziksel sınırlama:** İstenen bloklar, kullanılabilir bloklar ve geçerli rezervasyon/headroom koşulları altında ayrılamıyor.
- **Gözlenebilir sonuç:** `allocate_slots()` başarısız oluyor; waiting scan durabiliyor veya running iş için preemption süreci devreye girebiliyor.
- **En güçlü rakip açıklama:** Yavaş execution blokları uzun süre tutmuştur; KV baskısı sonradan oluşmuştur. Başka bir scheduler sınırı da aynı anda bağlayıcı olabilir.
- **Asgari ayırıcı kanıt:** Aynı request ve karar için allocation girdileri, gerçek kullanılabilir blok/rezervasyon durumu, başarısız branch ve bunu izleyen grant sonucu.
- **Desteklediği sonuç:** O allocation’ın KV koşulu yüzünden reddedildiği.
- **Desteklemediği sonuç:** GPU’nun bu yüzden boş kaldığı veya ek KV’nin goodput’u artıracağı.
- **Çürüten bulgu:** İlgili isteğin ilerlemesini allocation yerine başka bir kontrol kesiyorsa o karar için KV teşhisi yanlıştır.

Kaynakta `available_blocks = free_blocks - reserved_blocks` ve gerekli blok karşılaştırması açık. Ancak bunu gösteren branch, standart occupancy metriğinde korunmuyor. [Allocator](/Users/ayberk/dev/vllm/vllm/v1/core/kv_cache_manager.py:565), [scheduler’ın başarısız allocation sonrası davranışı](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:1223)

**Kavramsal karşılaştırma:** Aynı scheduler durumunda yalnızca allocation uygunluğu değişse grant değişir miydi? Bu, karar düzeyindeki etkiyi ayırır. Fiziksel kapasiteyi artırmak batch’i de değiştireceğinden, sonraki servis etkisi ayrıca değerlendirilmelidir.

**2. Scheduler bütçesi yararlı işi sınırlıyor mu?**

- **Fiziksel sınırlama:** Çalışmaya uygun iş varken token/sequence bütçesi veya scan sırası grant’i kesiyor.
- **Rakipler:** İstek aslında remote-KV bekliyordur; running üyeliği olsa da henüz yeni iş gerektirmiyordur; sınır zaten yavaş GPU yolunu aşırı yükten koruyordur.
- **Asgari kanıt:** Request’in uygunluğu, kalan bütçe/slot, gerçek scan durma noktası ve request bazlı pozitif grant.
- **Desteklediği sonuç:** Konfigürasyonun o karardaki iş miktarını kestiği.
- **Çürüten bulgu:** Grant eksikliği bütçe tüketilmeden veya iş uygun hâle gelmeden oluşuyorsa bütçe açıklaması desteklenmez.
- **Sınır:** Daha çok grant’in daha fazla yararlı servis veya daha iyi TPOT üreteceği bilinmez.

`running` ile pozitif token grant’i ayrı kaynak yapılardır. Pozitif grant de tek başına üretilmiş ve istemciye teslim edilmiş decode tokenı değildir. [Running scan](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:630), [request bazlı grant alanı](/Users/ayberk/dev/vllm/vllm/v1/core/sched/output.py:232)

**3. Attention/context ve batch şekli execution’ı mı yavaşlatıyor?**

- **Fiziksel sınırlama:** Çalıştırılan batch’in context okumaları, kernel şekilleri veya amortizasyonu kritik yolu uzatıyor.
- **Rakipler:** Expert veya communication gecikmesi; farklı GPU çalışma frekansı; host gönderimindeki boşluklar.
- **Asgari kanıt:** Gerçek batch/context şekliyle eşlenmiş GPU execution zamanlaması ve ilgili attention operasyonlarının bağımlılık yolu.
- **Desteklediği sonuç:** Gecikmenin nerede oluştuğu; uygun karşılaştırmayla context maliyeti açıklaması.
- **Çürüten bulgu:** Gecikme attention dışında oluşuyorsa yalnızca context artışından neden çıkarılamaz.
- **Sınır:** Uzun kernel, kritik yol dışında örtüşüyorsa toplam ilerlemeyi sınırlamıyor olabilir.

Context değişimini ayıran bir karşılaştırmada KV talebi de değişir. Allocation’ın ayrıca bağlayıcı olmadığı doğrulanmadan “yalnız attention etkisi” denemez.

**4. Expert execution gerçekten kritik yolu mu uzatıyor?**

- **Fiziksel sınırlama:** Gerçek routed işin expert kernel maliyeti, gerekli combine sonucunu geciktiriyor.
- **Rakipler:** Expert token skew vardır ama maliyeti amortize oluyordur; communication veya önceki attention işi gecikiyordur.
- **Asgari kanıt:** Aynı katman/batch için gerçek expert yerleşimi, token dağılımı, expert kernel şekilleri/süreleri ve sonuçların sonraki bağımlılığa ne zaman hazır olduğu.
- **Desteklediği sonuç:** Expert hesabının gözlenen tamamlanma yolundaki rolü.
- **Çürüten bulgu:** Skew değişirken expert execution veya tamamlanma yolu değişmiyorsa skew’nun darboğaz olduğu iddiası zayıflar.
- **Sınır:** Aynı anda başka eşit derecede bağlayıcı yol varsa expert işini hızlandırmak toplam süreyi azaltmayabilir.

DeepEP HT adaptörü expert token sayılarını alıyor; bunların varlığı execution-time dengesizliğini kanıtlamıyor. [Dispatch ve expert metadata](/Users/ayberk/dev/vllm/vllm/model_executor/layers/fused_moe/prepare_finalize/deepep_ht.py:125)

**5. Uzun collective gerçek transport sınırı mı, geç gelen peer mi?**

- **Fiziksel sınırlama:** Veri hareketi, host gönderimi veya bir peer’in öncül işi collective’in gerekli sonucunu geciktiriyor.
- **Asgari kanıt:** İlgili rank’lerin operasyon girişleri, önceki compute/stream bağımlılıkları, payload ve completion ilişkisi.
- **Rakipleri ayırma:** Bir rank’in erken başlatıp uzun beklemesi, başka rank’in geç hazır olmasından kaynaklanabilir. Tek rank’in collective süresi bunu ayıramaz.
- **Çürüten bulgu:** Gecikmenin öncül compute/host yolunda oluştuğu görülürse salt transport darboğazı açıklaması desteklenmez.
- **Sınır:** Tam timeline gecikmenin yerini gösterebilir; kaynak paylaşımı nedeniyle hızlandırmanın sonucunu her zaman belirleyemez.

Kavramsal olarak aynı iletişim girdileri bütün peer’lerde hazırken yapılan dar bir karşılaştırma, geç varış etkisini ayırmaya yardımcı olabilir. Fakat farklı shared-resource yükünde yapılırsa yeni bir karışıklık oluşur. Burada bir yürütme planı önermiyorum.

**6. Remote KV gecikmesinin hangi parçası bağlayıcı?**

Ayrılması gereken zincir:

```text
D allocation
→ handshake / READ başlangıcı
→ worker’ın transfer DONE gözlemi
→ scheduler’ın finished_recving tüketimi
→ uygunluk kontrolü
→ pozitif iş
```

P tarafındaki notification tüketimi ve blok bırakma ayrıca izlenmeli.

- **Asgari kanıt:** Aynı request/transfer kimlikleriyle bu sınırların kayıtları.
- **Rakipler:** Payload yavaşlığı, polling gecikmesi, worker çıktısının geç işlenmesi veya scheduler bütçesi.
- **Çürüten bulgu:** READ hızlı bitiyor fakat scheduler’a geç ulaşıyorsa payload süresi bütün gecikmenin açıklaması olamaz.
- **Sınır:** Request-level zincir yoksa aggregate transfer histogramından ayrım yapılamaz.

Native kaynak bu sınırları ayrı işliyor. [Transfer DONE/telemetry](/Users/ayberk/dev/vllm/vllm/distributed/kv_transfer/kv_connector/v1/nixl/base_worker.py:3108), [scheduler receive tüketimi](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:3140)

**C. Etkileşimler ve nedensel belirsizlik**

En önemli ayrım, **bir engelin gerçekten mevcut olmasıyla onun ilk neden olması arasındaki farktır**.

Örneğin aşağıdaki üç açıklama aynı aggregate kayıtları üretebilir:

```text
KV uygunluğu azalır → admission daralır → batch/servis davranışı değişir

EP execution uzar → request ömrü uzar → KV baskısı sonradan bağlayıcı olur

Workload/context değişir → hem execution maliyeti hem KV talebi artar
```

Tek bir snapshot ilk nedeni ayıramaz. Zaman sırası da workload değişimi gibi ortak nedenleri dışlamaz.

İlişkiler tek yönlü değil:

- Yavaş decode blokların tutulma süresini uzatabilir, fakat yeni KV oluşum hızını azaltabilir. Net occupancy yönü koşulludur.
- Admission açılması batch’i büyütüp throughput’u iyileştirebilir; adım süresini ve TPOT’u da artırabilir.
- Düşük yerel request sayısı, düşük expert işi anlamına gelmez.
- Boş yerel rank, grup çalışırken dummy yoldan katılabilir. Bunun fiziksel işi ve peer tokenları ayrı değerlendirilmelidir. [DP busy loop](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:2276), [dummy forward](/Users/ayberk/dev/vllm/vllm/v1/worker/gpu_worker.py:1376)
- Request sayısının round-robin eşitlenmesi context veya expert maliyetini eşitlemez. [Kabul edilmiş picker](/Users/ayberk/dev/llm-d-router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/rank_picker.go:153)

Ayrıca gerçek DP yürütmesini “her rank aynı anda karar verir, grup süresi her zaman rank sürelerinin maksimumudur” şeklinde tam bir fiziksel yasa olarak kullanmamalıyız. Native sistem yerel engine döngüleri, collective bağımlılıkları ve aralıklı global unfinished-work senkronizasyonu içeriyor. [Global DP kontrolü](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:2356)

Mevcut smoke adayında graph kaynaklı DP padding açıklaması kapsam dışındadır. Aday graph modunu `NONE` seçiyor; native padding koşulu graph/microbatching yoluna bağlı. Bu, kernel içi her türlü padding’in yokluğu anlamına gelmez. [Aday argümanları](/Users/ayberk/dev/llm-d/.github/scripts/e2e/research-1525-ep2-smoke.py:143), [native koşul](/Users/ayberk/dev/vllm/vllm/v1/worker/dp_utils.py:172)

**D. Uygulamaya dayalı gözlemlenebilirlik**

| Gerekli bilgi | Kapsam | Mevcut durum |
|---|---|---|
| Waiting/deferred/running, KV oranı | DP engine/rank | Standart istatistikte mevcut; karar nedenlerini korumuyor |
| Request bazlı pozitif token grant | Request/karar | `SchedulerOutput.num_scheduled_tokens` içinde; standart gauge’dan çıkarılamaz |
| Allocation girdisi, rezervasyon ve reddeden branch | Request/allocation | İçeride mevcut; eksiksiz yapılandırılmış dışa aktarım doğrulanmadı |
| Gerçek expert hedefleri ve token sayıları | Katman/expert/EP rank | HT yolunda içeride mevcut; hazır araştırma collector’ı doğrulanmadı |
| Compute–dispatch–expert–combine bağımlılıkları | GPU/stream/katman | Profiling ile araştırılabilir; mevcut receipt’lerle tam join doğrulanmadı |
| READ completion ve scheduler receive geçişi | Transfer/request/engine | Ayrı kod yollarında mevcut; tek bütünlüklü request timeline’ı standart NIXL metriği sağlamıyor |
| Client tokenları ve geçerli terminal sonuç | Parent request | Goodput için gerekli; internal grant/completion ile ayrıca ilişkilendirilmeli |

`capacity`, source’da non-deferred waiting popülasyonudur. KV allocation reddi gibi yorumlanamaz. [Popülasyon üretimi](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:2887), [Prometheus’a aktarım](/Users/ayberk/dev/vllm/vllm/v1/metrics/loggers.py:1033)

Bir diğer kritik sınır: native `iteration elapsed`, GPU kernel süresi değildir. Normal yolda non-blocking execution gönderiminden sonra, batch-queue yolunda ise daha önce gönderilmiş işin future beklemesi çevresinde ölçülüyor. Expert/communication ayrıştırması için kullanılamaz. [Execution gönderimi](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:631), [future beklemesi](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:738), [CPU timer](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:590)

En küçük gözlemsel boşluk, daha fazla aggregate metric eklemek değil: **aynı request/batch’e ait karar, sahiplik ve fiziksel execution kayıtlarını güvenilir biçimde birleştirebilmek.** Farklı rank’lerin timestamp’leri ortak bir zaman ilişkisi kurulmadan doğrudan karşılaştırılmamalı. Aynı numeric step veya transfer ID de tek başına join anahtarı değildir.

**E. D2’nin nedensel tepkisi**

D2 admission’ının doğrudan değiştirdiği şey, yeni capture/binding’lerin ulaşabildiği hedeflerdir. Sonrasında:

```text
yeni hedef seçimi
→ D1/D2’ye farklı iş akışı
→ farklı admission, transfer ve batch şekilleri
→ farklı execution ve completion
→ farklı SLO sonuçları
```

Önceden seçilmiş request sonucu korunuyor; D1’in mevcut KV’si taşınmıyor. [Sealed binding yolu](/Users/ayberk/dev/llm-d-router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/request.go:405)

| Mevcut sınırlama | D2’nin olası rahatlatma yolu | Değişmeden kalabilen veya kötüleşebilen bölüm |
|---|---|---|
| Yerel KV/admission | Yeni işler ayrı scheduler ve blok havuzuna gider | Eski D1 işleri ve tek-request sığma problemi |
| Expert hesabı | Yeni işler ayrı expert kopyalarında işlenir | Aynı skew oranı; küçük batch verimsizliği |
| EP communication | Grup başına iş/traffic azalabilir | Paylaşılan fabric/NIC contention’ı |
| Remote KV | Ek destination kapasitesi oluşur | P servisi, source hold tüketimi ve ortak transfer yolu |
| Attention/batch maliyeti | Grup başına eşzamanlı context şekli değişir | Eski context maliyeti; daha kötü amortizasyon |

**D2, KV teşhisini izole eden bir müdahale değildir.** Aynı anda binding dağılımını, batch’i, expert işini ve transfer trafiğini değiştirir. E1’de goodput artması toplam müdahale etkisini destekleyebilir; artışı yalnız KV veya yalnız expert rahatlamasına atfetmek için mediator zinciri gerekir.

Dört sonuç korunmalı:

- Baskı değişimi.
- Servis davranışı değişimi.
- Latency değişimi.
- SLO-goodput değişimi.

Bunlar zorunlu bir iyileşme sırası da değildir. **Goodput artarken toplam canlı request veya KV miktarı artabilir:** Sistem daha fazla yararlı işi kabul ediyor olabilir. Tersine, queue azalırken upstream daha az iş üretiyor veya daha fazla hata oluşuyor olabilir.

D2’nin downstream bir kısıtı rahatlatması, başlatıcı nedeni ortadan kaldırmadan da gerçek fayda sağlayabilir. Bunun anlamı, sorunun “çözüldüğü” değil; belirli bir fiziksel yolun etkisinin hafiflediğidir.

**F. BLIS temsil kontrolü**

Kaynakta önemli bir ayrım gerçekten korunuyor:

- `scheduleBatch()` KV ve scheduler sınırlarını kullanarak batch oluşturuyor.
- `executeBatchStep()` yalnız pozitif grant alan request’leri maliyet hesabına geçiriyor.
- Running üyeleri sıfır grant ile KV tutmaya devam edebiliyor. [Batch oluşturma](/Users/ayberk/dev/blis-vllm/compat/engine/engine.go:699), [execution fiyatlaması](/Users/ayberk/dev/blis-vllm/compat/engine/engine.go:920)

Bu nedenle BLIS, **allocation’ın batch’i kestiği durumla yavaş execution’ın zaman içinde blok tutulmasını uzattığı durumu prensipte farklı süreçler olarak üretebilir.** Bu turda bunu yeni testle göstermedim; bu bir kaynak-temsil sonucu.

Sınırlar:

| Bağımlılık | BLIS’in mevcut temsili | Nedensel ayrım sınırı |
|---|---|---|
| Allocation/admission | Açık durum ve karar | Snapshot popülasyonu tek başına reddin tarihini/nedenini vermez |
| Ortak EP ilerleme | Rank batch’leri ve grup süresi | Fiziksel stream/collective yolunu yaklaşık maliyete indirger |
| Expert skew | Haricen verilen routing profili | Gerçek Qwen gating’ini üretmez |
| Compute ve communication | Latency-kernel bileşenleri | Birleşik effective cost aynı E0’ı birden fazla açıklamayla eşleyebilir |
| P/D transfer | Hold, reservation, landing ve isteğe bağlı link paylaşımı | Gerçek notification/polling/publication ayrımı tam eşdeğer değil |

[Native observation sınırı](/Users/ayberk/dev/blis-vllm/compat/engine/engine_metrics.go:142), [DPGroup fiyatlaması](/Users/ayberk/dev/blis-vllm/compat/contract/dpgroup.go:176), [routing profili](/Users/ayberk/dev/blis-vllm/compat/kernelmodel/routing.go:24).

Özellikle iki farklı fiziksel açıklama E0’da aynı toplam adım süresini verebilir. D2 sonrası batch ve paylaşım değişince farklı sonuç üretmeleri mümkündür. Bu nedenle **E0 toplam süresine iyi uyum, D2 counterfactual’ının tanımlanmış olduğunu göstermez.**

Ayrıntılı simulator ancak sonucu değiştiren bağımlılıkları koruyorsa yardımcı olur. Rank-local admission, ortak servis eğrisi ve ownership gecikmesini içeren daha basit bir model aynı ayrımı yapabilir. Şu anda BLIS’in gerekli olduğuna dair fiziksel kanıt yok.

Retrospektif expert/profiling girdileri açıklayıcı analizde kullanılabilir. Bunlarla sağlanan uyum daha sonra prospective tahmin başarısı diye sunulmamalı; fakat bu aşamada pahalı oldukları için göz ardı da edilmemeli.

**G. Problem tanımının geldiği nokta**

**Kaynakla yerleşmiş olanlar:** Yerel KV/scheduler sahipliği; grant–running ayrımı; ortak EP bağımlılıkları; remote allocation–receive–scheduling ayrımı; eski binding’in korunması.

**Mevcut ampirik kanıt:** Bounded CPU mekanikleri ve küçük-model Kaggle NIXL işlevi. Bunlar hedef Qwen EP2 sisteminde hangi fiziksel kısıtın baskın olduğunu göstermiyor. [Kaggle kanıt kapsamı](/Users/ayberk/dev/llm-d/docs/research/wide-ep-blis/EVIDENCE.md:962)

**Hipotez olarak kalanlar:** Execution→KV geri beslemesinin büyüklüğü, expert skew’nun kritik yol etkisi, iletişim paylaşımının D2 kazancını azaltması ve batch bölünmesinin toplam etkisi.

**Şu an ayrılamayanlar:** Aggregate queue/KV/TPOT kayıtlarından allocation-önce, execution-önce ve ortak-workload-nedeni açıklamaları; yalnız collective süresinden transport ile geç-peer açıklaması.

**Hazırlık değerlendirmem koşullu olarak olumlu:** Problem, bu rakip açıklamaları ayırmayı amaçlayan **dar bir fiziksel ölçüm sözleşmesinin taslağına geçebilecek kadar tanımlı**. Henüz tek neden seçmek, BLIS kalibrasyon parametrelerini belirlemek veya tam D2 tahmin deneyini dondurmak için yeterli değil.

Kapanması gereken en küçük boşluk: **kararı engellenen iş ile ortak EP yolunda geciken işi aynı request/batch zincirinde ayırabilecek kanıtın tanımı ve erişilebilirliği.** Bu tur bunu uygulama iznine dönüştürmüyor.

**H. Kalan kritik sorular**

1. **İlk açıklamak istediğimiz etki yerel grant kaybı mı, ortak EP ilerlemesinin yavaşlaması mı?** İkisini aynı anda kök neden olarak seçmek, gerekli kanıt sınırını belirsizleştiriyor.
2. **KV ve execution birlikte bağlayıcıysa tek tek rahatlatmanın faydasız kalmasını nasıl yorumlayacağız?** Bu sonuç “ikisi de önemsiz” demek değildir; ortak bağımlılık hedefini değiştirir.
3. **Collective’in içsel taşıma maliyetiyle geç-peer maliyetini ayıran kanıtı elde edebilir miyiz?** Elde edemiyorsak açıklamayı “communication” yerine daha geniş EP tamamlanma bağımlılığı düzeyinde tutmalıyız.
4. **Routing kaynaklı iş asimetrisini kapasite kaybının parçası mı, ayrı bir neden mi sayacağız?** Cevap, D2 faydasını “ek fiziksel kaynak” veya “işin farklı dağıtılması” olarak yorumlamamızı değiştirir.
5. **D2’nin toplam etkisini açıklamak için ne kadar mekanizma ayrımı gerekli?** Aynı müdahale tepkisini veren ayrıntıları birleştirmek kabul edilebilir; farklı tepki verenleri tek effective cost’a indirgemek araştırma sorusunu kaybettirebilir.

Hiçbir dosyayı değiştirmedim; test veya deney çalıştırmadım. M1-002 **IN_PROGRESS**, G0 **NOT_ACCEPTED** kalıyor.
