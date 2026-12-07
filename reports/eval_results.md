# Hasil Evaluasi Retrieval — Mini Search Engine Jatim

| Mode | K | P@K | Recall@K | MAP@K | MRR@K | nDCG@K | Avg Latency (ms) | Peak Mem (MB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `bm25` | 5 | 0.1600 | 0.4000 | 0.3833 | 0.5000 | 0.4616 | 2.51 | 0.32 |
| `tfidf` | 5 | 0.1600 | 0.4000 | 0.3833 | 0.5000 | 0.4616 | 3.21 | 0.02 |
| `dense` | 5 | 0.1600 | 0.4000 | 0.3383 | 0.4017 | 0.3911 | 45.83 | 0.07 |
| `hybrid` | 5 | 0.1800 | 0.4500 | 0.4083 | 0.4750 | 0.4610 | 38.73 | 0.06 |

## Analisis Error (nDCG < 0.5)

### Mode `bm25`
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_007'], target relevan=['JATIM_013', 'JATIM_014']
- **Q12** (`en`) *"highest mountain java island hiking"* — nDCG=0.0, top hasil=['JATIM_006', 'JATIM_002', 'JATIM_005', 'JATIM_004'], target relevan=['JATIM_014', 'JATIM_013']
- **Q13** (`id`) *"air terjun tirai lumajang malang"* — nDCG=0.0, top hasil=['JATIM_012'], target relevan=['JATIM_015', 'JATIM_016']
- **Q14** (`en`) *"curtain waterfall lumajang east java"* — nDCG=0.0, top hasil=['JATIM_006', 'JATIM_002', 'JATIM_004', 'JATIM_005', 'JATIM_008'], target relevan=['JATIM_016', 'JATIM_015']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_003'], target relevan=['JATIM_021', 'JATIM_022']
- **Q16** (`en`) *"surfing big waves alas purwo banyuwangi"* — nDCG=0.0, top hasil=['JATIM_003'], target relevan=['JATIM_022', 'JATIM_021']
- **Q17** (`id`) *"danau pegunungan lereng gunung lawu magetan"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_003'], target relevan=['JATIM_027', 'JATIM_028']
- **Q18** (`id`) *"situs sejarah kerajaan majapahit trowulan"* — nDCG=0.0, top hasil=[], target relevan=['JATIM_037', 'JATIM_038']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_009', 'JATIM_003'], target relevan=['JATIM_073', 'JATIM_074']
- **Q20** (`en`) *"fried duck young mango sambal bangkalan"* — nDCG=0.0, top hasil=[], target relevan=['JATIM_078', 'JATIM_077']

### Mode `tfidf`
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_007'], target relevan=['JATIM_013', 'JATIM_014']
- **Q12** (`en`) *"highest mountain java island hiking"* — nDCG=0.0, top hasil=['JATIM_006', 'JATIM_005', 'JATIM_002', 'JATIM_004'], target relevan=['JATIM_014', 'JATIM_013']
- **Q13** (`id`) *"air terjun tirai lumajang malang"* — nDCG=0.0, top hasil=['JATIM_012'], target relevan=['JATIM_015', 'JATIM_016']
- **Q14** (`en`) *"curtain waterfall lumajang east java"* — nDCG=0.0, top hasil=['JATIM_006', 'JATIM_002', 'JATIM_004', 'JATIM_005', 'JATIM_008'], target relevan=['JATIM_016', 'JATIM_015']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_003'], target relevan=['JATIM_021', 'JATIM_022']
- **Q16** (`en`) *"surfing big waves alas purwo banyuwangi"* — nDCG=0.0, top hasil=['JATIM_003'], target relevan=['JATIM_022', 'JATIM_021']
- **Q17** (`id`) *"danau pegunungan lereng gunung lawu magetan"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_003'], target relevan=['JATIM_027', 'JATIM_028']
- **Q18** (`id`) *"situs sejarah kerajaan majapahit trowulan"* — nDCG=0.0, top hasil=[], target relevan=['JATIM_037', 'JATIM_038']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_009', 'JATIM_003'], target relevan=['JATIM_073', 'JATIM_074']
- **Q20** (`en`) *"fried duck young mango sambal bangkalan"* — nDCG=0.0, top hasil=[], target relevan=['JATIM_078', 'JATIM_077']

### Mode `dense`
- **Q05** (`id`) *"savana banteng situbondo"* — nDCG=0.3196, top hasil=['JATIM_010', 'JATIM_012', 'JATIM_009', 'JATIM_011', 'JATIM_005'], target relevan=['JATIM_005', 'JATIM_006']
- **Q06** (`en`) *"boiled beef snout petis sauce"* — nDCG=0.4131, top hasil=['JATIM_008', 'JATIM_007', 'JATIM_010', 'JATIM_012', 'JATIM_011'], target relevan=['JATIM_010', 'JATIM_009']
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.0, top hasil=['JATIM_002', 'JATIM_001', 'JATIM_004', 'JATIM_003', 'JATIM_005'], target relevan=['JATIM_013', 'JATIM_014']
- **Q12** (`en`) *"highest mountain java island hiking"* — nDCG=0.0, top hasil=['JATIM_002', 'JATIM_001', 'JATIM_006', 'JATIM_004', 'JATIM_005'], target relevan=['JATIM_014', 'JATIM_013']
- **Q13** (`id`) *"air terjun tirai lumajang malang"* — nDCG=0.0, top hasil=['JATIM_003', 'JATIM_004', 'JATIM_001', 'JATIM_010', 'JATIM_011'], target relevan=['JATIM_015', 'JATIM_016']
- **Q14** (`en`) *"curtain waterfall lumajang east java"* — nDCG=0.0, top hasil=['JATIM_003', 'JATIM_004', 'JATIM_001', 'JATIM_002', 'JATIM_009'], target relevan=['JATIM_016', 'JATIM_015']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_003', 'JATIM_002', 'JATIM_012', 'JATIM_010'], target relevan=['JATIM_021', 'JATIM_022']
- **Q16** (`en`) *"surfing big waves alas purwo banyuwangi"* — nDCG=0.0, top hasil=['JATIM_010', 'JATIM_009', 'JATIM_001', 'JATIM_012', 'JATIM_003'], target relevan=['JATIM_022', 'JATIM_021']
- **Q17** (`id`) *"danau pegunungan lereng gunung lawu magetan"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_003', 'JATIM_002', 'JATIM_004', 'JATIM_006'], target relevan=['JATIM_027', 'JATIM_028']
- **Q18** (`id`) *"situs sejarah kerajaan majapahit trowulan"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_011', 'JATIM_002', 'JATIM_005', 'JATIM_003'], target relevan=['JATIM_037', 'JATIM_038']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_009', 'JATIM_010', 'JATIM_011', 'JATIM_012', 'JATIM_007'], target relevan=['JATIM_073', 'JATIM_074']
- **Q20** (`en`) *"fried duck young mango sambal bangkalan"* — nDCG=0.0, top hasil=['JATIM_011', 'JATIM_012', 'JATIM_009', 'JATIM_010', 'JATIM_007'], target relevan=['JATIM_078', 'JATIM_077']

### Mode `hybrid`
- **Q11** (`id`) *"gunung tertinggi pulau jawa pendakian"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_002', 'JATIM_003', 'JATIM_004', 'JATIM_005'], target relevan=['JATIM_013', 'JATIM_014']
- **Q12** (`en`) *"highest mountain java island hiking"* — nDCG=0.0, top hasil=['JATIM_002', 'JATIM_006', 'JATIM_001', 'JATIM_005', 'JATIM_004'], target relevan=['JATIM_014', 'JATIM_013']
- **Q13** (`id`) *"air terjun tirai lumajang malang"* — nDCG=0.0, top hasil=['JATIM_003', 'JATIM_001', 'JATIM_012', 'JATIM_004', 'JATIM_002'], target relevan=['JATIM_015', 'JATIM_016']
- **Q14** (`en`) *"curtain waterfall lumajang east java"* — nDCG=0.0, top hasil=['JATIM_004', 'JATIM_002', 'JATIM_006', 'JATIM_003', 'JATIM_001'], target relevan=['JATIM_016', 'JATIM_015']
- **Q15** (`id`) *"pantai ombak besar berselancar banyuwangi"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_003', 'JATIM_002', 'JATIM_006', 'JATIM_004'], target relevan=['JATIM_021', 'JATIM_022']
- **Q16** (`en`) *"surfing big waves alas purwo banyuwangi"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_003', 'JATIM_002', 'JATIM_010', 'JATIM_009'], target relevan=['JATIM_022', 'JATIM_021']
- **Q17** (`id`) *"danau pegunungan lereng gunung lawu magetan"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_003', 'JATIM_002', 'JATIM_004', 'JATIM_005'], target relevan=['JATIM_027', 'JATIM_028']
- **Q18** (`id`) *"situs sejarah kerajaan majapahit trowulan"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_002', 'JATIM_003', 'JATIM_005', 'JATIM_011'], target relevan=['JATIM_037', 'JATIM_038']
- **Q19** (`id`) *"nasi sayuran sambal kacang pedas banyuwangi"* — nDCG=0.0, top hasil=['JATIM_009', 'JATIM_003', 'JATIM_010', 'JATIM_007', 'JATIM_002'], target relevan=['JATIM_073', 'JATIM_074']
- **Q20** (`en`) *"fried duck young mango sambal bangkalan"* — nDCG=0.0, top hasil=['JATIM_001', 'JATIM_003', 'JATIM_011', 'JATIM_009', 'JATIM_007'], target relevan=['JATIM_078', 'JATIM_077']
