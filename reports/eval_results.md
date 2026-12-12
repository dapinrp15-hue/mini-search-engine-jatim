# Hasil Evaluasi Retrieval — Mini Search Engine Jatim

| Mode | K | P@K | Recall@K | MAP@K | MRR@K | nDCG@K | Avg Latency (ms) | Peak Mem (MB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `bm25` | 5 | 0.2700 | 0.7333 | 0.5925 | 0.7517 | 0.7148 | 120.41 | 28.91 |
| `tfidf` | 5 | 0.2700 | 0.7333 | 0.5975 | 0.8042 | 0.7476 | 4.43 | 0.31 |
| `dense` | 5 | 0.0700 | 0.2000 | 0.1067 | 0.1183 | 0.1360 | 90.01 | 0.07 |
| `hybrid` | 5 | 0.2100 | 0.5917 | 0.4125 | 0.5625 | 0.5450 | 111.79 | 0.24 |

## Analisis Error (nDCG < 0.5)

### Mode `bm25`
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.3196, top hasil=['JATIM_320', 'JATIM_368', 'JATIM_348', 'JATIM_319', 'JATIM_370'], target relevan=['JATIM_370', 'JATIM_371']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_149', 'JATIM_083', 'JATIM_154', 'JATIM_163', 'JATIM_124'], target relevan=['JATIM_081', 'JATIM_082']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_1228', 'JATIM_1227', 'JATIM_1234', 'JATIM_1204', 'JATIM_1259'], target relevan=['JATIM_019', 'JATIM_020']

### Mode `tfidf`
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.4131, top hasil=['JATIM_368', 'JATIM_320', 'JATIM_370', 'JATIM_348', 'JATIM_378'], target relevan=['JATIM_370', 'JATIM_371']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_083', 'JATIM_149', 'JATIM_085', 'JATIM_124', 'JATIM_154'], target relevan=['JATIM_081', 'JATIM_082']
- **Q17** (`id`) *"danau pegunungan lereng gunung lawu magetan"* — nDCG=0.4307, top hasil=['JATIM_342', 'JATIM_1278', 'JATIM_492', 'JATIM_515', 'JATIM_343'], target relevan=['JATIM_515']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_1227', 'JATIM_1228', 'JATIM_1221', 'JATIM_1219', 'JATIM_1234'], target relevan=['JATIM_019', 'JATIM_020']

### Mode `dense`
- **Q01** (`id`) *"rawon surabaya"* — nDCG=0.0, top hasil=['JATIM_428', 'JATIM_1152', 'JATIM_1250', 'JATIM_429', 'JATIM_009'], target relevan=['JATIM_007', 'JATIM_008']
- **Q02** (`en`) *"dark beef soup east java"* — nDCG=0.4573, top hasil=['JATIM_1266', 'JATIM_1170', 'JATIM_007', 'JATIM_1181', 'JATIM_008'], target relevan=['JATIM_008', 'JATIM_007']
- **Q03** (`id`) *"pemandangan matahari terbit bromo"* — nDCG=0.0, top hasil=['JATIM_139', 'JATIM_1289', 'JATIM_059', 'JATIM_154', 'JATIM_083'], target relevan=['JATIM_001', 'JATIM_002']
- **Q05** (`id`) *"savana banteng situbondo"* — nDCG=0.4131, top hasil=['JATIM_054', 'JATIM_104', 'JATIM_005', 'JATIM_191', 'JATIM_188'], target relevan=['JATIM_005', 'JATIM_006']
- **Q06** (`en`) *"boiled beef snout petis sauce"* — nDCG=0.0, top hasil=['JATIM_1170', 'JATIM_1266', 'JATIM_1181', 'JATIM_897', 'JATIM_1156'], target relevan=['JATIM_010', 'JATIM_009']
- **Q07** (`id`) *"soto ayam koya lamongan"* — nDCG=0.0, top hasil=['JATIM_1154', 'JATIM_1156', 'JATIM_667', 'JATIM_1155', 'JATIM_1170'], target relevan=['JATIM_011', 'JATIM_099']
- **Q09** (`en`) *"volcano sea of sand sunrise"* — nDCG=0.0, top hasil=['JATIM_139', 'JATIM_083', 'JATIM_140', 'JATIM_158', 'JATIM_065'], target relevan=['JATIM_002', 'JATIM_001']
- **Q10** (`id`) *"makanan khas surabaya petis udang"* — nDCG=0.0, top hasil=['JATIM_1266', 'JATIM_1152', 'JATIM_1268', 'JATIM_1280', 'JATIM_1225'], target relevan=['JATIM_009', 'JATIM_010']
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.0, top hasil=['JATIM_344', 'JATIM_345', 'JATIM_335', 'JATIM_032', 'JATIM_364'], target relevan=['JATIM_370', 'JATIM_371']
- **Q12** (`en`) *"highest mountain java island hiking"* — nDCG=0.0, top hasil=['JATIM_344', 'JATIM_345', 'JATIM_323', 'JATIM_368', 'JATIM_349'], target relevan=['JATIM_371', 'JATIM_370']
- **Q13** (`id`) *"air terjun tirai lumajang malang"* — nDCG=0.0, top hasil=['JATIM_128', 'JATIM_221', 'JATIM_135', 'JATIM_223', 'JATIM_227'], target relevan=['JATIM_019', 'JATIM_020']
- **Q14** (`en`) *"curtain waterfall lumajang east java"* — nDCG=0.0, top hasil=['JATIM_221', 'JATIM_128', 'JATIM_022', 'JATIM_021', 'JATIM_223'], target relevan=['JATIM_020', 'JATIM_019']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_140', 'JATIM_124', 'JATIM_139', 'JATIM_083', 'JATIM_149'], target relevan=['JATIM_081', 'JATIM_082']
- **Q16** (`en`) *"surfing big waves alas purwo banyuwangi"* — nDCG=0.3196, top hasil=['JATIM_124', 'JATIM_153', 'JATIM_154', 'JATIM_151', 'JATIM_082'], target relevan=['JATIM_082', 'JATIM_081']
- **Q17** (`id`) *"danau pegunungan lereng gunung lawu magetan"* — nDCG=0.0, top hasil=['JATIM_197', 'JATIM_032', 'JATIM_028', 'JATIM_506', 'JATIM_135'], target relevan=['JATIM_515']
- **Q18** (`id`) *"situs sejarah kerajaan majapahit trowulan"* — nDCG=0.0, top hasil=['JATIM_1026', 'JATIM_1021', 'JATIM_1074', 'JATIM_1078', 'JATIM_1016'], target relevan=['JATIM_273', 'JATIM_274', 'JATIM_400']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_1238', 'JATIM_1217', 'JATIM_1221', 'JATIM_1231', 'JATIM_1266'], target relevan=['JATIM_019', 'JATIM_020']
- **Q20** (`en`) *"fried duck young mango sambal bangkalan"* — nDCG=0.0, top hasil=['JATIM_1154', 'JATIM_1266', 'JATIM_1155', 'JATIM_1229', 'JATIM_1156'], target relevan=['JATIM_1211']

### Mode `hybrid`
- **Q10** (`id`) *"makanan khas surabaya petis udang"* — nDCG=0.0, top hasil=['JATIM_1266', 'JATIM_1268', 'JATIM_1189', 'JATIM_1152', 'JATIM_1262'], target relevan=['JATIM_009', 'JATIM_010']
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.0, top hasil=['JATIM_368', 'JATIM_320', 'JATIM_319', 'JATIM_318', 'JATIM_390'], target relevan=['JATIM_370', 'JATIM_371']
- **Q13** (`id`) *"air terjun tirai lumajang malang"* — nDCG=0.0, top hasil=['JATIM_221', 'JATIM_128', 'JATIM_021', 'JATIM_022', 'JATIM_129'], target relevan=['JATIM_019', 'JATIM_020']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_149', 'JATIM_083', 'JATIM_124', 'JATIM_154', 'JATIM_059'], target relevan=['JATIM_081', 'JATIM_082']
- **Q18** (`id`) *"situs sejarah kerajaan majapahit trowulan"* — nDCG=0.4582, top hasil=['JATIM_495', 'JATIM_273', 'JATIM_039', 'JATIM_1026', 'JATIM_1025'], target relevan=['JATIM_273', 'JATIM_274', 'JATIM_400']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_1221', 'JATIM_1227', 'JATIM_1217', 'JATIM_1233', 'JATIM_889'], target relevan=['JATIM_019', 'JATIM_020']
- **Q20** (`en`) *"fried duck young mango sambal bangkalan"* — nDCG=0.4307, top hasil=['JATIM_1155', 'JATIM_1154', 'JATIM_894', 'JATIM_1211', 'JATIM_1233'], target relevan=['JATIM_1211']
