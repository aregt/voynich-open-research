# V8.1 · Veri-odaklı otomatik eşleme ve genelleme (Exp08)

**Gate 3.3 bağımsız denetimi bekleniyor. H0 korunur.** Tarihsel okuma, dil tespiti veya şifre çözümü kanıtlanmadı.

[H8.1 ön kayıt](../../hypotheses/H8.1-data-driven-mapping.md) a2f81d2 · v8.0.0 / 9cf80d1 · [English](../en/v8-1-data-driven-mapping.md)

## Tasarım ve veri ayrımı

ZL3b (CC0) birincil, v101 aynı el yazmasının ikincil gösterimi; bağımsız tarihsel kanıt değil. Kilitli 31 D ve 10 V grubu. D/V token ZL3b 24.588/6.326; v101 24.088/6.123. 962 v101, 1.126 ZL3b kapalı konumu ve kilit dışı f116v gövde çözümlenmeden dışlandı ([H7.0 zeyli](../../hypotheses/H7.0-amendment-f116v.md)); istisna yok. V'nin geçmiş maruziyeti bu deneyle ortadan kalkmaz.

Yalnız D gövdeleri optimizasyona girdi. 2.244 eşlemenin tamamı V çözümlenmeden önce donduruldu; SHA-256 `473e34c0362d00c83699207f1325c983ef3029cc22e27817b467dde792c6be8e`. Dört düzyazı hedefi (tr/la/it/fi derlemi başına 4.000 D token), A-tur/A-lat/A-ita/A-fin K=71 sözlükleri. Ayrı keşifsel yedi hedefli sözlük-modeli yarışında her A anahtarı bir kez ngram eğitimine girer; oui/cum/hun için eşit düzyazı yok. B K=482 ikincil, oui/cum mevcut değil, optimizasyona girmez. [Derlemler](../../data/manifests/green_corpora.json) · [Sözlükler](../../data/manifests/green_lexicons.json) · [Yazıçevrimler](../../data/manifests/green_transcriptions.json).

F1 bir kaynak işaretini bir hedef karaktere eşler; injektif değil (96/156 D işareti ve 40 hedef karakter). F2 D sıklığıyla 24 ek bağlam parametresi (8 bigraf, 8 baş, 8 son) kullanır. Her kaynak işaretinden tek hedef karakter çıkar. Görülmemiş işaretler açık ikame karakteriyle belirtilir, CSV'de sayılır. Karakter atma veya terslenebilirlik iddiası yoktur. B'deki ortak alfabe dışı işaretli kökler eşleşemez. IVTFF kaçışları Exp06 projeksiyonunda atomik birimdir.

50 bağımsız kelime-içi karıştırma işaret çoklu kümesini ve uzunluğu korur, dil/aileler arasında çekim ortaktır; D/V ayrı karıştırılır. Eşit 8 başlangıç × 200 öneri ve başlangıç durumları, koşu başına 3.608.352 değerlendirme. SHA-256 tohum akışı, geometrik sıcaklık (0,5→0,01), öneri başına tek parametre. 10 saniyelik sentetik hız ölçümü, 50 kontrolü ve süre tavanını korumak için 32×5.000 hedefinden düşük bütçe gerektirdi. Sonlu arama, küresel optimum iddiası yok.

## Genelleme

x/y: eşlenmiş biçimin başında en az üç karakterlik tam sözlük anahtarı bulunan token/orijinal kaynak tipi payı. CE2/CE3: token-içi koşullu çapraz-entropi, bir eklemeli yumuşatma, bit. U=2(x+y)−(CE2+CE3)/2; yüksek değer daha iyi. Null mean, 50 ayrı öğrenilmiş kontrolün V fayda ortalaması. Doğal entropi farkları, transliterasyon ve küçük sözlükler karşılaştırmayı etkiler.

### ZL3b — Düzyazı modeli

| F | Dil | D x/y | V x/y | CE2 D/V | CE3 D/V | V U | Sıfır ort. U | ΔU |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F1 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.6232 / 5.6112 | 5.3598 / 5.3602 | -5.4857 | -5.5053 | 0.0196 |
| F1 | ita | 0.000% / 0.000% | 0.000% / 0.000% | 5.5469 / 5.5255 | 5.3773 / 5.3741 | -5.4498 | -5.5389 | 0.0891 |
| F1 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.7778 / 5.8351 | 5.3596 / 5.3604 | -5.5978 | -5.5723 | -0.0255 |
| F1 | tur | 1.310% / 1.222% | 0.759% / 1.151% | 6.0157 / 6.0904 | 5.4063 / 5.4253 | -5.7197 | -5.7793 | 0.0597 |
| F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.7566 / 5.5915 | 5.3189 / 5.2835 | -5.4375 | -5.6898 | 0.2523 |
| F2 | ita | 0.000% / 0.000% | 0.000% / 0.000% | 5.8800 / 5.8846 | 5.4271 / 5.4248 | -5.6547 | -5.6815 | 0.0268 |
| F2 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.8683 / 5.8993 | 5.3693 / 5.3718 | -5.6355 | -5.7061 | 0.0706 |
| F2 | tur | 0.000% / 0.000% | 0.000% / 0.000% | 5.7972 / 6.0076 | 5.4440 / 5.5368 | -5.7722 | -5.8982 | 0.1260 |

### ZL3b — Sözlük modeli (keşifsel)

| F | Dil | D x/y | V x/y | CE2 D/V | CE3 D/V | V U | Sıfır ort. U | ΔU |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F1 | cum | 0.000% / 0.000% | 0.000% / 0.000% | 5.2564 / 5.2714 | 5.3569 / 5.3590 | -5.3152 | -5.3059 | -0.0093 |
| F1 | fin | 0.504% / 0.960% | 0.490% / 0.873% | 5.3003 / 5.2876 | 5.3189 / 5.3027 | -5.2679 | -5.2966 | 0.0288 |
| F1 | hun | 0.000% / 0.000% | 0.000% / 0.000% | 5.1504 / 5.1847 | 5.3655 / 5.3665 | -5.2756 | -5.3288 | 0.0532 |
| F1 | ita | 0.378% / 0.768% | 0.680% / 0.992% | 5.1907 / 5.1743 | 5.3582 / 5.3519 | -5.2297 | -5.3016 | 0.0720 |
| F1 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.2930 / 5.2861 | 5.3625 / 5.3609 | -5.3235 | -5.3045 | -0.0191 |
| F1 | oui | 0.000% / 0.000% | 0.000% / 0.000% | 5.2049 / 5.1880 | 5.3087 / 5.3031 | -5.2456 | -5.3100 | 0.0644 |
| F1 | tur | 1.310% / 1.222% | 0.759% / 1.151% | 5.2494 / 5.2287 | 5.3597 / 5.3610 | -5.2566 | -5.3119 | 0.0553 |
| F2 | cum | 0.187% / 0.244% | 0.111% / 0.198% | 5.2360 / 5.2952 | 5.3161 / 5.3303 | -5.3066 | -5.3350 | 0.0284 |
| F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.3052 / 5.3350 | 5.3634 / 5.3609 | -5.3480 | -5.3319 | -0.0161 |
| F2 | hun | 0.793% / 0.646% | 1.233% / 0.794% | 5.2685 / 5.2427 | 5.3369 / 5.3287 | -5.2451 | -5.3480 | 0.1028 |
| F2 | ita | 1.672% / 2.025% | 1.850% / 2.104% | 5.3241 / 5.3355 | 5.3556 / 5.3561 | -5.2667 | -5.3317 | 0.0650 |
| F2 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.1601 / 5.2348 | 5.2983 / 5.3203 | -5.2775 | -5.3416 | 0.0640 |
| F2 | oui | 0.000% / 0.000% | 0.000% / 0.000% | 5.2193 / 5.2471 | 5.3259 / 5.3337 | -5.2904 | -5.3421 | 0.0517 |
| F2 | tur | 2.562% / 1.798% | 3.494% / 2.541% | 5.1992 / 5.1989 | 5.3428 / 5.3387 | -5.1481 | -5.3440 | 0.1959 |

### v101 — Düzyazı modeli

| F | Dil | D x/y | V x/y | CE2 D/V | CE3 D/V | V U | Sıfır ort. U | ΔU |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F1 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.7570 / 5.8016 | 5.3502 / 5.3534 | -5.5775 | -5.6379 | 0.0603 |
| F1 | ita | 0.000% / 0.000% | 0.000% / 0.000% | 5.6164 / 5.6443 | 5.3810 / 5.3811 | -5.5127 | -5.6585 | 0.1458 |
| F1 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.6241 / 5.6624 | 5.3757 / 5.3794 | -5.5209 | -5.7021 | 0.1812 |
| F1 | tur | 0.000% / 0.000% | 0.000% / 0.000% | 6.1455 / 6.2858 | 5.3242 / 5.3804 | -5.8331 | -5.9172 | 0.0841 |
| F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.9592 / 5.9359 | 5.3673 / 5.3678 | -5.6519 | -5.7694 | 0.1176 |
| F2 | ita | 0.000% / 0.000% | 0.000% / 0.000% | 5.9391 / 5.9375 | 5.3806 / 5.3705 | -5.6540 | -5.7586 | 0.1046 |
| F2 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.9962 / 5.9458 | 5.3677 / 5.3685 | -5.6572 | -5.8070 | 0.1499 |
| F2 | tur | 0.083% / 0.072% | 0.016% / 0.031% | 5.9768 / 6.1593 | 5.4944 / 5.5144 | -5.8359 | -5.9899 | 0.1540 |

### v101 — Sözlük modeli (keşifsel)

| F | Dil | D x/y | V x/y | CE2 D/V | CE3 D/V | V U | Sıfır ort. U | ΔU |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F1 | cum | 0.511% / 0.072% | 0.212% / 0.125% | 5.2271 / 5.2497 | 5.3431 / 5.3576 | -5.2969 | -5.3274 | 0.0305 |
| F1 | fin | 0.104% / 0.131% | 0.147% / 0.187% | 5.2920 / 5.3154 | 5.3443 / 5.3447 | -5.3234 | -5.3054 | -0.0180 |
| F1 | hun | 0.004% / 0.012% | 0.000% / 0.000% | 5.3300 / 5.3611 | 5.3567 / 5.3557 | -5.3584 | -5.3245 | -0.0339 |
| F1 | ita | 0.000% / 0.000% | 0.000% / 0.000% | 5.2252 / 5.2093 | 5.3503 / 5.3514 | -5.2803 | -5.3108 | 0.0305 |
| F1 | lat | 0.008% / 0.024% | 0.000% / 0.000% | 5.2260 / 5.2228 | 5.3291 / 5.3377 | -5.2802 | -5.3272 | 0.0469 |
| F1 | oui | 0.004% / 0.012% | 0.000% / 0.000% | 5.2293 / 5.1975 | 5.3445 / 5.3464 | -5.2720 | -5.3314 | 0.0594 |
| F1 | tur | 0.191% / 0.286% | 0.065% / 0.094% | 5.2286 / 5.2114 | 5.3491 / 5.3501 | -5.2776 | -5.3350 | 0.0574 |
| F2 | cum | 0.000% / 0.000% | 0.000% / 0.000% | 5.3164 / 5.3579 | 5.3000 / 5.3277 | -5.3428 | -5.3539 | 0.0111 |
| F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.2399 / 5.3057 | 5.3544 / 5.3560 | -5.3308 | -5.3456 | 0.0147 |
| F2 | hun | 0.000% / 0.000% | 0.000% / 0.000% | 5.3117 / 5.2990 | 5.3558 / 5.3557 | -5.3274 | -5.3621 | 0.0347 |
| F2 | ita | 0.004% / 0.012% | 0.000% / 0.000% | 5.2874 / 5.3383 | 5.3622 / 5.3621 | -5.3502 | -5.3528 | 0.0026 |
| F2 | lat | 1.358% / 0.429% | 0.931% / 0.468% | 5.3517 / 5.3457 | 5.3497 / 5.3526 | -5.3212 | -5.3562 | 0.0350 |
| F2 | oui | 0.000% / 0.000% | 0.000% / 0.000% | 5.3213 / 5.3537 | 5.3574 / 5.3582 | -5.3560 | -5.3571 | 0.0011 |
| F2 | tur | 0.000% / 0.000% | 0.000% / 0.000% | 5.3391 / 5.3790 | 5.3139 / 5.3363 | -5.3577 | -5.3584 | 0.0007 |

## Birincil test ve karar (ZL3b düzyazı)

On eşlenik fiziksel V grubunda ortalama fayda farkının 1.024 tam işaret değişimi; eşitlikler üst kuyruğa dahil. Gerçek eksi 50 kontrolün ortalaması ve gerçek eksi aynı ailede diğer üç dilin ortalaması. Her iki karşılaştırmada pozitif fark ve 16 testte BH, Bonferroni geçişi; ayrıca tüm V'de x ve y kesin yüksek, CE2 kesin düşük olmalı. İşaret testi bağımsız, simetrik grup farklarına ve sabit kontrol kümesine koşulludur. 50 optimize sıfırın Monte Carlo sıra değeri ayrıca kaydedildi (en küçük p=1/51; 16 testlik Bonferroni için yetersiz çözünürlük).

| F | Dil | Karşılaştırma | Ort. ΔU | p | BH q | Bonferroni | Yön | Geçti |
|---|---|---|---:|---:|---:|---:|---|---|
| F1 | fin | sıfır | 0.0081 | 0.2266 | 0.4028 | 1.0000 | Hayır | False |
| F1 | fin | diğer | 0.1095 | 0.0010 | 0.0039 | 0.0156 | Hayır | False |
| F1 | ita | sıfır | 0.1018 | 0.0020 | 0.0052 | 0.0312 | Hayır | False |
| F1 | ita | diğer | 0.1887 | 0.0010 | 0.0039 | 0.0156 | Hayır | False |
| F1 | lat | sıfır | -0.0268 | 0.9902 | 1.0000 | 1.0000 | Hayır | False |
| F1 | lat | diğer | -0.0276 | 0.9766 | 1.0000 | 1.0000 | Hayır | False |
| F1 | tur | sıfır | -0.0049 | 0.5547 | 0.8875 | 1.0000 | Evet | Hayır |
| F1 | tur | diğer | -0.2706 | 1.0000 | 1.0000 | 1.0000 | Hayır | False |
| F2 | fin | sıfır | 0.3183 | 0.0010 | 0.0039 | 0.0156 | Hayır | False |
| F2 | fin | diğer | 0.3210 | 0.0020 | 0.0052 | 0.0312 | Hayır | False |
| F2 | ita | sıfır | 0.0311 | 0.0029 | 0.0067 | 0.0469 | Hayır | False |
| F2 | ita | diğer | -0.0544 | 0.9785 | 1.0000 | 1.0000 | Hayır | False |
| F2 | lat | sıfır | 0.0801 | 0.0010 | 0.0039 | 0.0156 | Hayır | False |
| F2 | lat | diğer | -0.0198 | 0.8066 | 1.0000 | 1.0000 | Hayır | False |
| F2 | tur | sıfır | 0.1029 | 0.0303 | 0.0605 | 0.4844 | Hayır | False |
| F2 | tur | diğer | -0.2468 | 0.9951 | 1.0000 | 1.0000 | Hayır | False |

Gerçek hücrelerin yalnız 13/44'ünde V'de pozitif kök eşleşmesi (D'de 17/44), 2.200 ayrı öğrenilmiş karışık hücrenin 950'sinde de V'de pozitif eşleşme vardı. Birincil düzyazı yarışında ZL3b V'de yalnız F1 Türkçe pozitif kök oranı verdi (%0,759 token, %1,151 tip). F2 Fince ve F1 İtalyanca iki düzeltilmiş fayda testini tek başlarına geçti; fakat V kök eşleşmeleri sıfır, zorunlu yön koşulu başarısız. Sözlük-modeli ZL3b F2 Türkçe %3,494 token / %2,541 tip eşleşmesine ulaştı; 221/6.326 token ve 64/2.519 kaynak tipidir. 50 karışık hücrede x ortalama/en yüksek %0,054/%0,648; y %0,040/%0,391; U=-5,1481, karışık ortalama -5,3440, en yüksek -5,3019. Aynı ailede diğer altı sözlüğün de betimsel önündedir. Sözlük modeli eşleştiği köklerle eğitildi, eşit ve bağımsız düzyazıyla değil. Keşifsel bulgu; birincil zafer veya düzeltilmiş istatistiksel kanıt değil.

**H0 korunur.** Betimsel V fayda birincileri ZL3b F2/fin (U=-5.4375); v101 F1/ita (U=-5.5127). Bunların yapısal görev için seçimi optimizasyon sonrasındadır, bağımsız dil doğrulaması değildir. v101 ve yedi dilli sözlük yarışı keşifseldir, birincil başarısızlığı telafi edemez.

## Panel B ikincil değerlendirme (düzyazı yarışı)

| Source | F | Dil | D x/y | V x/y |
|---|---|---|---:|---:|
| ZL3b | F1 | fin | 0.000% / 0.000% | 0.000% / 0.000% |
| ZL3b | F1 | ita | 0.000% / 0.000% | 0.000% / 0.000% |
| ZL3b | F1 | lat | 0.000% / 0.000% | 0.000% / 0.000% |
| ZL3b | F1 | tur | 0.020% / 0.017% | 0.000% / 0.000% |
| ZL3b | F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% |
| ZL3b | F2 | ita | 0.008% / 0.035% | 0.016% / 0.040% |
| ZL3b | F2 | lat | 0.000% / 0.000% | 0.000% / 0.000% |
| ZL3b | F2 | tur | 0.004% / 0.017% | 0.000% / 0.000% |
| v101 | F1 | fin | 0.000% / 0.000% | 0.000% / 0.000% |
| v101 | F1 | ita | 0.000% / 0.000% | 0.000% / 0.000% |
| v101 | F1 | lat | 0.141% / 0.119% | 0.082% / 0.094% |
| v101 | F1 | tur | 0.033% / 0.048% | 0.033% / 0.031% |
| v101 | F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% |
| v101 | F2 | ita | 0.000% / 0.000% | 0.000% / 0.000% |
| v101 | F2 | lat | 0.000% / 0.000% | 0.000% / 0.000% |
| v101 | F2 | tur | 0.083% / 0.072% | 0.016% / 0.031% |

Mevcut diğer B ölçümleri karşılaştırma CSV'de. Optimizasyona girmez.

## Yapısal kararlılık

D'de kök eşleşti/eşleşmedi öğren; V'de orijinal tekrar şekli, uzunluk, farklı işaret sayısı, uç eşitliği ve bitişik tekrar sayısından tahmin et. BlindPrediction altın etiketi çıkarır, eşlenen sözcük veya kök tahmin alanı değildir. Ayrı kiracılar. NullReferenceEngine tam alan belleğidir, canlı BECDA başarısı değildir. Kapsam ve puanlanan doğruluk farklıdır. Çoğunluk tabanı tüm V'ye aittir; sınıf dengesizliği alt tabloyla görülür.

| Kaynak | Hücre | D öğrenme | V kayıt | Puanlanan | Kapsam | Doğru | Puanlanan doğruluk | Tüm V çoğunluk | Hata |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | ZL3b-00-F2-prose-fin | 24588 | 6326 | 6028 | 95.289% | 6028 | 100.000% | 100.000% | 0 |
| v101 | v101-00-F1-prose-ita | 24088 | 6123 | 5896 | 96.293% | 5896 | 100.000% | 100.000% | 0 |

| Kaynak | Sınıf | N | Puanlanan | Doğru | Çekimser |
|---|---|---:|---:|---:|---:|
| ZL3b | no-match | 6326 | 6028 | 6028 | 298 |
| v101 | no-match | 6123 | 5896 | 5896 | 227 |

**Tek sınıflı görev:** Seçilen iki düzyazı eşlemesinin D ve V kök eşleşmeleri sıfır. Altın etiketlerin tamamı eşleşmedi. Puanlanan doğruluk %100, çoğunluk tabanı da %100; pozitif sınıf olmadığından pratik ayırma yeteneği ölçülemedi. Kapsam tek başına yapısal kararlılık kanıtı değil.

Her eşlemenin tüm başlangıç ve önerileri (kabul/red dahil) özel sıkıştırılmış JSONL izinde, sayaç ve özet ile dondurulmuş eşlemesi açık JSON'da. Kiracı defterleri yerelde; manifestler, karar yolları ve tam replay doğrulaması summary.json içinde. Canlı BECDA başlatılmadı. Yerel HTTP mock CLI motorunu ve kör Record–Replay'i sınadı.

## Yeniden üretim

```sh
PYTHONHASHSEED=17 python -B experiments/exp08_v8_1_mapping/run.py --workers 20
PYTHONHASHSEED=901 python -B experiments/exp08_v8_1_mapping/run.py --workers 16 --out EXTERNAL_OUTPUT --ledgers EXTERNAL_LEDGERS
python -B -m pytest -q tests
```
```sh
python -B experiments/exp08_v8_1_mapping/run.py --engine becda --becda-url http://127.0.0.1:8085 --becda-key-env BECDA_API_KEY --semantic-env YOUR_FLAG_NAME --run-id fresh-id --out EXTERNAL_OUTPUT --ledgers EXTERNAL_LEDGERS
```

Canlı koşu için semantik katman kapalı, yeni dış çıktı dizini ve koşu kimliği gerekli. Özel izleri korumak için depo dışında yeni defter dizini verilir. Özel terim dosyasıyla hijyen dahil 133 test ve 247 alt test, ayrı sonuç kanıtı testi de geçti (toplam 134). İkinci tam yeniden üretim sürüyor.

[Özet](../../results/v8_1_mapping/summary.json) · [Karşılaştırma](../../results/v8_1_mapping/mapping_comparison.csv) · [Dondurulmuş eşlemeler](../../results/v8_1_mapping/learned_mappings.json) · [Kontroller](../../results/v8_1_mapping/generalization_controls.csv) · [Testler](../../tests/test_v8_1_mapping.py)
