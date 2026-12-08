import streamlit as st
from PIL import Image, UnidentifiedImageError

from core import ui
from core.inference import preview_image

clf = ui.get_classifier()
cfg = clf.cfg
st.session_state.setdefault("uploader_key", 0)

ui.intro(
    "Apa yang sedang dirasakan anjingmu?",
    "Unggah foto wajahnya. Model membaca posisi telinga, mata, mulut, dan postur, "
    "lalu memperkirakan apakah ia sedang marah, senang, santai, atau sedih.",
)

left, right = st.columns([1, 1.15], gap="large")

with left:
    ui.col_head("Foto", "Satu anjing, menghadap kamera, wajah terlihat jelas. JPG atau PNG, maksimal 10 MB.")
    file = st.file_uploader(
        "Pilih foto anjing", type=["jpg", "jpeg", "png"], label_visibility="collapsed",
        key=f"uploader_{st.session_state.uploader_key}",
    )
    img = None
    if file is not None:
        try:
            img = Image.open(file)
            img.load()
        except (UnidentifiedImageError, OSError):
            st.error("File ini tidak bisa dibuka sebagai gambar. Pilih file JPG atau PNG lain.")
    if img is not None:
        st.image(img, width="stretch")

    b1, b2 = st.columns([1.4, 1])
    predict = b1.button("Baca emosinya", type="primary", disabled=img is None or not clf.ready,
                        width="stretch")
    if img is not None and b2.button("Ganti foto", width="stretch"):
        st.session_state.uploader_key += 1
        st.session_state.pop("result", None)
        st.rerun()

    if img is not None:
        with st.expander("Foto seperti yang dilihat model"):
            st.image(preview_image(img, cfg), width=224,
                     caption=f"Diperkecil ke {cfg.img_size}x{cfg.img_size} piksel, {cfg.input_mode}")

with right:
    ui.col_head("Hasil")
    if predict and img is not None and clf.ready:
        with st.spinner("Membaca ekspresi..."):
            st.session_state["result"] = (file.file_id, clf.predict(img))

    saved = st.session_state.get("result")
    if saved and file is not None and saved[0] == file.file_id:
        ui.result(saved[1])
    elif img is not None:
        if clf.ready:
            ui.waiting("Fotonya sudah masuk", "Tekan Baca emosinya untuk melihat hasilnya.")
    else:
        ui.waiting("Belum ada foto", "Hasil akan muncul di sini setelah kamu mengunggah foto.")
