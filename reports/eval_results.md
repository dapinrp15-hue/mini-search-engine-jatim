# Hasil Evaluasi Retrieval — Mini Search Engine Jatim

| Mode | K | P@K | Recall@K | MAP@K | MRR@K | nDCG@K | Avg Latency (ms) | Peak Mem (MB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `bm25` | 5 | 0.1400 | 0.3750 | 0.3308 | 0.4667 | 0.4298 | 111.56 | 28.50 |
| `tfidf` | 5 | 0.1400 | 0.3750 | 0.3417 | 0.5000 | 0.4492 | 3.51 | 0.30 |
| `dense` | 5 | 0.0700 | 0.2000 | 0.1079 | 0.1375 | 0.1514 | 57.12 | 0.08 |
| `hybrid` | 5 | 0.1300 | 0.3500 | 0.2633 | 0.3850 | 0.3704 | 74.88 | 0.18 |

## Analisis Error (nDCG < 0.5)

### Mode `bm25`
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.0, top hasil=['JATIM_0320', 'JATIM_0368', 'JATIM_0319', 'JATIM_0370', 'JATIM_0318'], target relevan=['JATIM_370', 'JATIM_371']
- **Q12** (`en`) *"highest mountain java island hiking"* — nDCG=0.0, top hasil=['JATIM_0371', 'JATIM_0324', 'JATIM_0365', 'JATIM_0020', 'JATIM_0369'], target relevan=['JATIM_371', 'JATIM_370']
- **Q13** (`id`) *"air terjun tirai lumajang malang"* — nDCG=0.0, top hasil=['JATIM_0019', 'JATIM_0022', 'JATIM_0021', 'JATIM_0123', 'JATIM_0023'], target relevan=['JATIM_019', 'JATIM_020']
- **Q14** (`en`) *"curtain waterfall lumajang east java"* — nDCG=0.0, top hasil=['JATIM_0020', 'JATIM_0206', 'JATIM_1312', 'JATIM_1122', 'JATIM_0494'], target relevan=['JATIM_020', 'JATIM_019']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_0149', 'JATIM_0083', 'JATIM_0154', 'JATIM_0163', 'JATIM_0124'], target relevan=['JATIM_081', 'JATIM_082']
- **Q16** (`en`) *"surfing big waves alas purwo banyuwangi"* — nDCG=0.0, top hasil=['JATIM_1297', 'JATIM_0082', 'JATIM_0081', 'JATIM_0152', 'JATIM_0287'], target relevan=['JATIM_082', 'JATIM_081']
- **Q17** (`id`) *"danau pegunungan lereng gunung lawu magetan"* — nDCG=0.0, top hasil=['JATIM_0515', 'JATIM_0342', 'JATIM_1279', 'JATIM_0366', 'JATIM_0333'], target relevan=['JATIM_515']
- **Q18** (`id`) *"situs sejarah kerajaan majapahit trowulan"* — nDCG=0.0, top hasil=['JATIM_0495', 'JATIM_0273', 'JATIM_1027', 'JATIM_1025', 'JATIM_0400'], target relevan=['JATIM_273', 'JATIM_274', 'JATIM_400']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_1228', 'JATIM_1260', 'JATIM_1222', 'JATIM_1227', 'JATIM_1220'], target relevan=['JATIM_019', 'JATIM_020']
- **Q20** (`en`) *"fried duck young mango sambal bangkalan"* — nDCG=0.0, top hasil=['JATIM_1156', 'JATIM_1216', 'JATIM_1205', 'JATIM_1268', 'JATIM_1197'], target relevan=['JATIM_1211']

### Mode `tfidf`
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.0, top hasil=['JATIM_0368', 'JATIM_0320', 'JATIM_0370', 'JATIM_0378', 'JATIM_0319'], target relevan=['JATIM_370', 'JATIM_371']
- **Q12** (`en`) *"highest mountain java island hiking"* — nDCG=0.0, top hasil=['JATIM_0371', 'JATIM_0020', 'JATIM_0365', 'JATIM_0348', 'JATIM_0326'], target relevan=['JATIM_371', 'JATIM_370']
- **Q13** (`id`) *"air terjun tirai lumajang malang"* — nDCG=0.0, top hasil=['JATIM_0019', 'JATIM_0123', 'JATIM_0209', 'JATIM_0022', 'JATIM_0129'], target relevan=['JATIM_019', 'JATIM_020']
- **Q14** (`en`) *"curtain waterfall lumajang east java"* — nDCG=0.0, top hasil=['JATIM_0020', 'JATIM_0206', 'JATIM_0695', 'JATIM_0103', 'JATIM_0036'], target relevan=['JATIM_020', 'JATIM_019']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_0083', 'JATIM_0149', 'JATIM_0124', 'JATIM_0154', 'JATIM_0163'], target relevan=['JATIM_081', 'JATIM_082']
- **Q16** (`en`) *"surfing big waves alas purwo banyuwangi"* — nDCG=0.0, top hasil=['JATIM_1297', 'JATIM_0082', 'JATIM_0081', 'JATIM_0152', 'JATIM_0287'], target relevan=['JATIM_082', 'JATIM_081']
- **Q17** (`id`) *"danau pegunungan lereng gunung lawu magetan"* — nDCG=0.0, top hasil=['JATIM_0342', 'JATIM_1279', 'JATIM_0515', 'JATIM_0333', 'JATIM_0343'], target relevan=['JATIM_515']
- **Q18** (`id`) *"situs sejarah kerajaan majapahit trowulan"* — nDCG=0.0, top hasil=['JATIM_0273', 'JATIM_0495', 'JATIM_1027', 'JATIM_0339', 'JATIM_0400'], target relevan=['JATIM_273', 'JATIM_274', 'JATIM_400']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_1228', 'JATIM_1222', 'JATIM_1220', 'JATIM_1260', 'JATIM_1227'], target relevan=['JATIM_019', 'JATIM_020']
- **Q20** (`en`) *"fried duck young mango sambal bangkalan"* — nDCG=0.0, top hasil=['JATIM_1156', 'JATIM_1216', 'JATIM_1326', 'JATIM_1205', 'JATIM_0776'], target relevan=['JATIM_1211']

### Mode `dense`
- **Q01** (`id`) *"rawon surabaya"* — nDCG=0.0, top hasil=['JATIM_0428', 'JATIM_1152', 'JATIM_1251', 'JATIM_0429', 'JATIM_009'], target relevan=['JATIM_007', 'JATIM_008']
- **Q05** (`id`) *"savana banteng situbondo"* — nDCG=0.0, top hasil=['JATIM_1065', 'JATIM_1063', 'JATIM_1062', 'JATIM_1092', 'JATIM_0071'], target relevan=['JATIM_005', 'JATIM_006']
- **Q06** (`en`) *"boiled beef snout petis sauce"* — nDCG=0.0, top hasil=['JATIM_1171', 'JATIM_1267', 'JATIM_1182', 'JATIM_1230', 'JATIM_008'], target relevan=['JATIM_010', 'JATIM_009']
- **Q07** (`id`) *"soto ayam koya lamongan"* — nDCG=0.0, top hasil=['JATIM_1155', 'JATIM_1157', 'JATIM_0667', 'JATIM_1171', 'JATIM_1156'], target relevan=['JATIM_011', 'JATIM_099']
- **Q09** (`en`) *"volcano sea of sand sunrise"* — nDCG=0.0, top hasil=['JATIM_0139', 'JATIM_0083', 'JATIM_0140', 'JATIM_0158', 'JATIM_0065'], target relevan=['JATIM_002', 'JATIM_001']
- **Q10** (`id`) *"makanan khas surabaya petis udang"* — nDCG=0.3558, top hasil=['JATIM_1152', 'JATIM_1281', 'JATIM_1226', 'JATIM_009', 'JATIM_1267'], target relevan=['JATIM_009', 'JATIM_010']
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.0, top hasil=['JATIM_0335', 'JATIM_0345', 'JATIM_0344', 'JATIM_0032', 'JATIM_0390'], target relevan=['JATIM_370', 'JATIM_371']
- **Q12** (`en`) *"highest mountain java island hiking"* — nDCG=0.0, top hasil=['JATIM_0344', 'JATIM_0345', 'JATIM_0340', 'JATIM_0335', 'JATIM_0389'], target relevan=['JATIM_371', 'JATIM_370']
- **Q13** (`id`) *"air terjun tirai lumajang malang"* — nDCG=0.0, top hasil=['JATIM_0128', 'JATIM_0221', 'JATIM_0135', 'JATIM_0223', 'JATIM_0227'], target relevan=['JATIM_019', 'JATIM_020']
- **Q14** (`en`) *"curtain waterfall lumajang east java"* — nDCG=0.0, top hasil=['JATIM_0221', 'JATIM_0128', 'JATIM_0022', 'JATIM_0021', 'JATIM_0223'], target relevan=['JATIM_020', 'JATIM_019']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_0124', 'JATIM_0140', 'JATIM_0083', 'JATIM_0149', 'JATIM_0110'], target relevan=['JATIM_081', 'JATIM_082']
- **Q16** (`en`) *"surfing big waves alas purwo banyuwangi"* — nDCG=0.0, top hasil=['JATIM_0124', 'JATIM_0153', 'JATIM_0154', 'JATIM_0151', 'JATIM_0082'], target relevan=['JATIM_082', 'JATIM_081']
- **Q17** (`id`) *"danau pegunungan lereng gunung lawu magetan"* — nDCG=0.0, top hasil=['JATIM_0197', 'JATIM_0032', 'JATIM_0028', 'JATIM_0135', 'JATIM_0335'], target relevan=['JATIM_515']
- **Q18** (`id`) *"situs sejarah kerajaan majapahit trowulan"* — nDCG=0.0, top hasil=['JATIM_1026', 'JATIM_1021', 'JATIM_1074', 'JATIM_1078', 'JATIM_1016'], target relevan=['JATIM_273', 'JATIM_274', 'JATIM_400']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_1281', 'JATIM_1226', 'JATIM_1267', 'JATIM_1198', 'JATIM_1218'], target relevan=['JATIM_019', 'JATIM_020']
- **Q20** (`en`) *"fried duck young mango sambal bangkalan"* — nDCG=0.0, top hasil=['JATIM_1145', 'JATIM_1267', 'JATIM_1156', 'JATIM_1155', 'JATIM_1230'], target relevan=['JATIM_1211']

### Mode `hybrid`
- **Q05** (`id`) *"savana banteng situbondo"* — nDCG=0.3196, top hasil=['JATIM_0071', 'JATIM_0651', 'JATIM_1277', 'JATIM_0641', 'JATIM_005'], target relevan=['JATIM_005', 'JATIM_006']
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.0, top hasil=['JATIM_0368', 'JATIM_0319', 'JATIM_0318', 'JATIM_0390', 'JATIM_0389'], target relevan=['JATIM_370', 'JATIM_371']
- **Q12** (`en`) *"highest mountain java island hiking"* — nDCG=0.0, top hasil=['JATIM_0369', 'JATIM_0371', 'JATIM_0365', 'JATIM_0348', 'JATIM_0326'], target relevan=['JATIM_371', 'JATIM_370']
- **Q13** (`id`) *"air terjun tirai lumajang malang"* — nDCG=0.0, top hasil=['JATIM_0221', 'JATIM_0128', 'JATIM_0021', 'JATIM_0022', 'JATIM_0129'], target relevan=['JATIM_019', 'JATIM_020']
- **Q14** (`en`) *"curtain waterfall lumajang east java"* — nDCG=0.0, top hasil=['JATIM_0206', 'JATIM_0020', 'JATIM_0022', 'JATIM_0021', 'JATIM_0196'], target relevan=['JATIM_020', 'JATIM_019']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_0149', 'JATIM_0083', 'JATIM_0124', 'JATIM_0163', 'JATIM_0154'], target relevan=['JATIM_081', 'JATIM_082']
- **Q16** (`en`) *"surfing big waves alas purwo banyuwangi"* — nDCG=0.0, top hasil=['JATIM_0082', 'JATIM_0124', 'JATIM_0152', 'JATIM_0081', 'JATIM_0163'], target relevan=['JATIM_082', 'JATIM_081']
- **Q17** (`id`) *"danau pegunungan lereng gunung lawu magetan"* — nDCG=0.0, top hasil=['JATIM_0197', 'JATIM_0515', 'JATIM_0506', 'JATIM_0160', 'JATIM_0336'], target relevan=['JATIM_515']
- **Q18** (`id`) *"situs sejarah kerajaan majapahit trowulan"* — nDCG=0.0, top hasil=['JATIM_0495', 'JATIM_0273', 'JATIM_0039', 'JATIM_1026', 'JATIM_1025'], target relevan=['JATIM_273', 'JATIM_274', 'JATIM_400']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_1222', 'JATIM_1198', 'JATIM_1228', 'JATIM_1218', 'JATIM_1227'], target relevan=['JATIM_019', 'JATIM_020']
- **Q20** (`en`) *"fried duck young mango sambal bangkalan"* — nDCG=0.0, top hasil=['JATIM_1156', 'JATIM_1212', 'JATIM_1235', 'JATIM_1155', 'JATIM_1218'], target relevan=['JATIM_1211']
