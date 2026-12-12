import json
from pathlib import Path

POOL_PATH = Path("data/eval/pool_candidates.json")

SCORES = {
    "Q01": {
        2: ["JATIM_001"],
        1: ["JATIM_0341", "JATIM_0357", "JATIM_0381", "JATIM_0383"],
    },
    "Q02": {
        2: ["JATIM_003", "JATIM_004"],
        1: ["JATIM_0160", "JATIM_0382", "JATIM_0124", "JATIM_0161"],
    },
    "Q03": {
        2: ["JATIM_0019", "JATIM_0020"],
        1: ["JATIM_0021", "JATIM_0022", "JATIM_0023", "JATIM_0114", "JATIM_0123"],
    },
    "Q04": {
        2: ["JATIM_0059", "JATIM_0097", "JATIM_0110", "JATIM_0158"],
        1: ["JATIM_0041", "JATIM_0042", "JATIM_0061", "JATIM_0062", "JATIM_0063", "JATIM_0064", "JATIM_0065", "JATIM_0094"],
    },
    "Q05": {
        2: ["JATIM_005", "JATIM_006"],
        1: ["JATIM_0323", "JATIM_1121"],
    },
    "Q06": {
        2: ["JATIM_0039", "JATIM_0273", "JATIM_0400", "JATIM_0401", "JATIM_0415", "JATIM_0421", "JATIM_0449", "JATIM_0467"],
        1: ["JATIM_0398", "JATIM_0409", "JATIM_0412", "JATIM_0450"],
    },
    "Q07": {
        2: ["JATIM_0203", "JATIM_0204"],
        1: ["JATIM_0277", "JATIM_0278", "JATIM_0294", "JATIM_0298", "JATIM_0312", "JATIM_0314"],
    },
    "Q08": {
        2: ["JATIM_0015", "JATIM_0122", "JATIM_0213"],
        1: ["JATIM_0070", "JATIM_0102", "JATIM_0112", "JATIM_0253", "JATIM_0254", "JATIM_0257", "JATIM_0267", "JATIM_0281"],
    },
    "Q09": {
        2: [
            "JATIM_0166", "JATIM_0167", "JATIM_0169", "JATIM_0170",
            "JATIM_0171", "JATIM_0172", "JATIM_0175", "JATIM_0210",
            "JATIM_0224", "JATIM_0225", "JATIM_0226", "JATIM_1139",
        ],
    },
    "Q10": {
        2: ["JATIM_007"],
        1: ["JATIM_1152", "JATIM_1260"],
    },
    "Q11": {
        2: ["JATIM_009", "JATIM_010"],
        1: ["JATIM_1190", "JATIM_1198", "JATIM_1226", "JATIM_1243", "JATIM_1244", "JATIM_1245", "JATIM_1254", "JATIM_1278"],
    },
    "Q12": {
        2: ["JATIM_011", "JATIM_012", "JATIM_1153"],
        1: ["JATIM_0099", "JATIM_0174", "JATIM_0254", "JATIM_0257", "JATIM_0353", "JATIM_1243", "JATIM_1244", "JATIM_1270"],
    },
    "Q13": {
        2: ["JATIM_002"],
        1: ["JATIM_0047", "JATIM_0329", "JATIM_1121", "JATIM_1122"],
    },
    "Q14": {
        2: ["JATIM_003", "JATIM_004"],
        1: ["JATIM_0160", "JATIM_1299"],
    },
    "Q15": {
        2: ["JATIM_0019", "JATIM_0020"],
        1: ["JATIM_0045", "JATIM_0206"],
    },
    "Q16": {
        2: ["JATIM_0231", "JATIM_1310"],
        1: ["JATIM_0036", "JATIM_0365", "JATIM_0666"],
    },
    "Q17": {
        2: ["JATIM_006"],
        1: ["JATIM_1122", "JATIM_1297", "JATIM_1305"],
    },
    "Q18": {
        2: ["JATIM_007", "JATIM_008"],
        1: ["JATIM_1251", "JATIM_1260"],
    },
    "Q19": {
        2: ["JATIM_009", "JATIM_010"],
        1: ["JATIM_1152", "JATIM_1197", "JATIM_1243", "JATIM_1244", "JATIM_1245"],
    },
    "Q20": {
        2: ["JATIM_1129", "JATIM_1157", "JATIM_1246", "JATIM_1263"],
        1: ["JATIM_1118", "JATIM_1125", "JATIM_1207"],
    },
}


def main():
    pool = json.loads(POOL_PATH.read_text(encoding="utf-8"))
    for qid, items in pool.items():
        q_map = {}
        for rel_val, doc_ids in SCORES.get(qid, {}).items():
            for did in doc_ids:
                q_map[did] = rel_val
        for item in items:
            item["relevance"] = q_map.get(item["doc_id"], 0)

    POOL_PATH.write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Berhasil mengisi relevance pada {POOL_PATH}")


if __name__ == "__main__":
    main()