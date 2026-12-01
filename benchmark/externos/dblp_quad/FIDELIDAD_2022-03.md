# DBLP-QuAD — Fidelidad del esquema A (Fase 1)

SQL escrito a mano por plantilla vs `answers.json`. Hasta 30 instancias por plantilla (train+valid+test, semilla 42).

| tipo | plantilla | n | de test | exactas | % | superconjunto (SQL ⊇ gold) | errores SQL |
|---|---|---|---|---|---|---|---|
| SINGLE_FACT | TC01 | 30 | 5 | 18 | 60 | 0 | 0 |
| SINGLE_FACT | TP02 | 30 | 3 | 29 | 97 | 0 | 0 |
| MULTI_FACT | TC12 | 30 | 4 | 27 | 90 | 0 | 0 |
| MULTI_FACT | TP12 | 30 | 5 | 8 | 27 | 0 | 0 |
| DOUBLE_INTENT | TC24 | 30 | 2 | 11 | 37 | 0 | 0 |
| DOUBLE_INTENT | TP22 | 30 | 6 | 26 | 87 | 0 | 0 |
| BOOLEAN | TC32 | 30 | 6 | 28 | 93 | 0 | 0 |
| BOOLEAN | TP36 | 30 | 4 | 30 | 100 | 0 | 0 |
| NEGATION | TC42 | 30 | 23 | 30 | 100 | 0 | 0 |
| NEGATION | TP43 | 30 | 4 | 30 | 100 | 0 | 0 |
| DOUBLE_NEGATION | TC52 | 30 | 22 | 30 | 100 | 0 | 0 |
| DOUBLE_NEGATION | TP53 | 30 | 6 | 29 | 97 | 0 | 0 |
| COUNT | TC71 | 30 | 3 | 16 | 53 | 0 | 0 |
| COUNT | TP72 | 30 | 19 | 11 | 37 | 0 | 0 |
| SUPERLATIVE+COMPARATIVE | TC85 | 30 | 4 | 29 | 97 | 0 | 0 |
| SUPERLATIVE+COMPARATIVE | TP86 | 30 | 8 | 28 | 93 | 0 | 0 |
| UNION | TC61 | 30 | 6 | 9 | 30 | 0 | 0 |
| UNION | TP62 | 30 | 6 | 29 | 97 | 0 | 0 |
| DISAMBIGUATION | TC92 | 30 | 4 | 26 | 87 | 0 | 0 |
| DISAMBIGUATION | TP91 | 30 | 7 | 28 | 93 | 0 | 0 |

## Representabilidad (10.000 preguntas, esquema A)

- train: total 7000, con predicado no soportado 0, con NOW() 391, con FILTER NOT EXISTS 700
- valid: total 1000, con predicado no soportado 0, con NOW() 43, con FILTER NOT EXISTS 100
- test: total 2000, con predicado no soportado 0, con NOW() 96, con FILTER NOT EXISTS 200

Gold booleano por tipo (porcentaje de `true`; todas las particiones):

- BOOLEAN: 657/1000 verdaderas (66 %)
- DOUBLE_NEGATION: 868/1000 verdaderas (87 %)
- NEGATION: 0/1000 verdaderas (0 %)

## Discrepancias (hasta 5 por plantilla)

- TC01 Q0193 (train): «Which publications did Yassine Aoudni author?» → SQL `{('conf/meco/KallelAA12',), ('journals/corr/abs-1204-6662',), ('journals/corr/abs-1303-5762',), ('conf/snpd/KallelAA15',` / gold `{('conf/meco/KallelAA12',), ('journals/corr/abs-1204-6662',), ('journals/corr/abs-1303-5762',), ('conf/snpd/KallelAA15',`
- TC01 Q0120 (train): «What are the papers written by the person Huaxiong Wang?» → SQL `{('conf/wine/WuLCW05',), ('conf/ccs/Safavi-NainiW00',), ('journals/iacr/LiAPSSW09',), ('conf/cocoon/WangP02',), ('journa` / gold `{('conf/wine/WuLCW05',), ('conf/ccs/Safavi-NainiW00',), ('journals/iacr/LiAPSSW09',), ('conf/cocoon/WangP02',), ('journa`
- TC01 Q0093 (train): «Which papers did the author Nawala, Jakub write?» → SQL `{('journals/corr/abs-1909-04369',), ('journals/corr/abs-2202-02177',), ('journals/jimaging/NawalaPLJ20',), ('journals/co` / gold `{('journals/corr/abs-2204-07131',), ('journals/corr/abs-1909-04369',), ('journals/jimaging/NawalaPLJ20',), ('journals/co`
- TC01 Q0038 (test): «What are the papers written by Dinesh M.?» → SQL `{('journals/corr/abs-2112-07115',), ('conf/isrr/TonneauMPMMP15',), ('journals/corr/abs-2008-06585',), ('conf/siggraph/Yo` / gold `{('journals/corr/abs-2112-07115',), ('conf/isrr/TonneauMPMMP15',), ('journals/corr/abs-2008-06585',), ('conf/wafr/ParkPM`
- TC01 Q0083 (train): «Which publications did Hiroaki Harai author?» → SQL `{('conf/tridentcom/IkedaHHK09',), ('conf/saint/FujikawaTH12',), ('journals/ieicet/MuktadirMMHK19',), ('conf/globecom/Hir` / gold `{('conf/tridentcom/IkedaHHK09',), ('conf/saint/FujikawaTH12',), ('journals/ieicet/MuktadirMMHK19',), ('conf/globecom/Hir`
- TP02 Q3590 (train): «Mention the year in which 'Regador : APP for coffee water potential estimation' was published.» → SQL `set()` / gold `{('2022',)}`
- TC12 Q0580 (train): «Which papers did Song, Mingli and Yongcheng Jing write together?» → SQL `{('journals/corr/abs-2109-12872',), ('conf/icmcs/YeFJS18',), ('journals/corr/JingYFYS17',), ('journals/corr/abs-1802-071` / gold `{('journals/corr/JingYFYS17',), ('journals/tip/YeJWOTS20',), ('journals/corr/abs-2207-11681',), ('conf/cccv/SongSJS17',)`
- TC12 Q0576 (train): «Which papers did Nakadai, Kazuhiro and Hiroshi G. Okuno write together?» → SQL `{('journals/aisy/NakadaiO20',), ('conf/interspeech/NakadaiOK02a',), ('journals/ar/OkunoNHMK03',), ('conf/iros/NakadaiOK0` / gold `{('journals/aisy/NakadaiO20',), ('conf/interspeech/NakadaiOK02a',), ('journals/ar/OkunoNHMK03',), ('conf/iros/NakadaiOK0`
- TC12 Q0076 (valid): «What are the papers written by Sebastian Faust and Schlosser, Benjamin together?» → SQL `{('journals/iacr/EckeyFS19',), ('conf/brains/AmlerEFKSS21',), ('journals/iacr/FaustHKS21a',), ('journals/iacr/FaustHKS21` / gold `{('journals/iacr/EckeyFS19',), ('conf/brains/AmlerEFKSS21',), ('journals/iacr/FaustHKS21a',), ('journals/iacr/FaustHKS21`
- TP12 Q3950 (train): «Which other papers were written by the authors of 'Musical Exoskeletons: Experiments with a Motion Capture Suit'?» → SQL `{('conf/fpl/StamoulisWL99',), ('journals/peerj-cs/Kiefer19',), ('journals/cie/Collins16',), ('conf/tpcg/ListerWLNWBJT04'` / gold `{('conf/fpl/StamoulisWL99',), ('journals/peerj-cs/Kiefer19',), ('journals/cie/Collins16',), ('conf/tpcg/ListerWLNWBJT04'`
- TP12 Q0570 (valid): «Which other publications were published by the authors of the paper 'Toward secure energy harvesting cooperative network» → SQL `{('conf/blocksys/KangXJLG0NLM20',), ('conf/paccs/FangGYQ09',), ('journals/tii/KangYHMZH17',), ('journals/monet/ShuZCW15'` / gold `{('conf/blocksys/KangXJLG0NLM20',), ('conf/paccs/FangGYQ09',), ('journals/tii/KangYHMZH17',), ('journals/monet/ShuZCW15'`
- TP12 Q4008 (train): «List the other publications published by the authors of 'Robust error concealment for visual communications in burst-pac» → SQL `{('journals/sensors/YoonKJ22',), ('journals/ieicet/HwangKK07',), ('journals/rti/LeeKKKK04',), ('journals/corr/abs-1905-0` / gold `{('journals/sensors/YoonKJ22',), ('journals/ieicet/HwangKK07',), ('journals/rti/LeeKKKK04',), ('journals/corr/abs-1905-0`
- TP12 Q1182 (test): «Which other publications were published by the authors of the paper 'Multi-aspect target discrimination using hidden Mar» → SQL `{('conf/icip/SeoA98',), ('conf/icassp/SeoA98',), ('journals/tnn/BannourA95',), ('conf/ijcnn/TabaghiA15',), ('conf/ijcnn/` / gold `{('conf/icip/SeoA98',), ('conf/icassp/SeoA98',), ('journals/tnn/BannourA95',), ('conf/ijcnn/TabaghiA15',), ('conf/ijcnn/`
- TP12 Q3864 (train): «Which other papers were written by the authors of 'The Complexity of Detecting Crossingfree Configurations in the Plane'» → SQL `{('tr/trier/MI93-04',), ('journals/cor/JansenWY95',), ('journals/siamjo/CapraraCLW14',), ('journals/mp/EggermontSW13',),` / gold `{('tr/trier/MI93-04',), ('journals/cor/JansenWY95',), ('journals/siamjo/CapraraCLW14',), ('journals/mp/EggermontSW13',),`
- TC24 Q0252 (test): «List the titles of the papers that Ker, M. published and in which venues.» → SQL `{('IEEE Trans. Circuits Syst. I Regul. Pap.', 'An Efficient, Wide-Output, High-Voltage Charge Pump With a Stage Selectio` / gold `{('IEEE J. Solid State Circuits', 'Design on ESD protection scheme for IC with power-down-mode operation.'), ('IEEE Tran`
- TC24 Q0970 (train): «What are the titles of the papers that G\u00FCd\u00FCkbay, Ugur published and in which venues?» → SQL `{('IV', 'Guido: Augmented Reality for Indoor Navigation Using Commodity Hardware.'), ('Int. J. Geogr. Inf. Sci.', 'A hyb` / gold `{('IV', 'Guido: Augmented Reality for Indoor Navigation Using Commodity Hardware.'), ('Int. J. Geogr. Inf. Sci.', 'A hyb`
- TC24 Q0866 (train): «In which venues did Alexandre Megretski publish papers and what are the titles of these papers?» → SQL `{('IEEE Trans. Autom. Control.', 'Balanced Truncation for a Class of Stochastic Jump Linear Systems and Model Reduction ` / gold `{('CDC', 'Convex optimization in identification of stable non-linear state space models.'), ('IEEE Control. Syst. Lett.'`
- TC24 Q0810 (train): «What are the titles of the papers that Nair, Suku published and in which venues?» → SQL `{('MASS', 'Work-in-Progress, PupilWare-M: Cognitive Load Estimation Using Unmodified Smartphone Cameras.'), ('CloudNet',` / gold `{('IEEE Trans. Computers', 'Algorithm-Based Fault Tolerance on a Hypercube Multiprocessor.'), ('INFOCOM Workshops', 'Pre`
- TC24 Q0771 (train): «In which venues did Wan, X. publish papers and what are the titles of these papers?» → SQL `{('EMNLP', 'Towards a Universal Sentiment Classifier in Multiple languages.'), ('IJCAI', 'Multi-Domain Sentiment Classif` / gold `{('EMNLP', 'Towards a Universal Sentiment Classifier in Multiple languages.'), ('IJCAI', 'Multi-Domain Sentiment Classif`
- TP22 Q4317 (train): «Who are the authors of the publication 'Triangle Graph Interest Network for Click-through Rate Prediction' and where are» → SQL `set()` / gold `{('57/3892-9', 'Fudan University, School of Computer Science, Shanghai, China')}`
- TP22 Q4525 (train): «List the authors of 'Decolonizing HCI Across Borders' and their affiliations.» → SQL `{('09/5656-1', 'Hamm-Lippstadt University of Applied Sciences, Germany'), ('w/HeikeWinschiers', 'Namibia University of S` / gold `{('09/5656-1', 'Hamm-Lippstadt University of Applied Sciences, Germany'), ('207/5883', 'Massachusetts Institute of Techn`
- TP22 Q4393 (train): «Find the authors of 'Application of Empirical Mode Decomposition to Remove the Wall Components in Doppler Ultrasound Sig» → SQL `set()` / gold `{('21/5301-1', 'Yunnan University, School of Information, Kunming, China')}`
- TP22 Q4466 (train): «Who are the authors of the publication 'Characterization of Portuguese Haemophilia patients based on the National Regist» → SQL `set()` / gold `{('61/2411-1', 'University of Aveiro, Department of Economics, Management and Industrial Engineering / Institute of Elec`
- TC32 Q1093 (train): «Was the paper 'TRF: Learning Kernels with Tuned Random Features' co-authored by Gupta, S. and S. Rana?» → SQL `False` / gold `True`
- TC32 Q0319 (test): «Have Wang, Mingwei and Zeshui Xu co-authored the paper 'Hospital health-care delivery quality evaluation in Ghana: An in» → SQL `False` / gold `True`
- TP53 Q5461 (train): «Haven't the authors of the publication 'Conservative Offline Distributional Reinforcement Learning' not published a publ» → SQL `False` / gold `True`
- TC71 Q3150 (train): «How many research papers has Arthur H. M. van Roermund published?» → SQL `165` / gold `179`
- TC71 Q2954 (train): «How many papers has Zhe T. published?» → SQL `35` / gold `37`
- TC71 Q2988 (train): «How many papers has Koushik Sen published?» → SQL `163` / gold `165`
- TC71 Q2858 (train): «How many research papers has Dong-Hyun S. published?» → SQL `10` / gold `11`
- TC71 Q2992 (train): «Mention the number of papers that Zhang, Jianzhong has published.» → SQL `185` / gold `192`
- TP72 Q1899 (test): «How many publications did the authors of 'A New Queueing Model for QoS Analysis of IEEE 80211 DCF with Finite Buffer and» → SQL `531` / gold `537`
- TP72 Q1860 (test): «How many papers did the authors of 'Typological Universals as Reflections of Biased Learning: Evidence from Artificial L» → SQL `17` / gold `18`
- TP72 Q0908 (valid): «How many papers did the authors of the paper 'Primal Congestion Control Algorithms for Multimedia Streams' publish?» → SQL `19` / gold `20`
- TP72 Q0914 (valid): «How many papers did the authors of the paper 'Envy-Free Classification' publish?» → SQL `463` / gold `482`
- TP72 Q1843 (test): «How many publications did the authors of the publication 'Specifying Queries as Relational Expressions' publish?» → SQL `83` / gold `85`
- TC85 Q3391 (train): «When was the first paper by Yair Vaknin published?» → SQL `{('None',)}` / gold `2021`
- TP86 Q1925 (test): «Between 'E-research: a new genre of digital library services' and 'Design and Comparative Study of Voltage Regulation-Ba» → SQL `{('journals/wdl/Taha08',)}` / gold `{('journals/access/ChaeJC22',)}`
- TP86 Q6698 (train): «Which one has more number of authors, 'Investigating Root Causes of Authentication Failures Using a SAML and OIDC Observ» → SQL `{('conf/dependsys/BasneyCF20',)}` / gold `{('conf/icbta/HayrutdinovST20',)}`
- TC61 Q2229 (train): «List all the papers that Yuanbin Wang and Yang, H. published.» → SQL `{('conf/fsdm/WangY17',), ('conf/icira/ShiGYZ09',), ('conf/icnc/WangM10',), ('journals/ijids/Wang14',), ('conf/icira/Zhan` / gold `{('conf/fsdm/WangY17',), ('conf/icira/ShiGYZ09',), ('conf/icnc/WangM10',), ('journals/ijids/Wang14',), ('conf/icira/Zhan`
- TC61 Q0344 (valid): «List all the papers that Min Ren and X. Pan published.» → SQL `{('journals/corr/ZhangPLY16',), ('journals/fcsc/PanCWPH16',), ('journals/tkde/PanXM12',), ('conf/bigdataconf/PanZWY16',)` / gold `{('journals/corr/ZhangPLY16',), ('journals/remotesensing/ZhangCPHCL22',), ('journals/fcsc/PanCWPH16',), ('journals/tkde/`
- TC61 Q2277 (train): «What are the papers that James Hester and Benton, Adrian published?» → SQL `{('conf/icis/HillBB13',), ('journals/bmcbi/BentonHUCLFH11',), ('journals/corr/abs-2109-07483',), ('conf/icmla/BentonHUCL` / gold `{('conf/acl/PanthaplackelBD22',), ('conf/icis/HillBB13',), ('journals/bmcbi/BentonHUCLFH11',), ('journals/corr/abs-2109-`
- TC61 Q2145 (train): «What are the papers that Antonio P. and Tomarchio, Orazio published?» → SQL `{('conf/iscc/CelestiMFVP16',), ('conf/closer/CelestiPTV13',), ('conf/iscc/CalvagnaPT00',), ('journals/ijdsn/DistefanoBP1` / gold `{('conf/ccgrid/MarcheseT22',), ('conf/iscc/CelestiMFVP16',), ('conf/iscc/CalvagnaPT00',), ('conf/closer/CelestiPTV13',),`
- TC61 Q2192 (train): «List all the papers that Abhishek Dixit and Sonali published.» → SQL `{('conf/IEEEants/DixitLCPD12',), ('conf/IEEEants/JindalRD20',), ('journals/access/GuptaBDL21',), ('conf/socpar/DixitMB20` / gold `{('conf/IEEEants/DixitLCPD12',), ('conf/IEEEants/JindalRD20',), ('journals/access/GuptaBDL21',), ('conf/socpar/DixitMB20`
- TP62 Q5795 (train): «Mention the years in which 'SAViR-T: Spatially Attentive Visual Reasoning with Transformers' and 'A Mathematical Approac» → SQL `{('1980',)}` / gold `{('2022',), ('1980',)}`
- TC92 Q0381 (valid): «Which publication on Sample test was published by the author Jitkrittum in International Conference on Artificial Intell» → SQL `{('conf/aistats/ZhuJDS21',), ('conf/aistats/LimYJTMS20',), ('conf/aistats/ParkJS16',)}` / gold `{('conf/aistats/ZhuJDS21',), ('conf/aistats/LimYJTMS20',), ('conf/aistats/KublerJSM22',), ('conf/aistats/ParkJS16',)}`
- TC92 Q2702 (train): «Mention the publication on Privacy verification that was published by Mohamadreza in CoRR.» → SQL `{('journals/corr/abs-1809-06480',), ('journals/corr/abs-1905-08095',), ('journals/corr/abs-2001-07679',), ('journals/cor` / gold `{('journals/corr/abs-1809-06480',), ('journals/corr/abs-1905-08095',), ('journals/corr/abs-2203-02595',), ('journals/cor`
- TC92 Q2465 (train): «Which research paper on Linear systems was published by Tarbouriech in IEEE Trans. Autom. Control.?» → SQL `{('journals/tac/TarbouriechS00',), ('journals/tac/FerranteGST19',), ('journals/tac/SilvaT07',), ('journals/tac/HenrionTG` / gold `{('journals/tac/TarbouriechS00',), ('journals/tac/FerranteGST19',), ('journals/tac/SilvaT07',), ('journals/tac/HenrionTG`
- TC92 Q0355 (valid): «Which publication on Model classes was published by the author Venkat in CoRR?» → SQL `{('journals/corr/abs-cs-0511103',), ('journals/corr/JogA17',), ('journals/corr/JogA15',), ('journals/corr/abs-1304-6133'` / gold `{('journals/corr/abs-cs-0511103',), ('journals/corr/abs-2101-08722',), ('journals/corr/JogA15',), ('journals/corr/abs-13`
- TP91 Q0897 (valid): «In 2019 in Int. J. Approx. Reason., who are the authors that published papers about Time series?» → SQL `{('44/3875',), ('95/8314',), ('46/6375',)}` / gold `{('95/8314',), ('46/6375-1',), ('44/3875',)}`
- TP91 Q6270 (train): «In 2020 in ECCV (1), who are the authors that published papers about Feature sampling?» → SQL `{('120/2687',), ('170/1608',), ('55/4755',), ('239/8676',), ('181/2621-22',)}` / gold `{('120/2687',), ('170/1608',), ('239/8676',), ('181/2621-22',), ('55/4755-1',)}`