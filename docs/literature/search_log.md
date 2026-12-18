# Search and screening log

16 December 2026 · H009 · P1.2 · Targeted scoping review

For the latest inventory see [H024](#h024--rail-cross-level). The H009 and H010 entries retain the evidence available at each stage.

## Retrieval and limits

The [original goals](../research/research_scope_and_undermind_prompts.md#7-undermind-search-prompts) describe the evidence sought. [U01](https://app.undermind.ai/projects/4b4c98ea-6841-4d68-bb9f-29be54eaee39?path=/UAV%20touchdown%20on%20isolated%20vehicle%20platforms%20U01) used the original English goal in Undermind deep search. U02–U11 used separate adaptations for the semantic search interface. Their query text below simulates relevant abstracts and makes no finding. X0–X2 are follow-up searches. C1–C5 follow backward or forward links ranked by similarity to the query. No publication-year, journal, citation or PDF filter was applied. One additional attempt to run U04 with its original goal as a deep search did not start because the free quota was exhausted. Only its semantic run is counted.

- [Undermind results](undermind_hits.csv) preserve the 241 returned positions as 213 workspace keys with search memberships. These are retrieval counts. Distinct keys can still represent duplicate publications. Key Han27 carries a future year and was set aside.
- Titles guided selection. Preference went to a moving support, a physical change at the receiving surface, controlled drop data, event detection, or measurements that address a named uncertainty. Pure tracking, payload isolation, unrelated crashes and non-landing designs were deprioritized. Kan24 is a documented exclusion. Unselected titles have no implied full-text assessment.
- [Index](../../reference_papers/index.csv) contains 33 selected records including 19 matching the above keys and 14 additional records. DOI lookups in Undermind also supplied keys for web discoveries. Match by DOI first, otherwise by normalized title and author. Retain one version for extraction. Si24 and Mob24 are distinct publications with overlapping authors. Their independence as experiments is unverified.
- Of 33 records, 21 have [local PDF checksums](../../reference_papers/SHA256SUMS), two have accessible online articles, one is a publisher preview, eight are abstracts including the exclusion, and one is a utility model. Twelve core texts received close reading and eleven other full documents were consulted by relevant section. [Evidence](evidence.csv) separates comparisons, settings and access levels. No pooled effect estimate.
- The DOI handle check passed for all 28 DOI entries. Crossref supplied titles for 25. Ste26 and Jin21 were checked on the PDFs, Wan18c against the Undermind record only. Five other items have source URLs. A registered DOI establishes identity only. Ton00 and Qu98 need original publication verification.
- Editions matter. Zha18e uses the repository manuscript with 2018 metadata for the 2019 journal issue. Tun25 uses the 2026 issue following online publication in 2025. Bar22 is the retrieved preprint under its own title. Ser22 uses proof pagination. Match the article by identifier, then use the listed edition for locators.

## Undermind queries

| ID | Mode | Seed keys | Page limit | Returned | Submitted wording or pointer | Screening note |
| --- | --- | --- | ---: | ---: | --- | --- |
| U01 | deep |  | 50 | 34 | Original paragraph from §7 U01, unchanged | Direct matches and limitations in review §§1–2 |
| U02 | semantic |  | 10 | 10 | Instrumented drop tests of multirotor UAV landing gear measured the ground reaction force, landing gear deflection and fuselage acceleration. Experimental time histories at different sink speeds were compared with a dynamic model. | Gear and drop evidence in Ni22, supplemented by Jo21 and Cri20 |
| U03 | semantic |  | 10 | 10 | Helicopter touchdown dynamics on a moving ship deck were simulated at different heave phases. Relative sink velocity, landing gear loads and fuselage acceleration were calculated at landing. | Sta19 covers speed. Ste26 adds controlled heave |
| U04 | semantic |  | 10 | 10 | Impact on a spring supported movable platform by a falling mass was compared with impact on a rigid support. Mass ratio and target damping affect the peak impact force and rebound. | Bar22 covers termination. Lop98 added by web for plate feedback |
| U05 | semantic |  | 10 | 10 | The shock response and harmonic vibration transmissibility of a passive vibration isolator are compared. The peak transmitted force during transient impact is evaluated for different damping ratios. | Led20 and follow-up Son21b |
| U06 | semantic |  | 10 | 10 | Field measurements of vertical carbody acceleration in high speed trains at different operating speeds were analyzed. Power spectral density and the measurement positions inside the vehicle are presented. | Dum14b plus web field tests |
| U07 | semantic |  | 10 | 10 | Landing gear rebound and secondary impacts following aircraft touchdown were investigated using drop tests. Landing gear bottoming and subsequent loss of contact affect the peak landing load. | Ni22 and Mob24 via cross-search. No direct whole-event pair |
| U08 | semantic |  | 10 | 10 | Nonlinear contact stiffness and damping were identified from drop tests of aircraft landing gear. Experimental and simulated ground reaction forces and shock absorber stroke were compared. | Liu24f plus Jo21 from web |
| U09 | semantic |  | 10 | 10 | Numerical integration methods for repeated impact and grazing contact events were compared. Time step convergence and contact force accuracy were assessed in a benchmark problem. | Ser22 recovered by title on the web |
| U10 | semantic |  | 10 | 10 | A harmonically forced impact oscillator exhibits grazing bifurcations and changes in the number of impacts. Parameter maps and phase diagrams were constructed to identify the transitions. | Weg00 on grazing. No continuous phase guarantee |
| U11 | semantic |  | 10 | 10 | Dynamic similarity and scaling laws for aircraft landing gear were derived by dimensional analysis. Drop tests on scaled models were compared to the full scale landing impact response. | Wan18c abstract supplemented by Jin21 and Gao22 |
| X0 | semantic |  | 15 | 15 | The landing platform mounted on an unmanned ground vehicle cushions the landing impact of the UAV. Compliant landing with the Stewart platform reduces the peak contact force compared with rigid landing. | Stewart platform and compliant landing, Qiu24 lead |
| X1 | semantic |  | 15 | 15 | A passive vibration isolation device for the vehicle mounted UAV landing platform attenuates road disturbances. Springs and dampers in the receiving platform reduce touchdown impact loads. | Vehicle isolation and payload false positives including Kan24 |
| X2 | semantic |  | 15 | 15 | The coupling between landing gear and flexible deck modifies the dynamic landing loads. The influence of deck flexibility and ship heave motion on the impact force is analyzed. | Moving ship and flexible deck, Ton00 and Qu98 leads |
| C1 | citations | Zha18e Ni22 | 10 | 10 | Landing impact loads are compared between compliant and rigid landing surfaces. Deck flexibility and support motion alter the aircraft landing gear response. | Aircraft compliance and origami gear. No matched passive pad selected |
| C2 | references | Zha18e Ste26 | 10 | 10 | Landing impact loads are compared between compliant and rigid landing surfaces. Deck flexibility and support motion alter the aircraft landing gear response. | Control and dynamic gear including Leo21 |
| C3 | citations | Ton00 Qu98 Pen96 | 10 | 2 | Landing impact loads are compared between compliant and rigid landing surfaces. Deck flexibility and support motion alter the aircraft landing gear response. | Two model-reduction leads, no new load comparison retained |
| C4 | citations | Qiu24 Si24 Mob24 | 20 | 20 | A compliant landing platform reduces impact loads acting on a multirotor or helicopter. The platform responds to touchdown reaction on a moving vehicle. | Mostly control and stabilization. No new matched passive comparison retained |
| C5 | references | Qiu24 Si24 Mob24 | 20 | 20 | A compliant landing platform reduces impact loads acting on a multirotor or helicopter. The platform responds to touchdown reaction on a moving vehicle. | Related decks, approach and gear. No new matched passive comparison retained |

## Supplementary search and access

The web search used English and Chinese strings, with no date restriction. The 35 query groups below include 74 strings. Numbering skips direct page opens. W18 and W27 concern access only. Web rankings can change and overlap, so these searches have no combined denominator. Index entries and precise passages are the retained evidence. No claim of a systematic or exhaustive review is made.

| Groups | Finding and follow-up |
| --- | --- |
| W1–W6, W9, W12, W17, W20–W23, W25–W26, W28, W39–W40 | Publisher pages, Chinese journal PDFs, repository material and device disclosures. W2 led to Si24 and W1/W21 to Mob24 beyond the U01 report. W25 located the Qiu24 preview. Check its complete mount comparisons next. |
| W7, W10–W11, W16, W33–W34, W38, W41, W43 | Flexible decks and mechanical analogues. Lop98 captures feedback. Tong and Qu remain leads. |
| W8, W13–W15, W32, W35 | Numerical checks, rail measurements, scaling and drop comparisons. The Chinese scale tests complement the empirical-similitude abstract. No lab-to-vehicle transfer is established. |

The public searches included arXiv, university repositories, publisher pages and journal sites, plus Google Patents. Journal and repository copies replace timed-out Undermind transfers for Ni22, Liu24f and Led20. Partial copies of Kim10, Lee12b and Son23c were not archived. No claims rely on them. Qiu24 was readable in a ScienceDirect preview only. Direct PDF retrieval failed for Mob24 and Tun25, but their journal PDF text and HTML sections respectively could be consulted online. The Mob24 figure image could not be rendered, so the reported figures come from the text. The library page timed out before institutional authentication. No authenticated database search was completed. Further checks should target Chinese dissertations, full Qiu24, the original deck studies and new citations of Si24 and Mob24.

The literature-review workflow was informed by [Kassis et al. (2026), Scientific Agent Skills, arXiv v2](https://arxiv.org/abs/2609.00065). Its DOI verifier was used as a secondary identifier check. The scientific evidence comes from the indexed papers.

## Web query strings

#### W1

- `UAV "landing platform" shock absorbing vibration isolation impact force compliant platform drone experimental landing pad`
- `无人机 着陆 减震平台 缓冲 降落平台 冲击力 隔振 起降平台 试验`
- `UAV "landing pad" shock absorbing impact energy absorbing landing platform experiments force vibration`

#### W2

- `"landing platform" "impact force" UAV damping landing platform vibration floating platform landing impact pad multirotor load`
- `"landing pad" drone shock mitigation compliant landing surface drop test landing platform stiffness damper landing pad UAV`

#### W3

- `ship deck heave helicopter landing gear deck motion impact landing load deck phase site:mdpi.com OR site:ntrs.nasa.gov OR filetype:pdf`
- `helicopter "deck" "landing loads" heave helicopter landing dynamics simulation phase touch down landing gear response`

#### W4

- `UAV landing gear drop test ground reaction force numerical multirotor acceleration landing force experimental site:mdpi.com OR site:arxiv.org`
- `drone landing drop test UAV landing gear ground reaction force measured multirotor shock absorber high speed impact landing pad site:arxiv.org`

#### W5

- `无人机 车载起降平台 隔振 缓冲 着陆冲击 动力学 起降平台 减震 装置 车载 论文`
- `"无人机" 着舰 着陆冲击 甲板 升沉 起落架 载荷 动力学 起落架 振动平台`

#### W6

- `"Impact-Aware Model Predictive Control for UAV Landing on a Heaving Platform"`
- `"Simulation-Based Analysis of Multirotor" ground landing multirotor pdf landing vehicle thesis landings`
- `"Friction Shock Absorbers and Reverse Thrust" multirotor pdf`

#### W7

- `"landing loads" aircraft "moving ships" flexible deck landing response vibration impact loads equation`
- `"flight deck" coupled system aircraft ship landing flexible impact dynamics load spring deck flexible landing force`
- `舰载机 着舰冲击 柔性甲板 刚性甲板 对比 耦合 振动 冲击载荷 起落架 着陆 平台`

#### W8

- `"Shock and harmonic response" UAV landing gear pdf shock isolation response Son`
- `"Application analysis of time stepping methods for impact problems" pdf`
- `"Analysis of radio controlled airplane landing gear" pdf "similitude"`

#### W9

- `"Vibration" "landing platform" UAV vibration isolation mobile base landing shock absorber vehicle "landing platform" -patent`
- `"无人机起降平台" 车载 隔振 动力学 无人机 减振 路面 车载无人机 论文 -专利`
- `无人机 车载平台 着陆缓冲机构 隔振 车载起降平台 振动控制 动力学仿真 着陆载荷`

#### W10

- `"landing loads of an aircraft on moving ships" flight deck Qu dynamic response pdf`
- `"flexible deck" aircraft landing impact peak force landing gear dynamic flexible rigid ship deck impact loads "landing"`

#### W11

- `"落震" "甲板" 柔性 起落架 着舰 甲板变形 耦合 着舰载荷 屈`
- `"起落架" "甲板弹性" 着舰冲击 舰载机 甲板 刚性 变形 着舰载荷 动态响应`

#### W12

- `"touchdown" "flexible" "landing platform" compliant UAV -patents compliant surfaces landing energy platform deformable drone`
- `"landing platform" "impact" reduction shock pad design platform drone passive springs landing surface "impact" absorbing -patents -site:patents.google.com`

#### W13

- `"Dynamic Scaling" landing gear strut Clark oleo pneumatic pdf scale model`
- `"empirical similitude" landing gear Wang repository Texas drop test`

#### W14

- `"vertical" "carbody" high speed train "measured" acceleration spectra floor vertical vibration accelerometers test China site:mdpi.com high speed railway carbody vibration`

#### W15

- `"Shock response of a two-stage vibration isolation system" filetype:pdf`
- `"Grazing impact oscillations" Weger filetype:pdf`
- `"on the critical points" Dumitriu pdf railway`

#### W16

- `"impact force" "flexible" "landing surface" landing stiffness soft surface landing ground reaction forces human mechanical model drop landing damped surface elastic comparison`
- `"spring-supported" "impact force" falling mass platform analytical vibration isolated target damping impact absorber landing platform compliant base drop experiment`

#### W17

- `"A Study on the Effect of Structural Compliance Placing" pdf`
- `"Garlow" Georgia tech modeling multirotor ground vehicle landings landing gear thesis site:gatech.edu`
- `"impedance-based control" soft uav ground robot Kalinov force pdf download`

#### W18

- `"西南交通大学" 图书馆 数据库 校外访问 统一身份认证 电子期刊 site:swjtu.edu.cn`

#### W20

- `"Stewart" "landing impact" force UAV compliant landing platform damping Jinge Si platform impact force peak`
- `"landing platform" "compliant landing" UAV impedance control landing impact force Stewart platform contact force vehicle damping shock`

#### W21

- `"无人机" "承接平台" 冲击力 柔顺 着陆控制 汪首坤 缓冲平台 着陆冲击 减振 被动 柔顺降落`
- `"无人机" "被动柔顺" 着陆平台 起降 冲击力 柔顺 控制 车载 司金阁`

#### W22

- `"无人机" "车载" 起降平台 被动 隔振 机巢 减振 试验 -patents 车载式无人机减振平台 论文`
- `"vehicle-mounted" UAV "vibration isolation" docking station vibration isolation UAV nest mobile vehicle attenuation landing platform mounting vibration isolation`

#### W23

- `"compliant landing" "UAV" "platform" stiffness impact rigid "landing platform" platform cushioning comparison rigid compliant rebound passive landing platform shock absorber force air-ground collaboration vehicle landing robotic platform`

#### W25

- `"Modeling and analysis of landing collision dynamics for an active helideck" pdf Qiu landing damping 117107`
- `"landing impact" "active helideck" landing collision passive platform shipboard landing forces stiffness wave passive isolator deck comparison`
- `Stewart platform helicopter offshore landing impact landing force active passive helideck dynamics landing compliance damping touchdown load ship Qiu contact experiment`

#### W26

- `"无人机移动自主回收着陆原理及控制方法" site:qikan.cmes.org OR site:sciengine.com OR site:cnki.net`
- `"舰载直升机" "着舰碰撞"  主动 稳定 平台 减振 着舰冲击 邱 论文 被动 减震平台`

#### W27

- `西南交通大学 图书馆 数据库 Elsevier ScienceDirect 校外访问 CARSI 登录 图书馆 电子资源 西南交大 图书馆 网站`

#### W28

- `"Design and Experiment of a Passive Vibration Isolator" "UAV" landing payload`
- `"landing impact" "active helideck" ship helicopter impact forces simulation platform landing impact coupled landings ship sea wave phd free pdf`

#### W32

- `"landing gear" "dynamic similarity" scaled "drop test" similarity scaling experimental aircraft reduced model landing gear shock strut scale model "landing gear" -patent`
- `"landing gear" "similitude" experimental test impact landing gear subscale aircraft landing gear pdf drop tests validation flexible gear RC plane`
- `"landing gear" impact dynamic similarity lunar lander scale drop test similarity landing gear simulated gravity model experiment`

#### W33

- `"landing" "spring-mounted" "platform" vertical impact vibrating table bouncing ball plate of finite mass vibration absorber dynamics experiment impact loading compliant support`
- `"bouncing ball" "finite mass" vibrating table oscillating impact table dynamics feedback spring damper ball plate impact oscillator bouncing table mass spring experiment reaction`

#### W34

- `"shock" "impact force" energy harvesting compliant platform jump land drone springs controlled landing impact force reduction platform dampers impact landing force platform -patent`
- `robot jumping "landing on a compliant" compliant ground impact load soft ground transient impact force landing terrain stiffness damping experimental leg force robotics`

#### W35

- `"An Investigation of Classical Dynamic Scaling" landing gear reports air force pdf landing gear scaling techniques scaled strut aircraft landing gear experimental`
- `起落架 落震 缩比试验 动力相似 缩比模型 弹性 起落装置 着陆缓冲 相似准则 论文`

#### W38

- `"vibrating table" bouncing "finite mass" table dynamic interaction shaker ball coupled dynamics table impact elastic oscillating base bouncing dynamics impact damper PDF`
- `"two-degree-of-freedom" "bouncing ball" oscillating plate mass moving support impact ball oscillator impact damper sinusoidal excitation mass table dynamics ball plate impact feedback vibration shaker`

#### W39

- `"landing impact" "platform" vibration isolation landing UAV "landing impact force" platform UAV landing compliant dampers shock absorption Stewart site:arxiv.org OR site:openreview.net`
- `"impact force" drone "landing platform" passive impedance response motion impact landing pad site:ieeexplore.ieee.org OR site:sciencedirect.com OR site:link.springer.com`

#### W40

- `"shock response" "landing gear" "air damper" son 1905231 full text pdf site:doaj.org OR site:econstor.eu OR site:researchgate.net OR site:tandfonline.com`
- `"无人机移动自主回收" "缓冲" 弹簧 承接 被动缓冲 承接 动力学 司金戈 博士论文 车载平台 着陆冲击 减振`

#### W41

- `spring damper isolated table "bouncing ball" "mass ratio" finite mass nonlinear impact coupled mass table "impact" spring damper moving table ball impact mass spring supported table energy transfer landing impact collision spring plate`
- `"bouncing ball" "finite mass" "plate" bouncing ball vibrated table feedback energy transfer mass ratio restitution coupling flexible beam site:arxiv.org OR site:sciencedirect.com OR site:link.springer.com`

#### W43

- `"Energy conservation and chaos in the gravitationally driven Fermi oscillator" doi 892 American journal of physics`

## H010 — Library access check

16 December 2026. The signed-in Southwest Jiaotong University unified library search for `Modeling and analysis of landing collision dynamics for an active helideck based on the Stewart platform` returned one electronic holding matching the DOI. The ScienceDirect journal link showed [full text access](https://www.sciencedirect.com/science/article/pii/S002980182400444X), sections 1–5 and the article PDF link. The browser timed out after the PDF action. No new project PDF was verified. Other subscriptions remain unchecked. The student will handle downloads using the [checklist](download_checklist.md). The H009 extraction for Qiu24 still relies on its preview.

## H011 — Student-supplied PDFs

16 December 2026. Six complete local files were checked against the printed title and DOI, page count, readable text on each page and PDF end marker. Qiu24 has 15 PDF pages, Gar24 21, Leo21 19, Son21b 17 including a cover, Son23c 13 and Tun25 23. The file initially labeled Wan18c matched Son21b. The student requested the rename to [Son21b.pdf](../../reference_papers/Son21b.pdf). Its SHA-256 digest was unchanged. The Wang thesis remains outstanding.

The [index](../../reference_papers/index.csv) now covers 34 items. The [manifest](../../reference_papers/SHA256SUMS) covers 27 distinct local PDFs. Mob24 was read online, four papers remain at abstract level, Kan24 is an excluded abstract and one record is a utility model. Of the 28 full texts, 14 received close reading and 14 were used for specific sections. The [evidence table](evidence.csv) has 42 rows. H009 access limits on Qiu24, Gar24, Leo21, Son21b, Son23c and Tun25 have been resolved for these editions.

Son23c was promoted from U02 after the full paper became available. Its printed DOI is recorded separately from the 28 handle checks at H009. Only its selection flag changed in [Undermind results](undermind_hits.csv). The selected count there increased from 19 to 20. Search membership and the 241 positions across 213 keys are unchanged. No new search was run. See the [remaining items](download_checklist.md) and [overlap assessment](review.md#1-where-the-contribution-could-lie).

## H012 — Ship motion and recovery

16–17 December 2026, Shanghai time. Targeted follow-up to H011. [Ship motion findings](../research/ship_motion.md) · [Remaining papers](download_checklist.md) · [Evidence](evidence.csv)

Screened extracted text from all 27 H011 PDFs for ship, vessel, deck, wave, sea, heave, seakeeping, JONSWAP, RAO and related terms. Read relevant passages of Qiu24, Leo21 and Ste26. Checked figures and equations on rendered pages where needed because some fonts complicated extraction. This was a focused recheck. Mob24 had been read online. Ton00 and Qu98 remain abstract-level leads for deck flexibility.

### New searches

[Undermind](https://app.undermind.ai/projects/4b4c98ea-6841-4d68-bb9f-29be54eaee39) semantic searches, first page, no filters. The wording below is search input. [Titles and ranks](ship_search_hits.csv) cover 35 positions and 35 distinct keys. Five keys are in the updated index, including Ste26. A separate metadata check on He16, Zha21l, Kol03, Sha20d, Tut75, Dia11, Ros21, Kim16b and Lin06c found no full texts on this service. S3 extends the earlier U04 semantic search. No further quota-dependent deep search ran.

| Run | Limit | Query | Screening outcome |
| --- | ---: | --- | --- |
| S1 | 15 | Ship motions for UAV landing are simulated in irregular waves using response amplitude operators and a wave spectrum. Heave, roll and pitch are transformed to obtain the vertical displacement and velocity at the landing pad. | Ngu23 and Dua26 for vessel response and comparison limits. Yoo14 and Wan24m remain method leads. |
| S2 | 10 | The landing pad is passively suspended on springs and dampers to mitigate impact loads when an unmanned aerial vehicle lands on a moving vessel. We compare rigid and compliant mounts and report airframe acceleration, contact force, rebound and repeated impacts. | Nev26 for active compensation. Ste26 already indexed. |
| S3 | 10 | A vibrating support plate with finite mass is excited at the base through a spring and damper. A falling mass impacts the plate, causing coupled motion and multiple impacts, and the peak force is compared to a rigidly mounted support at different phases. | Hon04 for a compliant receiving plate. |

Web searches included original titles from the checklist and the following terms. No date filters. The results overlap.

- `"Landing loads of an aircraft on moving ships" "1743"` and `"Landing Loads of an Aircraft on Moving Ships" IMAC Proceedings pdf sem conference 2000 archives`
- `"ZGZC199804008" 飞机 甲板 中国造船 1998` and `"瞿祖清" "甲板" 姚熊亮 飞机 1998 舰载机 飞行甲板 耦合 凝聚`
- `"支腿式着陆装置运载器缩比模型相似性分析" pdf` and `"Philip Hua Wang" landing gear "similitude" Texas ScholarWorks pdf 2152/72451`
- `ship motion RAO maritime landing UAV wave spectrum open source matlab supply vessel heave pitch displacement deck response phase time history` and `site:mic-journal.no overview Marine Systems Simulator Perez 2006 motion RAO simulation MATLAB MSS supply ship frequency pdf`
- `site:github.com/cybergalactic/MSS supply vessel RAO vessel motion demo waves MATLAB waveResponse vessel2 seakeeping` and `"Sea Wave Modeling Analysis" "Shipboard Landing" Yoo pdf`

Qiu24 p. 15 led to Per06. Checked the [MSS source](https://github.com/cybergalactic/MSS/tree/5c737f2a15a87ca3f6454783d24288ef37b5c88a) and the MAT file at the revision recorded in the [data inspection](../research/ship_motion.md#reproducible-candidate-data). This check covered data fields, shapes, finite entries and implementation conventions. No MATLAB model was executed.

### Access and identification

- Queried Crossref `/works` with the full Ton00 or Qu98 English title as `query.title`, `query.author=Qu`, `rows=5`. Neither first page contained a matching title. OpenAlex `/works?filter=title.search:<title>&per_page=5` returned one matching record for each. Semantic Scholar pages returned no usable content and both Graph API paper lookups returned HTTP 429 on retry.
- Ton00 appears in [IMAC-XVIII](https://www.gbv.de/dms/tib-ub-hannover/313070512.pdf#page=23), cover and contents PDF p. 23, paper 9 starting on 1743. The next entry starts on 1748. [OpenAlex W1620556352](https://openalex.org/W1620556352) links to 2000SPIE.4062.1743T but gives different expanded names from Undermind. Use the printed initials. The ADS route returned HTTP 405.
- [Qu98 metadata](https://openalex.org/W2388152434) identifies Shipbuilding of China and a [CNKI locator](https://oversea.cnki.net/kcms/detail/detail.aspx?dbcode=CJFD&filename=ZGZC199804008). The link redirected to a generic page. Author spelling differs between records. Treat the venue as provisional.
- For Wan18c, [DataCite](https://api.datacite.org/dois/10.15781/T26H4DB3H) confirms Philip Hua Wang, University of Texas at Austin, 2018. OpenAlex DOI lookup identified [W2913420129](https://openalex.org/W2913420129). The repository handle, metadata and direct PDF returned HTTP 403. OpenAlex content for this thesis and Gao22 required a key (401).
- For Gao22, Crossref and the [journal record](https://qikan.cmes.org/jxgcxb/CN/10.3901/JME.2022.22.360) identify vol. 58(22), pp. 360–368. Undermind maps this DOI to Sim22. PDF requests for Gao22 and Mob24 returned 403. Legacy journal routes timed out or returned no body. Browser access timed out. OpenAlex DOI lookups W4375842862 and W4417478192 yielded no usable copy. Undermind reported no downloadable PDF for these two, Ton00, Qu98 or Wan18c. Recheck via a library holding or supplied copy. The prior online reading of Mob24 remains usable.
- Resumed interrupted Undermind open PDF transfers for Kim10 and Ngu23 and checked final byte counts. Lee12b and Hon04 came from J-STAGE. Per06 came from the journal. Dua26 and Nev26 came from arXiv. Crossref `/works/{doi}` identified Per06, Ngu23, Hon04, Kim10 and Lee12b. The arXiv titles were checked for the two preprints. A separate exploratory Yoo14 request timed out.

The seven accepted PDFs have 17 (Per06), 14 (Ngu23), 28 (Dua26), 5 (Nev26), 2 (Hon04), 6 (Kim10) and 10 (Lee12b) pages. Each has extractable text on every page and an end marker. Checked titles, identifiers and distinct SHA-256 hashes. Kim10 is a measurement lead and Lee12b is excluded from the marine analysis. Their U07 and U06 memberships remain in [the earlier results](undermind_hits.csv), with 22 keys now in the index. Total holdings now comprise 41 indexed items, 34 local PDFs and 52 evidence rows.

## H014 — X500 hardware and drop evidence

17 December 2026 · Focused follow-up to [H013](../RESEARCH_LOG.md#h013). The student chose X500 v2. Sought a matching aircraft drop with traceable acceleration, support force, compression or rebound.

**G1.** Undermind global semantic search, first 22 positions, no filters. Query supplied to the retrieval tool as a hypothetical abstract.

> A passively compliant four-legged landing gear was fitted to a quadrotor UAV and characterized by vertical drop tests onto a rigid surface. Landing speed, impact acceleration and force histories were measured to identify the equivalent stiffness and damping of the legs and validate the touchdown and rebound model.

Returned keys in order were Bak13, Ni22, Leo21b, Leo26, Son16, Sto18, Son17, Sar18, Nag12, Boi20, Cul12, Dur26, Iku21, Miy11, Her68, Zha18e, Cab23, Ram25, Che17b, Che21g, Hyu25, Luo19.

The [earlier search table](undermind_hits.csv) retains its original search memberships and now marks Ram25 selected. It had already appeared in U01 and C1. No G1 positions were added to the historical counts. Checked metadata for Gar24, Zha18e, Son21b, Tun25, Ram25, Bak13 and Leo26. The service reported a free usage limit after the result card. The [drop comparison](../research/drop_references.md) uses the original documents.

**Hardware and access checks.** Web queries combined Holybro X500 v2 with landing gear assembly, Garlow, contact, impact, drop tests, stiffness and damping. The [manufacturer specification](https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2) and [PX4 v1.17 assembly instructions](https://docs.px4.io/v1.17/en/frames_multicopter/holybro_x500v2_pixhawk6c#landing-gear) identify a tube and crossbar construction. Neither supplies calibrated axial leg properties. A Georgia Tech repository query for Garlow timed out twice. No force-resolved drop of the selected configuration was recovered. This does not establish absence.

**Retrieval.** Searched the Ram25 title and checked the [TU Delft record](https://repository.tudelft.nl/record/uuid:ff6b3500-b7f7-4ebc-a5d5-f15043760c3b), [PDF](https://repository.tudelft.nl/file/File_1d3c3ae8-bbc3-49da-a470-07c94c81e44f) and [manufacturing README](https://github.com/BioMorphic-Intelligence-Lab/Twisted-Tower-Origami-Landing-Gear). The initial 30-second transfer was incomplete. Archived only the complete 2,982,377-byte retry. Verified the title, DOI, eight readable pages including two front pages, end marker and distinct SHA-256. Preserve the repository use notice for this personal research copy. No raw drop histories were recovered from the cited README. No thesis simulation was performed.

## H023 · Rail excitation

17 December 2026. Targeted extension of U06. Reopened Dum14b, Che25b and Lee12b after the carrier scope changed. Searched in English and Chinese for passenger car primary and secondary suspension factors, bogie pitch, vertical irregularity PSD, cross-level, Chinese high-speed ballastless track and UAV rail coordination. Inspection and tracking references alone did not establish a matched touchdown experiment. This was not an exhaustive novelty review.

Retrieved [Dum23](../../reference_papers/Dum23.pdf) from MDPI, [Xin26](../../reference_papers/Xin26.pdf) from Springer and [Xie24](../../reference_papers/Xie24.pdf) from White Rose. Local files contain 24, 15 and 31 pages respectively. Identifiers and original download URLs appear in the [index](../../reference_papers/index.csv). A secondary search excerpt used 0.019748 and called the mean the median. Direct inspection of Xin26 Tables 1–3 and Xie24 Table 3 supports 0.019784 and the mean. The standard itself was not inspected. See the [review](../research/rail_motion.md).

The [evidence table](evidence.csv) contains 70 observations for 45 indexed records. The [manifest](../../reference_papers/SHA256SUMS) covers 38 PDFs. The earlier ship-era Lee12b exclusion is preserved in the old evidence row. The current use concerns track reconstruction only.

## H024 · Rail cross level

17 December 2026. Focused U06 follow-up on cross level, twist, cant, straight-track carbody roll rate, gyroscope measurements and lateral–roll response. English and Chinese searches included high-speed train field tests. Rechecked [Xin26](../../reference_papers/Xin26.pdf) Eq. (11) and Tables 1–3 against the cross-level row. The project assumes the same outer spatial band as in H023.

Archived [Key23](../../reference_papers/Key23.pdf) from the US DOT repository and [Wu22](../../reference_papers/Wu22.pdf) and [Ji25](../../reference_papers/Ji25.pdf) from MDPI. The PDFs have 106, 19 and 22 pages respectively. Verified titles and report number or DOI. The August 2023 FRA cover and March 2019 report documentation dates differ. Ji25's filtered rates omit information needed to estimate roll across the study band. No synchronized attitude and heave histories for the selected benchmark were identified in this search.

The [index](../../reference_papers/index.csv) now has 48 records, the [evidence matrix](evidence.csv) 75 observations and the [manifest](../../reference_papers/SHA256SUMS) 41 local PDFs. See the [screening calculation](../research/rail_cross_level/README.md).
