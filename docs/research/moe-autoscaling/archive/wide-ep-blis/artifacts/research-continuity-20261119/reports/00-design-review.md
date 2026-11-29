**Önerim: İlk katkımız #1525’e sunulacak dar bir deney protokolü olsun. İlk GPU çalışması BLIS üstünlüğünü göstermeye çalışmasın; aynı toplam iş yükünde rank dağılımının SLO kapasitesini değiştirip değiştirmediğini sınasın.** Bu ayrım ölçülemiyorsa daha karmaşık bir tahmin modeline yatırım yapmak için henüz gerekçemiz yok.

Güncel #1525’i, açık durumdaki PR #1610’u, mevcut benchmark yapısını ve yerel protokolü karşılaştırdım. Aktardığınız yeni maintainer görüşlerini kullanıcı tarafından sağlanan geri bildirim olarak değerlendirdim; hepsini yayımlanmış issue yorumu olarak doğrulamış saymıyorum.

1. **Yanlışlanabilir hipotez**

   Önerilen ana hipotez:

   > D1-only GPU verisiyle kalibre edilip dondurulmuş BLIS, bağımsız iş yüklerinde tam bir D2 grubunu uygun hâle getirmenin marjinal SLO-goodput etkisini, hedef sistemde kalibre edilmiş work-rate ve rank-aware baselinelardan daha düşük tahmin hatasıyla öngörür.

   Burada sonuç değişkeni:

   \[
   \Delta GP=GP_{\text{D2 uygun}}-GP_{\text{D2 uygun değil}}
   \]

   Her iki kolda da aynı altı GPU ve üç grup resident kalır. “Daha düşük hata” için anlamlı fark ve belirsizlik ölçütü deneyden önce kararlaştırılmalıdır.

   Daha ucuz bir **ön hipotez** ise şudur:

   > Aynı toplam offered work ve aynı uzunluk dağılımında, decode rank dağılımını değiştirmek ortak TTFT/TPOT SLO’suna uyumu değiştirir.

   Ön hipotezin doğrulanması BLIS’i gerekli kılmaz. `max-rank` gibi basit bir sinyal bu farkı açıklayabilir. Mevcut preregistration da iki model yeterliyse basit olanı tercih etmeyi öngörüyor. [Yerel protokol, §7](/Users/ayberk/dev/llm-d/docs/research/wide-ep-blis/PREREGISTRATION.md:232)

2. **Mevcut planın eleştirisi**

   - **Baseline güçlü kurulmalı.** Lionel’in yaklaşımı yalnızca request/s değildir; yaklaşık olarak `arrival_rate × (prompt_length + c × output_length)` kullanıyor ve kapasite eşiğini SLO dizinden türetiyor. Ancak PR’nin mevcut GPU değerlendirmesi P/D’siz Qwen3-8B içindir; maliyet katsayısı da başka bir modelden geliyor. Katsayıları veya TTFT eşiğini Qwen3-30B-A3B EP2’ye taşımak adil olmaz. [PR #1610 ve workload açıklaması](https://github.com/llm-d/llm-d-autoscaling/blob/22b9560e613408d4250d61581aad9efccbc95d72/benchmark/config/workloads/npd-fcoff/README.md)
   - **DP dengesizliği ile expert dengesizliği ayrılmalı.** Bir scheduler’ın kuyruğunun büyümesi, expert dispatch’in dengesiz olduğunu kanıtlamaz. EP grubundaki rank’ler birlikte çalışır; D2 eklenince aynı sıcak expert dağılımı yeni grupta da oluşabilir.
   - **BLIS’in expert mekanizması henüz fiziksel olarak doğrulanmış değil.** Mevcut kaynak imbalance profillerini çözüp en yoğun rank maliyetini fiyatlıyor. Bu, prompt içeriğinden gerçek expert yükünü bağımsız olarak tahmin edebildiğinin kanıtı değildir. [routing.go](/Users/ayberk/dev/blis-vllm/compat/kernelmodel/routing.go:26)
   - **Ölçüm yolu önemli bir açık.** Mevcut dört-GPU smoke EPP/Gateway’i çıkarıyor. EP/NIXL fonksiyonunu sınayabilir; Lionel’in EPP tabanlı work-rate sinyalinin doğruluğunu bu yoldan değerlendiremeyiz. [Smoke kapsamı](/Users/ayberk/dev/llm-d/docs/research/wide-ep-blis/PD1_4GPU_SMOKE.md:5)
   - **İlk deneyde çok fazla ekseni birleştirmemeliyiz.** Layout, expert dağılımı, KV baskısı, workload değişimi ve autoscaling birlikte değişirse olası başarının nedenini ayıramayız.
   - **Tahmin görevi netleşmeli.** Mevcut protokol bilinen dışsal workload üzerinden karşı-olgusal tahmin kuruyor. Çevrimiçi scaling sinyali ise yalnızca karar anına kadar görülen bilgiyi kullanabilir. Gelecekteki replay trace’ini bilen BLIS’i geçmiş pencereye bakan baseline ile karşılaştırmak geçersiz olur. [Mevcut bilgi sınırı](/Users/ayberk/dev/llm-d/docs/research/wide-ep-blis/PREREGISTRATION.md:13)

   Dengeli routing, sabit workload, kararlı servis maliyeti ve açıkça decode-sınırlı yük altında work-rate yeterli olabilir. Düşük yükte veya kalıcı prefill darboğazında D2 faydasının sıfıra yakın olması da basit bir role-aware modelle açıklanabilir.

3. **En küçük anlamlı GPU deneyi**

   Önce mevcut dört-GPU **Q fonksiyon testi** tamamlanmalı: gerçek EP2 inference, dört P→D rank çifti, NIXL transferi, terminal sonuç ve recompute fallback yokluğu.

   Sonraki küçük bilimsel deney:

   | Koşul | Sabit tutulanlar | Değiştirilen |
   |---|---|---|
   | Dengeli D1 | Model, layout, arrival trace, toplam prompt/output işi, P yolu | Decode rank ataması dengeli |
   | Dengesiz D1 | Aynı girdiler | Önceden tanımlanmış decode-rank yoğunlaşması |

   SLO dizini bulmaya yönelik C verisiyle yük noktaları belirlenir; bağımsız tekrarlar yeni trace’lerle yapılır. İstenen dengesizliğin gerçekten oluşturulduğu binding kayıtlarıyla doğrulanmalıdır.

   Asgari ölçümler:

   - Planlanan ve gerçekleşen arrivals; offered/başarısız/tamamlanan request sayıları.
   - Request-level TTFT, mean TPOT ve terminal durum.
   - Rank-level scheduler popülasyonları, KV kullanımı/headroom ve token servis hızı.
   - P/D binding, transfer kimliği, NIXL completion/bytes/error farkları.
   - Expert iddiası yapılacaksa gerçek expert yükü ve dispatch/combine gözlemleri.

   **Beklenen kanıt:** Toplam work-rate’in statik SLO davranışını açıklamakta yetersiz kaldığı bir durum bulunabilir. Bu deney D2’nin faydasını veya BLIS üstünlüğünü ölçmez.

   Dengesizliğin **marjinal D2 faydasını** değiştirdiğine dair güçlü kanıt altı GPU’da şu etkileşimdir:

   \[
   \Gamma=\Delta GP_{\text{dengesiz}}-\Delta GP_{\text{dengeli}}
   \]

   Bunun bağımsız tekrarlar ve önceden belirlenmiş anlamlılık sınırıyla değerlendirilmesi gerekir. Yalnızca “hot rank gördük, D2 sonrası iyileşti” yeterli değildir.

4. **Deneyden BLIS’e kanıt zinciri**

   | Aşama | Ürettiği kanıt | Sınırı |
   |---|---|---|
   | **Q** | Fiziksel EP/NIXL, routing ve ownership doğruluğu | Kalibrasyon/başarı verisi değildir |
   | **C** | D1-only maliyetler, role/pool SLO kapasitesi ve ölçüm değişkenliği | D2 treatment sonucu kullanılamaz |
   | **S** | Dondurulmuş BLIS ve baselineların bağımsız D1 tahmini | Başarısız S üzerinde ayarlama yapılırsa yeni S gerekir |
   | **Signal discovery** | C ile kalibre edilmiş BLIS’te sınırlı aday keşfi | Fiziksel superiority kanıtı değildir |
   | **I** | Resident altı-GPU, eşlenmiş E0/E1 marjinal etki | Cold-start veya maliyet tasarrufu göstermez |
   | **Sonraki policy testi** | KEDA/LWS, büyüme/küçülme, gecikme ve drain | Ayrı tuning ve holdout gerektirir |

   P ve D kapasitesi diğer pool darboğazından etkilenir. P doymuşken ölçülen değer “D’nin doğal kapasitesi” diye raporlanmamalı. Kararlılık sınırı ile **SLO saturation knee** de ayrı tutulmalı.

   Mammy’nin fresh-standup önerisiyle resident müdahale çelişmek zorunda değil: bağımsız koşular temiz standup/reset ile başlayabilir; her kol içinde D2 resident kalır. Aktivasyon anında D2 reload edilmez. Eski Prometheus serileri ayrıca run/incarnation ve zaman penceresiyle dışlanmalıdır.

   Staircase policy testinde aşamalar arasında drain edilmemeli. PR #1610’un trace-replay yaklaşımı bunun için mevcut bir başlangıçtır; standart çok aşamalı workload’un drain davranışı aynı deneyi üretmez. [Workload araçları](https://github.com/llm-d/llm-d-autoscaling/blob/22b9560e613408d4250d61581aad9efccbc95d72/benchmark/config/workloads/npd-fcoff/README.md)

5. **Üç yürütme ortamı**

   | Ortam | Gerçekçi katkı | Kanıt sınırı |
   |---|---|---|
   | **Kaggle T4×2** | Tamamlanmış küçük-model NIXL diagnostik | Hedef BF16 Qwen EP2/DeepEP veya D2 faydası değildir; tekrarlamaya gerek yok |
   | **Arkadaşın özel GPU ortamı** | Donanım uygunsa dört-GPU Q ve D1 deneyi; altı GPU varsa resident müdahale | SKU, bağlantı, izinler ve yazılım kontrolü henüz bilinmiyor; bare serving sonucu EPP/KEDA doğrulaması sayılmaz |
   | **llm-d altyapısı** | Gerçek benchmark/EPP yolu ve sonrasında KEDA/LWS değerlendirmesi | Maintainer dispatch, kapasite tahsisi ve maliyet onayı gerekir; geçmiş CI başarısı güncel tahsis değildir |

   Layout bilimsel bir değişkendir: EP içi NVLink/RDMA, P–D ağı, NIC paylaşımı, NUMA ve grupların birlikte yerleşimi sonuçları değiştirebilir. İlk çalışma tek bir sabit layout’a genellenmelidir. Dört-GPU C’den altı-GPU sisteme geçerken resident D2’nin ortak kaynak baskısı yaratmadığı ayrıca kontrol edilmelidir.

   Kaggle’ın mevcut kanıtı bir tamamlanmış READ ve 29.360.128 byte aktarımıdır; UCX payload lane açık kalmıştır. [E-M1-016](/Users/ayberk/dev/llm-d/docs/research/wide-ep-blis/EVIDENCE.md:962)

6. **#1525’e sunulacak deney planı**

   Kısa protokol şu maddeleri içermeli:

   - **Soru:** D2’nin marjinal SLO-goodput etkisini hangi ön-müdahale sinyalleri tahmin ediyor?
   - **Sinyaller:** Hedefe kalibre edilmiş per-role work-rate; rank queue/KV `max`, `mean`, `sum`; basit service-rate/backlog modeli; BLIS.
   - **Adalet:** Aynı C verisi, bilgi zamanı, workload ve ayarlama bütçesi. Gerçek output uzunluğu gelecekte bilinmiyorsa hiçbir modele oracle olarak verilmez.
   - **Workload:** Önce dengeli/dengesiz rank dağılımı; sonra kontrollü uzunluk karışımı ve P/D darboğaz değişimi. Expert-skew ayrı ve ölçülebilir bir iddia.
   - **Layout:** İlk sabit layout; ikinci layout bağımsız genişletme.
   - **Sonuç:** Tüm eligible offered request’lerden ortak TTFT/TPOT ve terminal koşullarını sağlayanların sabit pencere başına goodput’u. Hata/timeout’lar dışlanmaz.
   - **Karşılaştırma:** ΔGP tahmin hatası ve yanlış admission kararının kaybı; belirsizlik bağımsız run bloklarından hesaplanır.

   Sabit iki rank için `sum=2×mean`; eşikler yeniden kalibre edildiğinde bunlar bağımsız bilgi kaynakları değildir. Ayrıca toplam KV headroom rank’ler arasında serbestçe paylaşılabilen kapasite gibi yorumlanmamalıdır.

   Mevcut repo zaten P/D queue, KV ve token-aware varyantlar içeriyor; baseline sıfırdan kurulmayabilir. [Mevcut token-aware yapı](https://github.com/llm-d/llm-d-autoscaling/blob/b6be439a8f7ab93a9f7caf66b06e0ed8e9dba61b/benchmark/config/scenarios/staging/pd-disaggregation/token-aware.yaml)

7. **En küçük anlamlı test PR’si**

   **Önce protokol review; ardından staging benchmark characterization PR’si.**

   Önerilen kapsam:
   
   - `benchmark/config/scenarios/staging/wide-ep/` altında dört-GPU senaryo.
   - `benchmark/config/specification/staging/wide-ep/` altında mevcut benchmark engine’ine referans.
   - Seçilen platform için izole cluster-config.
   - İki workload/binding tanımı ve dar bir sonuç doğrulayıcı.

   Önce mevcut replay yolunun rank atamasını kontrol edip kaydedebildiği doğrulanmalı; bu özellik varmış gibi PR kapsamı vaat edilmemeli. Yeni observability producer yalnızca gerekli expert/rank ölçümü mevcut kaynaktan alınamıyorsa ayrı gerekçeyle önerilmeli.

   Production autoscaling varsayılanları, genel collector ve yeni harness bu PR’ye girmemeli. Bu yaklaşım repo’nun staging/config odaklı katkı yapısıyla uyumlu. [Benchmark katkı yapısı](https://github.com/llm-d/llm-d-autoscaling/blob/b6be439a8f7ab93a9f7caf66b06e0ed8e9dba61b/benchmark/README.md)

8. **GPU tahsisinden önce açık kararlar**

   - İlk iddia dört-GPU **statik rank etkisi** mi, altı-GPU **marjinal D2 etkisi** mi?
   - O1: SLO türetme kuralı, terminal/timeout ve pencere tanımları.
   - O2: Anlamlı ΔGP ve BLIS’in ek değer eşiği; belirsiz sonuçta durma kuralı.
   - Tek başlangıç layout’u, gerçek donanım ve immutable image/model pinleri.
   - Dengesizliğin nasıl üretileceği; mevcut expert ölçümü yoksa expert iddiasının ertelenmesi.
   - EPP’yi içeren ölçüm yolu ve fail-open/bypass tespiti. PR #1610 tartışmasında başarılı HTTP yanıtlarının EPP demand sayacından kaçabildiği somut bir risk olarak bildirilmiş. [İlgili değerlendirme](https://github.com/llm-d/llm-d-autoscaling/pull/1610#issuecomment-6772515109)
   - Bağımsız tekrar/precision planı, azami harcama ve maintainer yürütme yetkisi.

**Tek sonraki adım:** #1525 için yukarıdaki dar protokolü review’a hazırlamak; ilk bilimsel hedefi “aynı work-rate altında rank dağılımının D1 SLO kapasitesine etkisi” olarak önermek. Sonuç basit rank-aware yöntemlerle yeterince açıklanırsa bunu olumlu bir bilimsel sonuç kabul edip BLIS kapsamını küçültmeliyiz.

Bu incelemede dosya değiştirmedim, test veya GPU çalıştırmadım. M1-002 **IN_PROGRESS**, G0 **NOT_ACCEPTED** kalır.
