"""Ambil korpus wisata & kuliner Jawa Timur dari Wikipedia ID + EN (API resmi, CC BY-SA).

Langkah:
  1) python src/scrape_wikipedia.py --discover        # cari nama kategori yang benar
  2) edit data/seed_categories.json
  3) python src/scrape_wikipedia.py --depth 2         # ambil korpus
Hasil: data/raw/corpus_jatim_raw.json (skema sama dengan sample_jatim.json).
Pasangan ID-EN ditentukan dari tautan antarbahasa Wikipedia; entity_group = ID Wikidata.
Hanya butuh Python standar (tanpa pip install).
"""
import argparse
import json
import re
import time
import urllib.parse
import urllib.request
from collections import deque
from pathlib import Path

# GANTI dengan email/nama Anda (aturan etiket Wikimedia: User-Agent harus informatif)
UA = "mini-search-engine-jatim/1.0 (tugas kuliah IR; kontak: GANTI-DENGAN-EMAIL-ANDA)"
PAUSE = 0.7  # detik antar-request, supaya sopan terhadap server


CACHE_DIR = Path("data/cache_wiki")  # hasil unduhan disimpan di sini -> bisa dilanjutkan bila terputus


def api(lang, **params):
    import hashlib
    import urllib.error
    params.update(format="json", formatversion=2)
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    cache_file = CACHE_DIR / (hashlib.md5(url.encode()).hexdigest() + ".json")
    if cache_file.exists():
        cached = json.load(open(cache_file, encoding="utf-8"))
        if "error" not in cached:        # cache yang berisi error diabaikan -> diunduh ulang
            return cached
    last = None
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
            if "error" in data:
                last = RuntimeError(str(data["error"].get("code", "error")))
                wait = min(10 * 2 ** attempt, 90)
                print(f"\n  API membalas error ({last}); tunggu {wait} detik lalu coba lagi...")
                time.sleep(wait)
                continue
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            json.dump(data, open(cache_file, "w", encoding="utf-8"))
            time.sleep(PAUSE)
            return data
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 503):
                wait = e.headers.get("Retry-After")
                wait = int(wait) if wait and wait.isdigit() else min(10 * 2 ** attempt, 120)
                print(f"\n  Wikipedia minta pelan-pelan (HTTP {e.code}); tunggu {wait} detik...")
                time.sleep(wait)
            else:
                time.sleep(2 * (attempt + 1))
        except Exception as e:  # noqa
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"gagal memanggil API: {url} ({last})")


def discover(keywords, lang="id"):  # dipanggil dengan keyword argument
    """Cari nama kategori berdasarkan kata kunci; hasil juga disimpan ke reports/discover_<lang>.txt"""
    lines = []
    for kw in keywords:
        lines.append(f"\n# '{kw}'")
        try:
            d = api(lang, action="query", list="search", srnamespace=14, srsearch=kw, srlimit=30)
            for s_ in d.get("query", {}).get("search", []):
                lines.append("   " + s_["title"])
        except Exception as e:  # noqa
            lines.append(f"   (GAGAL: {e}; ulangi perintah nanti)")
        print("\n".join(lines[-31:]))
    Path("reports").mkdir(exist_ok=True)
    Path(f"reports/discover_{lang}.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSemua hasil tersimpan di reports/discover_{lang}.txt")


def category_members(lang, cat):
    """Semua anggota (halaman artikel + subkategori) satu kategori, dengan paginasi."""
    pages, subs, cont = [], [], {}
    while True:
        d = api(lang, action="query", list="categorymembers", cmtitle=cat,
                cmnamespace="0|14", cmlimit=500, **cont)
        for m in d["query"]["categorymembers"]:
            (subs if m["ns"] == 14 else pages).append(m["title"])
        if "continue" not in d:
            return pages, subs
        cont = d["continue"]


def crawl(lang, roots, depth, page_cats=None):
    """BFS kategori sampai kedalaman `depth`. Return {judul_halaman: kategori_akar}."""
    found, seen = {}, set()
    for root in roots:
        q = deque([(root, 0)])
        n_before = len(found)
        while q:
            cat, dd = q.popleft()
            if cat in seen:
                continue
            seen.add(cat)
            pages, subs = category_members(lang, cat)
            if dd == 0 and not pages and not subs:
                print(f"  PERINGATAN: '{cat}' kosong / tidak ada di Wikipedia. "
                      f"Cek nama persisnya dengan --discover.")
            for p in pages:
                found.setdefault(p, root)
                if page_cats is not None:
                    page_cats.setdefault(p, set()).add(cat)
            if dd < depth:
                q.extend((s, dd + 1) for s in subs)
        print(f"  {root}: +{len(found) - n_before} halaman")
    return found


def fetch_extracts(lang, titles, with_langlinks=False):
    """Ambil paragraf pembuka (plain text), ID Wikidata, dan (opsional) judul EN."""
    out = {}
    titles = list(titles)
    for i in range(0, len(titles), 20):
        batch = titles[i:i + 20]
        params = dict(action="query", prop="extracts|pageprops" + ("|langlinks" if with_langlinks else ""),
                      exintro=1, explaintext=1, exlimit=20, ppprop="wikibase_item|disambiguation",
                      redirects=1, titles="|".join(batch))
        if with_langlinks:
            params.update(lllang="en", lllimit=500)
        cont = {}
        while True:
            d = api(lang, **params, **cont)
            for p in d["query"].get("pages", []):
                if p.get("missing"):
                    continue
                e = out.setdefault(p["title"], {})
                if p.get("extract"):
                    e["extract"] = p["extract"]
                pp = p.get("pageprops", {})
                if "wikibase_item" in pp:
                    e["qid"] = pp["wikibase_item"]
                if "disambiguation" in pp:
                    e["disambig"] = True
                for ll in p.get("langlinks", []):
                    e["en_title"] = ll["title"]
            if "continue" not in d:
                break
            cont = d["continue"]
        print(f"  {lang}: {min(i + 20, len(titles))}/{len(titles)} halaman", end="\r")
    print()
    return out


def trim(text, max_words):
    text = re.sub(r"\s+", " ", text).strip()
    words = text.split()
    if len(words) <= max_words:
        return text
    cut = " ".join(words[:max_words])
    m = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    return cut[:m + 1] if m > len(cut) * 0.5 else cut


MIN_WORDS = 15


def reject_reason(title, e):
    """None bila layak dipakai; selain itu alasan dibuang."""
    if e.get("disambig"):
        return "halaman disambiguasi"
    if not e.get("extract"):
        return "tanpa teks pembuka"
    if re.match(r"^(Daftar|List of)\b", title):
        return "halaman daftar"
    if len(e["extract"].split()) < MIN_WORDS:
        return f"teks < {MIN_WORDS} kata"
    return None


def usable(title, e, min_words=None):
    return reject_reason(title, e) is None


def wiki_url(lang, title):
    return f"https://{lang}.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--discover", action="store_true", help="cari nama kategori lalu keluar")
    ap.add_argument("--email", default=None, help="email Anda (dipakai di User-Agent Wikimedia)")
    ap.add_argument("--lang", default="id", help="bahasa Wikipedia untuk --discover (id/en)")
    ap.add_argument("--keywords", nargs="+", default=None,
                    help="kata kunci untuk --discover (default: daftar bawaan)")
    ap.add_argument("--config", default="data/seed_categories.json")
    ap.add_argument("--depth", type=int, default=2, help="kedalaman subkategori")
    ap.add_argument("--max-words", type=int, default=120)
    ap.add_argument("--min-words", type=int, default=15,
                    help="teks pembuka lebih pendek dari ini dibuang (turunkan ke 8-10 bila banyak terbuang)")
    ap.add_argument("--sample", default="data/raw/sample_jatim.json")
    ap.add_argument("--out", default="data/raw/corpus_jatim_raw.json")
    a = ap.parse_args()
    global UA, MIN_WORDS
    if a.email:
        UA = f"mini-search-engine-jatim/1.0 (tugas kuliah IR; kontak: {a.email})"
    MIN_WORDS = a.min_words
    print("== scrape_wikipedia.py VERSI 4 (laporan pembuangan + --min-words) ==")

    if a.discover:
        discover(lang=a.lang, keywords=a.keywords or ["wisata Jawa Timur", "objek wisata Jawa Timur",
                                "kuliner Jawa Timur", "makanan khas Jawa Timur",
                                "gunung Jawa Timur", "pantai Jawa Timur",
                                "candi Jawa Timur", "air terjun Jawa Timur"])
        return

    cfg = json.load(open(a.config, encoding="utf-8"))
    print("Kategori terbaca dari", a.config, "->",
          ", ".join(f"{k}={len(cfg.get(k, []))}" for k in
                    ("wisata", "kuliner", "en_wisata", "en_kuliner")))
    if not cfg.get("en_wisata") and not cfg.get("en_kuliner"):
        print("PERINGATAN: en_wisata dan en_kuliner KOSONG -> tidak ada artikel Inggris "
              "tambahan yang akan diambil.")
    docs, used_urls = [], set()
    if Path(a.sample).exists():
        docs = json.load(open(a.sample, encoding="utf-8"))
        used_urls = {d["source_url"] for d in docs}
        print(f"Memuat {len(docs)} dokumen sampel awal")

    id_pages = {}
    id_cats, en_cats = {}, {}   # judul halaman -> set kategori langsung (untuk qrels otomatis)
    for cat_label in ("wisata", "kuliner"):
        print(f"[{cat_label}] crawl kategori (kedalaman {a.depth})")
        for title, root in crawl("id", cfg[cat_label], a.depth, id_cats).items():
            id_pages.setdefault(title, cat_label)   # wisata menang bila muncul di dua kategori
    print(f"Total halaman ID kandidat: {len(id_pages)}")
    if not id_pages:
        raise SystemExit("\nTidak ada halaman ditemukan. Semua nama kategori di "
                         "seed_categories.json kemungkinan salah. Jalankan --discover, "
                         "lalu perbaiki file itu.")

    id_ex = fetch_extracts("id", id_pages, with_langlinks=True)
    from collections import Counter
    rej = Counter(reject_reason(t, e) or "LAYAK" for t, e in id_ex.items())
    print("Hasil seleksi halaman ID:", dict(rej))
    print(f"  (halaman ditemukan tapi tidak ada di hasil API: {len(id_pages) - len(id_ex)})")
    en_titles = {e["en_title"] for t, e in id_ex.items() if usable(t, e) and "en_title" in e}
    en_ex = fetch_extracts("en", en_titles)

    n = len(docs)
    def add(lang, title, e, category, qid, cats=()):
        nonlocal n
        url = wiki_url(lang, title)
        if url in used_urls:
            return
        used_urls.add(url)
        n += 1
        docs.append({
            "doc_id": f"JATIM_{n:04d}", "title": title, "category": category,
            "region": "Jawa Timur", "lang": lang, "text": trim(e["extract"], a.max_words),
            "source_name": "Wikipedia Indonesia" if lang == "id" else "English Wikipedia",
            "source_url": url, "license_or_access": "CC BY-SA 4.0 / Publik",
            "entity_group": qid, "categories": sorted(cats)})

    for title, e in id_ex.items():
        if not usable(title, e):
            continue
        cat = id_pages.get(title) or id_pages.get(e.get("redirected_from", ""), "wisata")
        add("id", title, e, cat, e.get("qid"), id_cats.get(title, ()))
        en = e.get("en_title")
        if en and en in en_ex and usable(en, en_ex[en]):
            add("en", en, en_ex[en], cat, e.get("qid"))

    # ---- tambahan: artikel Inggris langsung dari kategori Wikipedia Inggris ----
    en_pages = {}
    for cat_label in ("wisata", "kuliner"):
        roots = cfg.get("en_" + cat_label, [])
        if roots:
            print(f"[en_{cat_label}] crawl kategori Wikipedia Inggris (kedalaman {a.depth})")
            for title in crawl("en", roots, a.depth, en_cats):
                en_pages.setdefault(title, cat_label)
    if en_pages:
        print(f"Total halaman EN kandidat: {len(en_pages)}")
        extra = fetch_extracts("en", [t for t in en_pages if t not in en_ex])
        en_ex.update(extra)
        print("Hasil seleksi halaman EN langsung:",
              dict(Counter(reject_reason(t, e) or "LAYAK" for t, e in extra.items())))
        for title, cat in en_pages.items():
            e = en_ex.get(title)
            if e and usable(title, e):
                add("en", title, e, cat, e.get("qid"), en_cats.get(title, ()))

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump(docs, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    nid = sum(d["lang"] == "id" for d in docs)
    print(f"\nSELESAI: {len(docs)} dokumen (ID={nid}, EN={len(docs) - nid}) -> {a.out}")
    if len(docs) < 1000:
        print("Belum 1000: tambah kategori di seed_categories.json atau naikkan --depth.")


if __name__ == "__main__":
    main()
