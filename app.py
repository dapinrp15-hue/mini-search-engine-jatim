
import time
import streamlit as st

from src.search import search_documents

st.set_page_config(page_title="Pencarian Wisata & Kuliner Jatim", layout="wide")
st.title("Pencarian Wisata & Kuliner Jawa Timur (ID–EN)")
st.caption("Bandingkan pencarian leksikal (BM25 / TF-IDF), Dense Embeddings, dan Hybrid RRF")

LANG_MAP = {
    "Semua": None,
    "Indonesia": "id",
    "English": "en",
}
CAT_MAP = {
    "Semua": None,
    "Wisata": "wisata",
    "Kuliner": "kuliner",
}

query = st.text_input(
    "Masukkan kueri (Bahasa Indonesia atau Inggris)",
    value="",
    placeholder="Contoh: Gunung Semeru, Tumpak Sewu, rawon, atau Bebek Sinjay",
    key="query_input",
)

col1, col2, col3, col4 = st.columns(4)
with col1:
    mode = st.selectbox("Mode Retrieval", ["bm25", "tfidf", "dense", "hybrid"])
with col2:
    top_k = st.slider("Top-K", min_value=1, max_value=10, value=5)
with col3:
    lang_filter = st.selectbox("Bahasa", ["Semua", "Indonesia", "English"])
with col4:
    cat_filter = st.selectbox("Kategori", ["Semua", "Wisata", "Kuliner"])

if st.button("Cari", type="primary") or query.strip():
    if not query.strip():
        st.warning("Silakan masukkan kueri terlebih dahulu.")
    else:
        t0 = time.perf_counter()
        items = search_documents(
            query=query.strip(),
            mode=mode,
            k=top_k,
            lang=LANG_MAP[lang_filter],
            category=CAT_MAP[cat_filter],
        )
        ms = (time.perf_counter() - t0) * 1000
        st.info(f'Ditemukan {len(items)} hasil untuk **"{query.strip()}"** (`mode={mode}`, `{ms:.1f} ms`)')

        for item in items:
            with st.container(border=True):
                st.markdown(
                    f"**#{item['rank']} — {item['title']}** `[{item['doc_id']}]` "
                    f"| Skor: `{item['score']:.4f}`"
                )
                st.write(
                    f"Bahasa: `{item['lang']}` • Kategori: `{item['category']}` • "
                    f"Wilayah: `{item['region']}`"
                )
                st.write(item["snippet"])
                if item["source_url"]:
                    st.markdown(f"Sumber: [{item['source_name']}]({item['source_url']})")
                else:
                    st.write(f"Sumber: {item['source_name']}")