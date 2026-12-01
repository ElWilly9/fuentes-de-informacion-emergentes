# DBLP-QuAD — Fidelidad del esquema A (Fase 1)

SQL escrito a mano por plantilla vs `answers.json`. Hasta 30 instancias por plantilla (train+valid+test, semilla 42).

| tipo | plantilla | n | de test | exactas | % | superconjunto (SQL ⊇ gold) | errores SQL |
|---|---|---|---|---|---|---|---|
| SINGLE_FACT | TC01 | 30 | 5 | 22 | 73 | 8 | 0 |
| SINGLE_FACT | TP02 | 30 | 3 | 30 | 100 | 0 | 0 |
| MULTI_FACT | TC12 | 30 | 4 | 30 | 100 | 0 | 0 |
| MULTI_FACT | TP12 | 30 | 5 | 16 | 53 | 12 | 0 |
| DOUBLE_INTENT | TC24 | 30 | 2 | 20 | 67 | 10 | 0 |
| DOUBLE_INTENT | TP22 | 30 | 6 | 30 | 100 | 0 | 0 |
| BOOLEAN | TC32 | 30 | 6 | 30 | 100 | 0 | 0 |
| BOOLEAN | TP36 | 30 | 4 | 30 | 100 | 0 | 0 |
| NEGATION | TC42 | 30 | 23 | 30 | 100 | 0 | 0 |
| NEGATION | TP43 | 30 | 4 | 30 | 100 | 0 | 0 |
| DOUBLE_NEGATION | TC52 | 30 | 22 | 30 | 100 | 0 | 0 |
| DOUBLE_NEGATION | TP53 | 30 | 6 | 30 | 100 | 0 | 0 |
| COUNT | TC71 | 30 | 3 | 22 | 73 | 8 | 0 |
| COUNT | TP72 | 30 | 19 | 16 | 53 | 14 | 0 |
| SUPERLATIVE+COMPARATIVE | TC85 | 30 | 4 | 30 | 100 | 0 | 0 |
| SUPERLATIVE+COMPARATIVE | TP86 | 30 | 8 | 30 | 100 | 0 | 0 |
| UNION | TC61 | 30 | 6 | 22 | 73 | 8 | 0 |
| UNION | TP62 | 30 | 6 | 30 | 100 | 0 | 0 |
| DISAMBIGUATION | TC92 | 30 | 4 | 30 | 100 | 0 | 0 |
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

- TC01 Q0120 (train): «What are the papers written by the person Huaxiong Wang?» → SQL `{('journals/corr/abs-1801-07844',), ('journals/iacr/LeeLSWY16',), ('journals/fgcs/LiuEW19',), ('journals/mis/WangWW08',)` / gold `{('journals/corr/abs-1801-07844',), ('journals/iacr/LeeLSWY16',), ('journals/fgcs/LiuEW19',), ('journals/mis/WangWW08',)`
- TC01 Q0038 (test): «What are the papers written by Dinesh M.?» → SQL `{('conf/compgeom/GovindarajuLM05',), ('journals/tog/Lin0ZZJWM20',), ('conf/iros/ArulM21',), ('conf/si3d/ParkPTMMPM16',),` / gold `{('conf/compgeom/GovindarajuLM05',), ('journals/tog/Lin0ZZJWM20',), ('conf/si3d/ParkPTMMPM16',), ('conf/iros/ArulM21',),`
- TC01 Q0070 (test): «What are the publications written by the author Pedro R.?» → SQL `{('conf/iceee/Jimenez-LeonSR21',), ('conf/iceee/ReyesSQ19',), ('conf/iceee/Montalvo-Galicia19',), ('conf/mwscas/Montalvo` / gold `{('conf/iceee/Jimenez-LeonSR21',), ('conf/iceee/ReyesSQ19',), ('conf/iceee/Montalvo-Galicia19',), ('conf/mwscas/Martinez`
- TC01 Q0027 (train): «Which publications did Brooks, S. author?» → SQL `{('conf/amcis/WhelanIB17',), ('conf/amcis/Brooks15',), ('conf/sigcpr/ErskineZBA20',), ('conf/amcis/ErskineB19',), ('jour` / gold `{('conf/amcis/WhelanIB17',), ('conf/amcis/Brooks15',), ('conf/sigcpr/ErskineZBA20',), ('conf/amcis/ErskineB19',), ('jour`
- TC01 Q0187 (train): «Which papers did the author Evanthia Papadopoulou write?» → SQL `{('conf/isvd/BarequetP13',), ('conf/isaac/KhramtcovaP15',), ('conf/compgeom/AichholzerACLMP97',), ('journals/corr/Khramt` / gold `{('conf/isvd/BarequetP13',), ('conf/isaac/KhramtcovaP15',), ('conf/compgeom/AichholzerACLMP97',), ('journals/comgeo/Bohl`
- TP12 Q3950 (train): «Which other papers were written by the authors of 'Musical Exoskeletons: Experiments with a Motion Capture Suit'?» → SQL `{('conf/fedcsis/AlonaziBW19',), ('journals/informaticaLT/KaroulisSW06',), ('conf/nime/Collins10',), ('conf/ismir/Collins` / gold `{('conf/fedcsis/AlonaziBW19',), ('journals/informaticaLT/KaroulisSW06',), ('conf/nime/Collins10',), ('conf/ismir/Collins`
- TP12 Q0570 (valid): «Which other publications were published by the authors of the paper 'Toward secure energy harvesting cooperative network» → SQL `{('conf/wicon/YuZSY10',), ('journals/tii/ZhangCZ22a',), ('conf/aina/ZhangYMZZX07',), ('journals/network/LiuZYX15',), ('j` / gold `{('conf/wicon/YuZSY10',), ('journals/tii/ZhangCZ22a',), ('conf/aina/ZhangYMZZX07',), ('journals/network/LiuZYX15',), ('j`
- TP12 Q4008 (train): «List the other publications published by the authors of 'Robust error concealment for visual communications in burst-pac» → SQL `{('journals/ieicet/LeeJKK11',), ('journals/tce/HanKCKK10',), ('journals/tce/ChaeKSKK17',), ('conf/iccel/JungPYSK15',), (` / gold `{('journals/ieicet/LeeJKK11',), ('journals/tce/HanKCKK10',), ('journals/tce/ChaeKSKK17',), ('conf/iccel/JungPYSK15',), (`
- TP12 Q3955 (train): «Which other publications were published by the authors of 'Tame the Wild with Byzantine Linearizability: Reliable Broadc» → SQL `{('conf/podc/GurevichK09',), ('conf/wdag/Lev-AriCK14',), ('journals/dc/Keidar11',), ('journals/jpdc/MelamedK08',), ('con` / gold `{('conf/podc/GurevichK09',), ('conf/wdag/Lev-AriCK14',), ('journals/jpdc/MelamedK08',), ('journals/sigact/KeidarR01',), `
- TP12 Q3857 (train): «Which other papers were written by the authors of 'Capacity, Delay and Mobility in Wireless Ad-Hoc Networks'?» → SQL `{('conf/icip/LiuK00',), ('journals/jsjkx/QuL18a',), ('conf/mm/DengCLKHPL21',), ('journals/jacm/BansalKP07',), ('conf/msn` / gold `{('conf/icip/LiuK00',), ('journals/jsjkx/QuL18a',), ('conf/mm/DengCLKHPL21',), ('journals/jacm/BansalKP07',), ('conf/msn`
- TC24 Q0866 (train): «In which venues did Alexandre Megretski publish papers and what are the titles of these papers?» → SQL `{('IEEE Trans. Autom. Control.', 'Explicit Solutions for Root Optimization of a Polynomial Family With One Affine Constr` / gold `{('IEEE Trans. Autom. Control.', 'Explicit Solutions for Root Optimization of a Polynomial Family With One Affine Constr`
- TC24 Q0771 (train): «In which venues did Wan, X. publish papers and what are the titles of these papers?» → SQL `{('TAC', 'PKUTM Participation at TAC 2010 RTE and Summarization Track.'), ('ACL (1)', 'Automated Chess Commentator Power` / gold `{('TAC', 'PKUTM Participation at TAC 2010 RTE and Summarization Track.'), ('ACL (1)', 'Automated Chess Commentator Power`
- TC24 Q0725 (train): «List the titles of the papers that Xiaohua J. published and in which venues.» → SQL `{('IEEE Trans. Parallel Distributed Syst.', 'Reliability-Aware Network Service Provisioning in Mobile Edge-Cloud Network` / gold `{('IEEE Trans. Parallel Distributed Syst.', 'Reliability-Aware Network Service Provisioning in Mobile Edge-Cloud Network`
- TC24 Q0786 (train): «List the titles of the papers that Besser, Karl-Ludwig published and in which venues.» → SQL `{('CoRR', 'A Simple Frequency Diversity Scheme for Ultra-Reliable Communications in Ground Reflection Scenarios.'), ('Co` / gold `{('CoRR', 'A Simple Frequency Diversity Scheme for Ultra-Reliable Communications in Ground Reflection Scenarios.'), ('Co`
- TC24 Q0787 (train): «List the venues in which Mohammad Reza Aref published papers and the titles of these papers.» → SQL `{('ISIT', 'Simultaneous partial and backward decoding approach for two-level relay networks.'), ('CoRR', 'Non-Asymptotic` / gold `{('ISIT', 'Simultaneous partial and backward decoding approach for two-level relay networks.'), ('CoRR', 'Non-Asymptotic`
- TC71 Q2992 (train): «Mention the number of papers that Zhang, Jianzhong has published.» → SQL `197` / gold `192`
- TC71 Q3000 (train): «How many research papers has Benedikt Wiestler published?» → SQL `47` / gold `46`
- TC71 Q0411 (valid): «Count the number of papers that E. Elmroth has published.» → SQL `171` / gold `170`
- TC71 Q0440 (valid): «Count the number of papers that Romain Couillet has published.» → SQL `193` / gold `192`
- TC71 Q0860 (test): «How many papers has Tongwen Chen published?» → SQL `276` / gold `275`
- TP72 Q1899 (test): «How many publications did the authors of 'A New Queueing Model for QoS Analysis of IEEE 80211 DCF with Finite Buffer and» → SQL `541` / gold `537`
- TP72 Q0908 (valid): «How many papers did the authors of the paper 'Primal Congestion Control Algorithms for Multimedia Streams' publish?» → SQL `21` / gold `20`
- TP72 Q1843 (test): «How many publications did the authors of the publication 'Specifying Queries as Relational Expressions' publish?» → SQL `86` / gold `85`
- TP72 Q0901 (valid): «Count the papers published by the authors of 'Proportion-based robust optimization and team orienteering problem with in» → SQL `698` / gold `692`
- TP72 Q0927 (valid): «How many publications did the authors of the publication 'Fundamental Limits of Covert Packet Insertion' publish?» → SQL `1021` / gold `1015`
- TC61 Q0344 (valid): «List all the papers that Min Ren and X. Pan published.» → SQL `{('journals/corr/abs-2105-09501',), ('journals/corr/abs-2206-14986',), ('journals/tcsv/ZhouPWYZ17',), ('journals/access/` / gold `{('journals/corr/abs-2105-09501',), ('conf/uai/RenZ18',), ('journals/corr/abs-2206-14986',), ('journals/tcsv/ZhouPWYZ17'`
- TC61 Q2192 (train): «List all the papers that Abhishek Dixit and Sonali published.» → SQL `{('conf/icton/LannooDCBDJMPRS15',), ('conf/IEEEants/JindalRD20',), ('journals/ijicc/DixitMB20',), ('conf/his/DixitKPB17'` / gold `{('conf/icton/LannooDCBDJMPRS15',), ('conf/IEEEants/JindalRD20',), ('journals/ijicc/DixitMB20',), ('conf/his/DixitKPB17'`
- TC61 Q2306 (train): «List all the papers that Tilman Dingler and Kai Kunze published.» → SQL `{('conf/chi/BabaeiSNZDV20',), ('conf/chi/ElKomyAFD0A17',), ('conf/huc/TagSZOKS16',), ('conf/iui/MengHCRK22',), ('journal` / gold `{('conf/huc/AugereauKFK16',), ('conf/chi/BabaeiSNZDV20',), ('conf/chi/ElKomyAFD0A17',), ('conf/loca/KunzeLJT05',), ('con`
- TC61 Q2297 (train): «What are the papers that O. Scherzer and Lingyun Qiu published?» → SQL `{('conf/scalespace/ScherzerW09',), ('conf/scalespace/ScherzerG01',), ('conf/icis/BenbasatDPQ10',), ('conf/hci/SunQZ17',)` / gold `{('conf/scalespace/ScherzerW09',), ('conf/scalespace/ScherzerG01',), ('conf/icis/BenbasatDPQ10',), ('conf/hci/SunQZ17',)`
- TC61 Q0614 (test): «List all the papers that Lensdorf, Lars and Christian Rathgeb published.» → SQL `{('conf/biosig/KolbergDGRB20',), ('conf/btas/RathgebUW10',), ('journals/sensors/PriesnitzHRBB22',), ('journals/access/Ra` / gold `{('conf/biosig/KolbergDGRB20',), ('conf/btas/RathgebUW10',), ('journals/sensors/PriesnitzHRBB22',), ('journals/access/Ra`