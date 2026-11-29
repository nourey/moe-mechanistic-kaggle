**Bu turun sonucu: Henüz “KV darboğazı” veya “expert darboğazı” diye tek bir açıklama seçemiyoruz. Aynı queue–KV–throughput örüntüsünü üretebilen, D2’ye farklı tepki verecek mekanizmalar var.** Bunları ayırmak için baskı ölçümlerini ilgili scheduler kararına ve GPU bağımlılık zincirine bağlamamız gerekiyor.

Önceki raporu üç noktada daraltıyorum:

- Yavaş decode’un KV occupancy’yi artırması zorunlu değil.
- Uzun collective süresi, ağın darboğaz olduğunu tek başına göstermiyor.
- Mevcut dört-GPU smoke adayında graph kaynaklı DP padding başlangıç açıklaması olamaz: aday `cudagraph_mode=NONE` kullanıyor ve DBO kapalı.

Aşağıda **kaynakla doğrulanan davranış**, **fiziksel çıkarım** ve **henüz ölçülmemiş hipotezi** ayırıyorum. Bu turda hedef EP2 sistemine ait yeni performans ölçümü yapılmadı.

**A. Fiziksel problem tam olarak nedir?**

Efektif decode kapasitesi, GPU sayısına bağlı sabit bir token/s değeri değil. Belirli bir anda şu üç koşulun birlikte gerçekleşmesine bağlı:

1. Scheduler yararlı işi çalıştırmaya uygun bulabiliyor mu?
2. Rank’lerin oluşturduğu batch, ortak EP yürütme yolunda hangi hızla ilerleyebiliyor?
3. Bu ilerleme, isteklerin SLO sınırları içinde tamamlanmasına yetiyor mu?

Burada üç farklı nedensel kavramı ayırmalıyız:

- **Başlatıcı neden:** Örneğin workload’un context dağılımının değişmesi.
- **O anda bağlayıcı kısıt:** Örneğin yeni isteğe blok ayrılamaması.
- **Rahatlatılabilir bağımlılık:** D2’ye yeni binding açmanın gerçekten değiştirebildiği bölüm.

Bunlar aynı şey olmayabilir. Uzayan expert hesabı request’leri daha uzun süre canlı tutabilir; sonradan KV allocation da engellenebilir. Bu durumda KV artık gerçek bir kısıttır, fakat ilk yavaşlamanın açıklaması değildir.

**Kapasite sınırlaması iddiası**, yalnızca bir kaynağın dolu olmasına değil, o kaynağın kısıtının gevşetilmesinin ilgili işin ilerlemesini değiştireceğine dayanmalıdır. Fiziksel bir rahatlama da ancak SLO’yu geçen ek terminal sonuçlara dönüşürse goodput faydası sağlar.

**B. Nedensel bağımlılık haritası**

Kaynak temeli önceki turla aynı:

- vLLM: `db9527a46873454610df6dbedf79a36d6bf1a7f6`
- BLIS host: `5281fc964fb6053af40ffea24ddb3307374f1943`
- blis-vllm: `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`
- Router: `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`

Yerel kabul edilmiş değişiklikler mevcut; aşağıdaki araştırma yollarını bu çalışma ağaçlarında inceledim. BLIS’in 0.31 compatibility yolu, modülün 0.32 native sürüm kimliğinden ayrı tutulmalı. [Compatibility constructor](/Users/ayberk/dev/inference-sim/cmd/engine_build.go:782)

Özet bağımlılık:

```text
Workload ve binding dağılımı
          ↓
Rank-local queue, KV sahipliği ve scheduler kararları
          ↓
Gerçek batch / context / pozitif token işi
          ↓
Attention → expert dispatch → expert hesabı → combine
          ↓
Token ilerlemesi ve request tamamlanması
          ↓
Sonraki anda queue, KV sahipliği ve batch bileşimi
```

P/D transferi bu zincire ayrıca girer:

```text
P tamamlanması → source KV hold
                         ↓
D allocation → READ → worker completion → scheduler işlemesi
                         ↓
                  decode admission
```

Bu çizimler bütün operasyonların seri yürüdüğü iddiası değildir. Asenkron pipeline ve stream örtüşmesi olabilir; nedensel inceleme gerçek bağımlılıkları izlemelidir.

Kaynakta doğrulanan önemli bağlantılar:

- Scheduler’ın `running` üyeliği, o kararda pozitif token işi almakla aynı değildir. Running scan içinde isteğin atlanabildiği yollar var. [Scheduler running scan](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:630)
- Remote-KV isteği blok sahibi olabilir ve hâlâ deferred olabilir. [Remote allocation](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:1254)
- Receive tamamlanması önce worker çıktısına, sonra scheduler’ın `finished_recving` kümesine gelir; uygun sonraki scheduling geçişi ayrıca gerçekleşir. [Completion tüketimi](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:3133)
- DeepEP HT yolu dispatch, expert sonuçları ve combine arasında event bağımlılıkları kurar. [HT uygulaması](/Users/ayberk/dev/vllm/vllm/model_executor/layers/fused_moe/prepare_finalize/deepep_ht.py:125)

**Mevcut smoke için önemli düzeltme:** Driver, CUDA graph modunu `NONE` olarak doğruluyor. Native DP padding koşulu graph veya microbatching etkinliğine bağlı. Dolayısıyla başlangıç adayındaki dengesizliği graph padding’e atfetmek desteklenmez. Dummy katılımı ve EP bağımlılıkları devam edebilir. [Smoke argümanları](/Users/ayberk/dev/llm-d/.github/scripts/e2e/research-1525-ep2-smoke.py:143), [native padding koşulu](/Users/ayberk/dev/vllm/vllm/v1/worker/dp_utils.py:172)

**C. Darboğaz ayrıştırma matrisi**

Başlangıç örüntümüz şu olsun: **queue ve KV artıyor, token servisi düşüyor, TPOT kötüleşiyor.** Bu örüntü tek başına aşağıdaki nedenlerden hiçbirini seçmiyor.

| Aday mekanizma ve beklenen sonuç | Rakip açıklama | En küçük ayırıcı gözlem birleşimi | Çürüten/zayıflatan bulgu ve tanımlanabilirlik sınırı |
|---|---|---|---|
| **KV allocation engeli:** Uygun iş blok alamaz; admission durur veya preemption oluşur. | Yavaş execution blokların daha uzun tutulmasına neden olmuştur. Sequence/token sınırı allocation kontrolünden önce devreye girmiştir. | Aynı karar için istenen blok, kullanılabilir blok ve rezervasyon; allocation sonucu; sonrasında verilen token işi. Yanına batch/context’e bağlı execution zamanlaması. | İşin önünü gerçekten allocation kesmiyorsa “KV o anda bağlayıcı kısıt” açıklaması zayıflar. Ancak hiç allocation denenmemiş olması yeterli KV bulunduğunu kanıtlamaz. |
| **Scheduler bütçesi/sırası:** Uygun waiting iş mevcut, karar bütçesi veya aktif sequence sınırı admission’ı kesiyor. | GPU zaten kapasite sınırındadır; scheduler sınırı bunun koruyucusudur. İş remote-KV nedeniyle uygun değildir. | Scheduler popülasyonu + readiness durumu + pozitif grant’ler + kalan bütçe ve scan’in durma noktası. | İş zaten tam olarak çalıştırılıyorsa queue’yu scheduler kısıtına bağlayamayız. Bütçenin dolması, bütçeyi artırmanın yararlı olacağını göstermez. |
| **Attention/context maliyeti:** Uzun context aynı token sayısında daha fazla attention işi doğurur. | Expert veya iletişim yolu uzamıştır; batch büyümüştür; donanım hızı değişmiştir. | Request context/batch şekli + katman/kernel zamanlaması; attention ve diğer bağımlılıkların kritik yola katkısı. | Attention işi veya kritik yol payı değişmeden yavaşlama başka yerde oluşuyorsa bu açıklama zayıflar. Tek başına HBM/GPU utilization ayırıcı değildir. |
| **Expert execution:** Routing, bazı expert/rank’lerde kritik yolu uzatan iş şekilleri üretir. | Token skew var ama maliyeti amortize oluyordur. İletişim, attention veya peer gecikmesi belirleyicidir. | Katman bazlı expert token dağılımı + gerçek yerleşim + expert kernel şekilleri/zamanları + dispatch/combine bağımlılıkları. | Skew değişirken expert kritik yolu değişmiyorsa skew darboğaz açıklaması değildir. Token sayıları execution sürelerinin yerine geçmez. |
| **İletişim/senkronizasyon:** Dispatch/combine veya rank’lerin farklı varış zamanları ilerlemeyi sınırlar. | Collective yalnızca geç kalan compute’u bekliyordur. CPU gönderimi gecikmiştir. | İlgili bütün rank’lerde operation başlama/tamamlanma ve önceki compute bağımlılıkları; iletişim hacmi ve yerleşim. | Uzun collective aralığının çoğu peer’in geç varışıysa “ağ kapasitesi yetersiz” açıklaması desteklenmez. Salt collective duration ile ayırt edilemez. |
| **Remote KV yaşam döngüsü:** Allocation, handshake, READ veya completion’ın scheduler’a ulaşması gecikiyor. | READ hızlıdır ama GPU/scheduler çevrimi sonucu geç işliyordur. P henüz hazır değildir. | Aynı request için destination allocation → READ başlangıç/DONE → scheduler receive tüketimi → ilk grant; ayrı source release zinciri. | READ kısa, landing→admission uzunsa payload aktarımı ana açıklama olamaz. Aggregate NIXL histogramı bütün zinciri vermez. |

İlk iki satırın dayanağı doğrudan scheduler ve allocator branch’leridir. `capacity` metriği bunların ayrıntılı neden kaydı değildir: kaynakta **waiting toplamından deferred üyeliğin çıkarılmasıyla** üretilir. [Allocation kararı](/Users/ayberk/dev/vllm/vllm/v1/core/kv_cache_manager.py:565), [istatistik semantiği](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:2887)

Son dört satır için ayrıntılı fiziksel zamanlama gereklidir. DeepEP’in token dağılımı yapıları kaynakta mevcut; bunların hedef EPLB-off çalışmada hazır, eksiksiz bir collector kaydı olarak dışarı verildiğini doğrulamadım. Bu, gözlemlenmesi gereken bilgiyle mevcut metrik arasında kalan boşluktur.

**Zaman ölçümü konusunda önceki rapora ek düzeltme:** `iteration elapsed`, `execute_model(non_block=True)` gönderildikten sonra `future.result()` çevresinde tutuluyor. Batch-queue yolunda iş daha önce gönderilmiş olabilir. Bu süre GPU forward’un tamamı, expert süresi veya saf communication süresi diye yorumlanamaz. [Normal step](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:631), [batch-queue beklemesi](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:692)

Bu gözlem birleşimleri şu anda bir benchmark tarifi değil; rakip açıklamaların hangi bilgi olmadan ayırt edilemeyeceğinin tanımıdır.

**D. Bağlı darboğazlar ve geçişler**

**1. Execution yavaşlaması ile KV baskısı arasında çift yönlü ilişki olabilir.**

Olası yol:

```text
expert/communication yavaşlaması
→ request tamamlanmasının gecikmesi
→ KV sahipliğinin uzaması
→ sonraki allocation’ların engellenmesi
→ yeni admission’ın azalması
```

İlk iki bağlantı fiziksel olarak anlaşılır. **Occupancy’nin artışı ise koşulludur.** Daha yavaş decode daha az yeni token ve dolayısıyla daha yavaş KV büyümesi de üretir. Yeni admission, tamamlanma, transfer rezervasyonu ve blok bırakma birlikte sonucu belirler.

Bu yüzden “önce TPOT arttı, sonra KV arttı” açıklamayı destekleyebilir; ortak bir workload değişiminin ikisini de üretmesini dışlamaz.

**2. Transfer yavaşlığı compute kapasitesi sorunu gibi görünebilir.**

Destination üzerinde bloklar ayrılmıştır, fakat istek henüz compute yapamaz. Source da blok tutar. Bu durum D ve P admission’ını birlikte daraltabilir.

Native uygulamada transfer `DONE` olduğunda telemetry kaydedilir; scheduler’ın bunu görmesi ayrı işlemdir. P tarafı notification’ları tüketir ve gerekli consumer sayısının tamamlanmasını bekleyebilir. Dolayısıyla “network tamamlandı” ile “iki uçta ownership baskısı kalktı” aynı olay değildir. [Transfer polling](/Users/ayberk/dev/vllm/vllm/distributed/kv_transfer/kv_connector/v1/nixl/base_worker.py:3104), [P notification tüketimi](/Users/ayberk/dev/vllm/vllm/distributed/kv_transfer/kv_connector/v1/nixl/pull_worker.py:640)

D kuyruğunun küçülmesi bile upstream’in daha az iş yetiştirmesinden kaynaklanabilir.

**3. Queue büyümesi önce verimliliği artırıp sonra başka bir kısıta çarpabilir.**

Daha fazla hazır iş batch’i büyütür ve GPU başına amortizasyonu iyileştirebilir. Aynı süreç aktif context/KV talebini ve adım süresini de artırabilir. Ardından admission sınırı veya SLO sınırı belirleyici olur.

Bu, queue→throughput ilişkisinin doğrusal veya tek yönlü olmasını beklemememiz gerektiği anlamına gelir.

**4. Rank dengesizliği routing kaynaklı olabilir.**

Mevcut picker request sayısını round-robin dağıtıyor; request’in gelecekteki maliyetini eşitlemiyor. Aynı sayıda binding alan iki rank’in context ve kalan output işi farklı olabilir. [Picker seçim noktası](/Users/ayberk/dev/llm-d-router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/rank_picker.go:169)

Ayrıca endpoint geçerliliği değişince etkin aday kümesi değişebilir. Mantıksal D2 admission receipt’i ile gerçek candidate/dispatch kayıtları ayrıştırılmadan fiziksel kapasite teşhisi yapılamaz.

**5. Geçmişe bağımlılık, aynı arrival rate’te farklı durumlar yaratabilir.**

Eski binding’ler, context’ler ve source hold’lar önceki yükün izini taşır. Artan ve azalan talepte farklı davranış bu nedenle mümkündür. Ancak yalnızca gecikmeli Prometheus serilerinde görülen fark fiziksel hysteresis kanıtı değildir; ölçüm gecikmesi de aynı görüntüyü üretebilir.

**E. Senaryo yaklaşımı yararlı mı?**

**Şimdilik birbirini dışlayan bir senaryo sınıflandırması önermiyorum.**

Buna karşılık üç açıklama ailesi yararlı görünüyor:

- **İş çalıştırmaya uygun hâle gelemiyor:** allocation, admission veya remote-KV bağımlılığı.
- **Uygun işin ortak EP ilerlemesi yavaş:** attention, expert execution, communication veya bekleme.
- **Kaynaklar/iş dağılımı verimsiz kullanılıyor:** küçük batch, routing asimetrisi veya uygun olmayan yerleşim.

Bunlar teşhisi düzenleyen sorulardır; tamamlanmış bir taxonomy değildir. Aynı request ve zaman aralığı birden fazla aileye girebilir.

Örneğin remote KV beklemesi hem allocation baskısı yaratabilir hem batch’i küçültüp execution verimliliğini değiştirebilir. “KV senaryosu” etiketi bu iki bağımlılığı gizleyebilir.

Senaryo gruplaması ancak şu durumda açıklayıcı değer kazanır: farklı gözlem örüntüleri, aynı doğrulanmış bağımlılık ve benzer rahatlatma tepkisiyle açıklanabiliyorsa. Görsel olarak benzer metrik eğrilerini kümelemek nedensel eşdeğerlik sağlamaz.

Layout veya workload değişince ailelerin baskınlığı değişebilir; sabit eşiklerle otomatik sınıflandırma için henüz gerekçe yok.

**F. D2 müdahalesinin nedensel etkisi**

D2 commit’i fiziksel baskıyı hemen değiştirmez. Önce yeni request capture/selection yolu değişir, ardından gerçek D2 dispatch, transfer ve execution gerçekleşir. Önceden seçilmiş binding’ler korunur. [Sealed request yolu](/Users/ayberk/dev/llm-d-router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/request.go:405)

| Başlangıç kısıtı | D2’nin doğrudan değiştirdiği | Olası rahatlama | Etkinin kaybolması veya tersine dönmesi |
|---|---|---|---|
| Rank-local admission/KV | Yeni binding’lere ayrı scheduler ve blok havuzu | D1’e gelen yeni iş azalır; eski işler tamamlandıkça headroom oluşur | Mevcut işler taşınmaz; tek isteğin gereksinimi hâlâ sığmayabilir |
| Expert execution | Ayrı expert kopyalarının iş alması | Grup başına routed iş azalabilir | Aynı skew sürer; küçük batch maliyeti kazancı azaltabilir |
| EP communication | İki bağımsız grubun traffic dağılımı | Grup başına hacim/bekleme azalabilir | Ortak NIC/fabric baskısı artabilir |
| Remote KV | Ek destination kapasitesi ve transfer hedefi | Receive allocation beklemesi azalabilir | P veya ortak transfer yolu değişmez; contention büyüyebilir |
| Batch verimsizliği | İşin daha fazla gruba bölünmesi | Bazı latency’ler düşebilir | GPU başına amortizasyon düşüp toplam servis kötüleşebilir |
| P-dominant yol | D-side işin dağılımı | D-side tail rahatlayabilir | P’nin üretim kapasitesi artmaz |

Son satır önemli bir düzeltme içeriyor: **P throughput darboğazı olması, D2’nin goodput etkisinin mutlaka sıfır olması demek değildir.** Toplam throughput artmadan D-side TPOT iyileşip daha fazla request SLO’yu sağlayabilir. Tersi de mümkün: throughput artar, fakat kritik request’ler SLO’yu kaçırmaya devam eder.

Bu yüzden dört sonuç ayrı değerlendirilmelidir:

1. Queue/KV baskısı düştü.
2. Koşullu servis kabiliyeti arttı.
3. Request latency dağılımı iyileşti.
4. Daha fazla geçerli terminal sonuç SLO’yu sağladı.

Birinciden dördüncüye otomatik geçiş yoktur. D2’nin başlatıcı nedeni mi, sonradan oluşan kısıtı mı hafiflettiği de ayrı bir açıklamadır.

**G. BLIS açısından sonuçlar**

Bu turda BLIS’e özellik eklemek için yeni gerekçe oluşmadı. Önce hangi bağımlılığın sonuç için gerekli olduğu belirlenmeli.

| Bağımlılık | Mevcut BLIS temsili | Açık nedensel sınır |
|---|---|---|
| Rank-local scheduling/KV | Açık durum ve ownership modeli | Doğru durum, fiziksel sürelerin doğru olduğu anlamına gelmez |
| DP ortak ilerleme | Grup adımı, dummy ve padding yaklaşımı | Rank sürelerinin maksimumuyla fiyatlama, gerçek katman/stream kritik yolunun yaklaşık temsili |
| Context/batch verimliliği | Şekle bağlı latency-kernel maliyeti | Hedef GPU ve workload’a aktarılabilirlik doğrulanmadı |
| Expert dağılımı | Verilen imbalance profilleri | Gerçek Qwen routing dağılımını kendi üretmiyor |
| P/D contention | İsteğe bağlı paylaşılan link arbitrajı | EP iletişimi ile NIXL’nin aynı fiziksel kaynak üzerindeki ortak yarışı ayrıca doğrulanmalı |

[DPGroup fiyatlaması](/Users/ayberk/dev/blis-vllm/compat/contract/dpgroup.go:176), [batch/padding adaptörü](/Users/ayberk/dev/blis-vllm/compat/kernelmodel/dp_lockstep.go:72), [imbalance girişi](/Users/ayberk/dev/blis-vllm/compat/kernelmodel/routing.go:24), [P/D link arbitrajı](/Users/ayberk/dev/inference-sim/sim/cluster/pd_links.go:12).

Özellikle:

- Gerçek profilden alınan expert dağılımını BLIS’e vererek yapılan **açıklayıcı replay** bu aşamada değerlidir. Bu, koşullu fiziksel maliyet açıklamasını sınar.
- Aynı verinin prospective tahmin başarısı olarak sunulması farklı ve daha güçlü bir iddia olur.
- Ayrıntılı profil pahalı diye fiziksel açıklamadan vazgeçmemeliyiz. Online kullanım maliyeti sonraki sorudur.
- Yerel admission ile basit bir ortak servis eğrisi sonuçları yeterince açıklıyorsa ayrıntılı simulator gerekmeyebilir.
- Geçişler, ownership gecikmeleri veya batch–context geri beslemesi belirleyiciyse BLIS’in dinamik durum yürütmesi ek bilgi sağlayabilir.

Mevcut küçük Kaggle sonucu bu ayrımı çözmüyor: tamamlanmış NIXL READ kanıtı sağlıyor; EP kritik yol veya kapasite ilişkisi ölçmüyor. [E-M1-016](/Users/ayberk/dev/llm-d/docs/research/wide-ep-blis/EVIDENCE.md:962)

**H. Düzeltilmiş bilimsel problem tanımı**

> Wide-EP decode’da benzer aggregate baskı gözlemlerine yol açan durumların hangileri yerel admission engelinden, hangileri ortak EP execution kritik yolundan, hangileri upstream/transfer bağımlılığından doğuyor; bu ayrım, resident D2 admission’ının servis ve SLO-goodput etkisini açıklamaya yeterli mi?

**Yerleşmiş kaynak bilgisi:** Yerel scheduler/KV sahipliği, ortak EP yürütmesi, asenkron remote-KV geçişleri ve eski binding’in korunması.

**Fiziksel çıkarım:** Bu bağımlılıklar farklı baskı örüntüleri ve gecikmeli rahatlama yaratabilir.

**Hipotez:** Bazı bu durumlar offered work-rate veya basit rank-aware servis modelinin açıklayamadığı anlamlı D2 etkisi farkları yaratır.

**Henüz bilinmeyen:** Hedef donanımda hangi mekanizma baskın, etkisi ne kadar büyük ve ayrıntılı simulator gerçekten ek açıklama sağlıyor mu?

Bence şu an en değerli rakip açıklamalar şunlar:

- **Allocation-önce:** KV uygunluğu admission’ı sınırlıyor; execution yavaşlığı bunun sonucu veya ikincil etkisi.
- **Execution-önce:** Ortak EP kritik yolu request’leri uzatıyor; KV allocation daha sonra bağlayıcı hâle geliyor.
- **Ortak-neden:** Context/batch/workload değişimi hem execution maliyetini hem KV talebini artırıyor.

Queue, occupancy, throughput ve TPOT bu üçü arasında karar vermeye yetmiyor. Scheduler karar kanıtı ile gerçek execution bağımlılıklarını birleştirmeden tek kök neden ilan etmemeliyiz.

**I. Bir sonraki tartışma için beş soru**

1. **“Darboğaz” derken hangisini açıklamak istiyoruz:** ilk yavaşlatan neden, şu anda ilerlemeyi kesen kısıt, yoksa D2’nin rahatlatabileceği bağımlılık?
2. **Allocation-önce ile execution-önce açıklamalarını ayırmak için hangi kanıtı yeterli sayacağız?** Zaman sıralaması mı, kritik yol ayrıştırması mı, yoksa kontrollü rahatlatma da gerekli mi?
3. **Expert token skew ancak execution kritik yolunu değiştirdiğinde mi araştırmanın MoE’ye özgü açıklaması olacak?** Değiştirmiyorsa DP/context/binding problemine daralmayı kabul ediyor muyuz?
4. **Collective beklemesini nasıl yorumlayacağız?** Geç gelen rank’in upstream compute’u ile gerçek transfer sınırını ayıramazsak “communication bottleneck” iddiasını askıda tutacak mıyız?
5. **D2 sonrası baskı azalması fakat goodput değişmemesi durumunu nasıl açıklayacağız?** Yanlış fiziksel neden, yetersiz geçiş etkisi ve SLO sınırına dönüşmeyen gerçek rahatlama ayrı sonuçlar olarak kalmalı mı?

Dosya, konfigürasyon veya kanonik kayıt değiştirmedim; test ya da deney çalıştırmadım. M1-002 **IN_PROGRESS**, G0 **NOT_ACCEPTED** kalıyor.
