# DBLP-QuAD — Fidelidad del esquema A (Fase 1)

SQL escrito a mano por plantilla vs `answers.json`. Hasta 30 instancias por plantilla (train+valid+test, semilla 42).

| tipo | plantilla | n | de test | exactas | % | superconjunto (SQL ⊇ gold) | errores SQL |
|---|---|---|---|---|---|---|---|
| SINGLE_FACT | TC01 | 30 | 5 | 17 | 57 | 13 | 0 |
| SINGLE_FACT | TP02 | 30 | 3 | 30 | 100 | 0 | 0 |
| MULTI_FACT | TC12 | 30 | 4 | 27 | 90 | 3 | 0 |
| MULTI_FACT | TP12 | 30 | 5 | 9 | 30 | 18 | 0 |
| DOUBLE_INTENT | TC24 | 30 | 2 | 13 | 43 | 17 | 0 |
| DOUBLE_INTENT | TP22 | 30 | 6 | 29 | 97 | 1 | 0 |
| BOOLEAN | TC32 | 30 | 6 | 30 | 100 | 0 | 0 |
| BOOLEAN | TP36 | 30 | 4 | 30 | 100 | 0 | 0 |
| NEGATION | TC42 | 30 | 23 | 30 | 100 | 0 | 0 |
| NEGATION | TP43 | 30 | 4 | 30 | 100 | 0 | 0 |
| DOUBLE_NEGATION | TC52 | 30 | 22 | 30 | 100 | 0 | 0 |
| DOUBLE_NEGATION | TP53 | 30 | 6 | 30 | 100 | 0 | 0 |
| COUNT | TC71 | 30 | 3 | 16 | 53 | 14 | 0 |
| COUNT | TP72 | 30 | 19 | 11 | 37 | 19 | 0 |
| SUPERLATIVE+COMPARATIVE | TC85 | 30 | 4 | 30 | 100 | 0 | 0 |
| SUPERLATIVE+COMPARATIVE | TP86 | 30 | 8 | 30 | 100 | 0 | 0 |
| UNION | TC61 | 30 | 6 | 12 | 40 | 18 | 0 |
| UNION | TP62 | 30 | 6 | 30 | 100 | 0 | 0 |
| DISAMBIGUATION | TC92 | 30 | 4 | 28 | 93 | 1 | 0 |
| DISAMBIGUATION | TP91 | 30 | 7 | 30 | 100 | 0 | 0 |

## Representabilidad (10.000 preguntas, esquema A)

- train: total 7000, con predicado no soportado 0, con NOW() 391, con FILTER NOT EXISTS 700
- valid: total 1000, con predicado no soportado 0, con NOW() 43, con FILTER NOT EXISTS 100
- test: total 2000, con predicado no soportado 0, con NOW() 96, con FILTER NOT EXISTS 200

Gold booleano por tipo (porcentaje de `true`; todas las particiones):

- BOOLEAN: 657/1000 verdaderas (66 %)
- DOUBLE_NEGATION: 868/1000 verdaderas (87 %)
- NEGATION: 0/1000 verdaderas (0 %)

## Discrepancias (hasta 5 por plantilla)

- TC01 Q0024 (train): «What are the papers written by Jialu D.?» → SQL `{('journals/ijista/NgongiD15',), ('journals/ijon/ZhuDLK19',), ('journals/iasc/DuGY07',), ('journals/ijmic/YuGMD06',), ('` / gold `{('journals/ijista/NgongiD15',), ('journals/ijon/ZhuDLK19',), ('journals/iasc/DuGY07',), ('journals/ijmic/YuGMD06',), ('`
- TC01 Q0211 (train): «What are the papers written by Torsten Zesch?» → SQL `{('conf/acl/BarEZG11',), ('conf/semco/ErbsZG11',), ('conf/wikis/HoffartZG09',), ('conf/icfhr/GoldZ20',), ('conf/starsem/` / gold `{('conf/acl/BarEZG11',), ('conf/semco/ErbsZG11',), ('conf/wikis/HoffartZG09',), ('conf/icfhr/GoldZ20',), ('conf/starsem/`
- TC01 Q0120 (train): «What are the papers written by the person Huaxiong Wang?» → SQL `{('conf/acisp/WangLXZ00',), ('journals/ijcm/PieprzykWZ11',), ('conf/cans/SunWSGW08',), ('journals/jsc/LingSSW12',), ('co` / gold `{('conf/acisp/WangLXZ00',), ('journals/ijcm/PieprzykWZ11',), ('conf/cans/SunWSGW08',), ('journals/jsc/LingSSW12',), ('co`
- TC01 Q0093 (train): «Which papers did the author Nawala, Jakub write?» → SQL `{('journals/corr/abs-2204-10565',), ('journals/corr/abs-2209-00526',), ('journals/jimaging/NawalaPLJ20',), ('journals/co` / gold `{('journals/corr/abs-2204-10565',), ('journals/jimaging/NawalaPLJ20',), ('journals/corr/abs-2204-07131',), ('conf/cores/`
- TC01 Q0038 (test): «What are the papers written by Dinesh M.?» → SQL `{('conf/visualization/VaradhanKKM03',), ('journals/cg/MerrellM10',), ('conf/vr/WilliamsBM22',), ('conf/itsc/Suriyarachch` / gold `{('conf/visualization/VaradhanKKM03',), ('journals/cg/MerrellM10',), ('conf/vr/WilliamsBM22',), ('conf/si3d/AliagaCWBZEH`
- TC12 Q0517 (train): «Which papers did Angel Plastino and Roseli S. Wedemann write together?» → SQL `{('conf/icann/WedemannP19',), ('conf/icann/WedemannP20',), ('conf/icann/WedemannP22',), ('conf/icann/WedemannP17',), ('c` / gold `{('conf/icann/WedemannP19',), ('conf/icann/WedemannP20',), ('conf/icann/WedemannP17',), ('conf/icann/WedemannP21',), ('c`
- TC12 Q0580 (train): «Which papers did Song, Mingli and Yongcheng Jing write together?» → SQL `{('journals/corr/abs-2207-11681',), ('conf/icmcs/YeFJS18',), ('conf/icmcs/FengJZXLS17',), ('journals/corr/abs-2109-12872` / gold `{('journals/corr/abs-2207-11681',), ('conf/icmcs/YeFJS18',), ('conf/icmcs/FengJZXLS17',), ('journals/corr/abs-2109-12872`
- TC12 Q0076 (valid): «What are the papers written by Sebastian Faust and Schlosser, Benjamin together?» → SQL `{('journals/iacr/FaustHKS21a',), ('journals/iacr/EckeyFS19',), ('conf/eurocrypt/FaustHKS21',), ('journals/corr/abs-2210-` / gold `{('journals/iacr/FaustHKS21a',), ('journals/iacr/EckeyFS19',), ('conf/eurocrypt/FaustHKS21',), ('conf/brains/AmlerEFKSS2`
- TP12 Q3950 (train): «Which other papers were written by the authors of 'Musical Exoskeletons: Experiments with a Motion Capture Suit'?» → SQL `{('conf/nime/KieferC18',), ('journals/ijinfoman/White01',), ('conf/nime/Collins10',), ('conf/icmc/GriersonKY11',), ('con` / gold `{('conf/nime/KieferC18',), ('journals/ijinfoman/White01',), ('conf/nime/Collins10',), ('conf/icmc/GriersonKY11',), ('con`
- TP12 Q0570 (valid): «Which other publications were published by the authors of the paper 'Toward secure energy harvesting cooperative network» → SQL `{('journals/corr/abs-1807-08718',), ('journals/twc/MaoLMZ20',), ('journals/corr/abs-1211-3500',), ('journals/corr/abs-19` / gold `{('journals/twc/MaoLMZ20',), ('journals/corr/abs-1807-08718',), ('journals/corr/abs-1211-3500',), ('journals/sj/HanZJLYZ`
- TP12 Q4008 (train): «List the other publications published by the authors of 'Robust error concealment for visual communications in burst-pac» → SQL `{('journals/sensors/MuradP17',), ('journals/ieicet/SthapitP14',), ('conf/iccel/JungPYSK15',), ('conf/acssc/PradhanSKPH16` / gold `{('journals/sensors/MuradP17',), ('journals/ieicet/SthapitP14',), ('conf/iccel/JungPYSK15',), ('conf/acssc/PradhanSKPH16`
- TP12 Q3864 (train): «Which other papers were written by the authors of 'The Complexity of Detecting Crossingfree Configurations in the Plane'» → SQL `{('tr/trier/MI96-13',), ('journals/mmor/HujterKW99',), ('conf/isaac/BredereckHNW13',), ('conf/alenex/BerndtDJR22',), ('j` / gold `{('tr/trier/MI96-13',), ('journals/mmor/HujterKW99',), ('conf/isaac/BredereckHNW13',), ('conf/alenex/BerndtDJR22',), ('j`
- TP12 Q3955 (train): «Which other publications were published by the authors of 'Tame the Wild with Byzantine Linearizability: Reliable Broadc» → SQL `{('conf/sirocco/SpiegelmanK17',), ('conf/wdag/Lev-AriCK15',), ('journals/corr/GelashviliKSW17',), ('journals/corr/abs-21` / gold `{('conf/sirocco/SpiegelmanK17',), ('conf/wdag/Lev-AriCK15',), ('journals/corr/GelashviliKSW17',), ('journals/corr/abs-21`
- TC24 Q0970 (train): «What are the titles of the papers that G\u00FCd\u00FCkbay, Ugur published and in which venues?» → SQL `{('IV', 'Realistic Rendering and Animation of a Multi-Layered Human Body Model.'), ('Comput. Aided Des.', 'Animation of ` / gold `{('IV', 'Realistic Rendering and Animation of a Multi-Layered Human Body Model.'), ('Comput. Aided Des.', 'Animation of `
- TC24 Q0866 (train): «In which venues did Alexandre Megretski publish papers and what are the titles of these papers?» → SQL `{('CDC', 'Hierarchical optimization in the presence of an intelligent adversary-an H∞ approach.'), ('IEEE Trans. Autom. ` / gold `{('CDC', 'Hierarchical optimization in the presence of an intelligent adversary-an H∞ approach.'), ('IEEE Trans. Autom. `
- TC24 Q0810 (train): «What are the titles of the papers that Nair, Suku published and in which venues?» → SQL `{('PerCom Workshops', 'Encryption Key Protection for Private Computing on Public Platforms.'), ('CNS', 'On SDPN: Integra` / gold `{('PerCom Workshops', 'Encryption Key Protection for Private Computing on Public Platforms.'), ('IWCMC', 'Security archi`
- TC24 Q0771 (train): «In which venues did Wan, X. publish papers and what are the titles of these papers?» → SQL `{('AAAI', 'Bridging the Domain Gap: Improve Informal Language Translation via Counterfactual Domain Adaptation.'), ('EMN` / gold `{('AAAI', 'Bridging the Domain Gap: Improve Informal Language Translation via Counterfactual Domain Adaptation.'), ('CIK`
- TC24 Q0938 (train): «What are the titles of the papers that Daryush D. Mehta published and in which venues?» → SQL `{('IEEE Trans. Biomed. Eng.', 'Learning to Detect Vocal Hyperfunction From Ambulatory Neck-Surface Acceleration Features` / gold `{('IEEE Trans. Biomed. Eng.', 'Learning to Detect Vocal Hyperfunction From Ambulatory Neck-Surface Acceleration Features`
- TP22 Q1209 (test): «Who are the authors of the paper 'Computationally efficient fixed complexity LLL algorithm for lattice-reduction-aided m» → SQL `{('35/7092-144', "Xidian University, State Key Laboratory of Integrated Service Network, Xi'an, China"), ('04/1131-1', "` / gold `{('35/7092-144', "Xidian University, State Key Laboratory of Integrated Service Network, Xi'an, China"), ('04/1131-1', "`
- TC71 Q3150 (train): «How many research papers has Arthur H. M. van Roermund published?» → SQL `180` / gold `179`
- TC71 Q2954 (train): «How many papers has Zhe T. published?» → SQL `40` / gold `37`
- TC71 Q3134 (train): «How many research papers has Gede Putra Kusuma Negara published?» → SQL `10` / gold `9`
- TC71 Q2988 (train): «How many papers has Koushik Sen published?» → SQL `169` / gold `165`
- TC71 Q2858 (train): «How many research papers has Dong-Hyun S. published?» → SQL `12` / gold `11`
- TP72 Q1899 (test): «How many publications did the authors of 'A New Queueing Model for QoS Analysis of IEEE 80211 DCF with Finite Buffer and» → SQL `548` / gold `537`
- TP72 Q0908 (valid): «How many papers did the authors of the paper 'Primal Congestion Control Algorithms for Multimedia Streams' publish?» → SQL `21` / gold `20`
- TP72 Q0914 (valid): «How many papers did the authors of the paper 'Envy-Free Classification' publish?» → SQL `488` / gold `482`
- TP72 Q1843 (test): «How many publications did the authors of the publication 'Specifying Queries as Relational Expressions' publish?» → SQL `86` / gold `85`
- TP72 Q0901 (valid): «Count the papers published by the authors of 'Proportion-based robust optimization and team orienteering problem with in» → SQL `717` / gold `692`
- TC61 Q2229 (train): «List all the papers that Yuanbin Wang and Yang, H. published.» → SQL `{('conf/icira/RenXY10',), ('conf/icira/ShiGYZ09',), ('journals/titb/ZhouYLHYP20',), ('journals/tie/FanLOY15',), ('journa` / gold `{('conf/icira/RenXY10',), ('conf/icira/ShiGYZ09',), ('journals/titb/ZhouYLHYP20',), ('journals/tie/FanLOY15',), ('journa`
- TC61 Q0344 (valid): «List all the papers that Min Ren and X. Pan published.» → SQL `{('journals/tsc/PanNHYG22',), ('journals/corr/abs-2010-14806',), ('conf/icip/PanZZL14',), ('conf/dpta/WangJYP19',), ('jo` / gold `{('journals/tsc/PanNHYG22',), ('journals/corr/abs-2010-14806',), ('conf/icip/PanZZL14',), ('conf/dpta/WangJYP19',), ('jo`
- TC61 Q2145 (train): «What are the papers that Antonio P. and Tomarchio, Orazio published?» → SQL `{('journals/topnoc/BruneoLP12',), ('journals/jisa/CelestiVP11',), ('conf/iscc/CelestiMFVP16',), ('journals/ijcse/FazioPD` / gold `{('journals/topnoc/BruneoLP12',), ('journals/jisa/CelestiVP11',), ('conf/iscc/CelestiMFVP16',), ('journals/ijdsn/Puliafi`
- TC61 Q2192 (train): «List all the papers that Abhishek Dixit and Sonali published.» → SQL `{('conf/icton/DixitLCPD15',), ('conf/icumt/DixitLCPD12',), ('conf/saso/DixitN18',), ('journals/access/SinghDJ21a',), ('j` / gold `{('conf/icton/DixitLCPD15',), ('conf/icumt/DixitLCPD12',), ('conf/saso/DixitN18',), ('journals/jsac/PandeyCD21',), ('jou`
- TC61 Q0606 (test): «What are the papers that Andrzej M. Goscinski and Zahir Tari published?» → SQL `{('conf/aina/RajasekharRLKT06',), ('journals/spe/BakerAMT21',), ('journals/access/RahmanTZPW20',), ('conf/iscc/Chatterje` / gold `{('conf/aina/RajasekharRLKT06',), ('journals/spe/BakerAMT21',), ('journals/access/RahmanTZPW20',), ('conf/iscc/Chatterje`
- TC92 Q2606 (train): «Mention the publication on Compound property that was published by N. in CoRR.» → SQL `set()` / gold `{('journals/corr/abs-2201-04929',)}`
- TC92 Q2465 (train): «Which research paper on Linear systems was published by Tarbouriech in IEEE Trans. Autom. Control.?» → SQL `{('journals/tac/SferlazzaTZ19',), ('journals/tac/FerranteGST19',), ('journals/tac/SilvaT07',), ('journals/tac/QueinnecTV` / gold `{('journals/tac/SferlazzaTZ19',), ('journals/tac/FerranteGST19',), ('journals/tac/SilvaT07',), ('journals/tac/QueinnecTV`