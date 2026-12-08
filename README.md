# Rancangan Website Deployment — Klasifikasi Emosi Anjing (ResNet-50)

Implementasi rancangan deployment dari Laporan Tahap 1 (sub-bab 3.2.6, 4.4, 4.5).
Penanggung jawab: Website & Deployment (Tabel 5.3).

## 1. Ringkasan sistem

| Aspek | Nilai (dari laporan) |
|---|---|
| Model | ResNet-50, dilatih dari awal (bobot acak), FC 4 neuron + Softmax |
| Kelas | angry, happy, relaxed, sad |
| Input | 224×224, RGB (3 ch) **atau** grayscale (1 ch) — dipilih dari hasil eksperimen |
| Preprocessing | resize 224×224, normalisasi x/255 |
| Platform | Streamlit, diakses lewat browser |
| Uji pasca-deploy | 40 citra primer (10 per kelas) |

## 2. Struktur folder

```
deployment/
├── app.py                          # Entry point: tema + memuat halaman
├── views/beranda.py                # Satu-satunya halaman: upload → analisis emosi (Gambar 4.3)
├── core/inference.py               # Preprocessing + load model + predict
├── core/ui.py                      # CSS, warna emosi, komponen tampilan bersama
├── model/
│   ├── config.json                 # Kontrak model (lihat bagian 4)
│   └── resnet50_v2_rgb.pth         # Bobot model terpilih (checkpoint tim model, v2)
├── core/model_def.py               # Arsitektur Custom ResNet-50 lama (tidak dipakai model v2)
├── .streamlit/config.toml
├── Dockerfile                      # Untuk Hugging Face Spaces / hosting Docker
└── requirements.txt                # torch versi CPU agar ringan di hosting
```

## 3. Alur sistem

```
Pengguna ──upload JPG/PNG──▶ views/beranda.py
                               │
                               ▼
               core.preprocess(img, config.json)
               EXIF rotate → RGB/L → resize 224 → /255 → tensor (1,C,224,224)
                               │
                               ▼
               ResNet-50 (CPU, eval, inference_mode) → logits
                               │ softmax
                               ▼
               {angry, happy, relaxed, sad} → label tertinggi + confidence
                               │
                               ▼
               Tampilan: wajah + kalimat hasil + keyakinan + ciri umum + saran + batang probabilitas
```

### Layout halaman utama (pengembangan dari Gambar 4.3)

```
Apa yang sedang                          [wajah]  [wajah]  [wajah]  [wajah]
dirasakan anjingmu?                       Marah    Senang   Santai   Sedih
Unggah foto wajahnya. Model membaca ...
──────────────────────────────────────────────────────────────────────────
Foto                                  Hasil
┌ - - - - - - - - - - - - ┐           (wajah)  Anjing ini tampak senang
  unggah / seret foto                          Model 92% yakin.
└ - - - - - - - - - - - - ┘           ───────────────────────────────────
┃ foto, bingkai tebal     ┃           Ciri umum anjing yang senang
(Baca emosinya) (Ganti foto)          Telinga  rileks atau aktif
> Foto seperti yang dilihat model     Mata     wajah terbuka  ...
                                      Seluruh kemungkinan
                                      [████████████████|██|█|█]
```

Keputusan desain:
- Elemen khas: ilustrasi garis wajah anjing yang digambar dari indikator Tabel 3.3
  (telinga tegak / terkulai / tertarik ke belakang, bentuk mata, mulut). Dipakai sebagai legenda
  dan sebagai wajah hasil, jadi pengguna langsung mengaitkan hasil dengan ciri fisiknya.
- Palet dari dunia mainan anjing: biru kobalt (tali) untuk aksi, kuning bola tenis untuk sorotan,
  tinta navy di atas kertas putih kebiruan. Warna emosi: merah, kuning tua, hijau toska, biru keunguan.
- Huruf: Bricolage Grotesque (judul, dipadatkan), Atkinson Hyperlegible (teks, mudah dibaca awam).
- Rata kiri, dipisah garis tebal, tanpa kartu berbayang dan gradien.
- Hasil ditulis sebagai kalimat. Bila keyakinan < 50%, judul berubah menjadi
  "Antara X dan Y" plus saran foto yang lebih baik.
- Probabilitas ditampilkan sebagai satu batang tersegmen, bukan empat bar terpisah.
- Hanya satu halaman, sesuai ruang lingkup 1.5 (unggah citra, preprocessing otomatis, prediksi 4 kelas).

## 4. Model yang terpasang

| Aspek | Nilai |
|---|---|
| File asal | `Resnet50_RGB.pth` (arsip `_resnet50_v2_RGB_b4_e30_train_only`) → disalin ke `model/resnet50_v2_rgb.pth` |
| Isi | dict checkpoint: `model_state` (state_dict), `class_names`, `history` (loss & accuracy train), `epochs_requested`, `learning_rate` |
| Arsitektur | `torchvision.models.resnet50` (key `downsample`), head `fc = Sequential(Dropout, Linear 2048→4)` → key `fc.1.*`. Dimuat lewat `"architecture": "torchvision_resnet50"`; head Dropout terdeteksi otomatis di `core/inference.py` |
| Input | RGB 224×224, x/255 lalu `Normalize` ImageNet (mean `0.485, 0.456, 0.406`, std `0.229, 0.224, 0.225`). Dicek dari `bn1.running_mean`: korelasi 0,993 dengan Normalize ImageNet, −0,84 tanpa Normalize |
| Kelas | dibaca dari `class_names` di checkpoint: `angry, happy, relaxed, sad` |
| Training | batch 4, lr 0,0001, 30 epoch, hanya data train (checkpoint tidak memuat metrik validasi) |
| Hasil train | epoch 30: loss 0,036, accuracy 98,7% (akurasi train, bukan akurasi uji) |

Model lama (`custom_resnet50_RGB_b4e30lr0,0001.pth`, `CustomResNet50`, val_accuracy ±45,8%) sudah diganti.
Untuk kembali ke model lama: salin bobotnya ke `model/`, set `"architecture": "custom_resnet50"`
dan `mean`/`std` = `null` di `config.json`.

## 4b. Kontrak model (bila model diganti)

Website tidak perlu diubah saat model berganti; cukup ganti isi `model/`.

1. **File bobot** di `model/` (nama diatur `weights` di config), salah satu format:
   - **TorchScript (disarankan)** — tidak tergantung definisi kelas "Custom ResNet-50":
     ```python
     model.eval()
     torch.jit.trace(model, torch.zeros(1, C, 224, 224)).save("best_model.pth")
     ```
   - **state_dict / checkpoint dict** (`model_state` atau `state_dict`) untuk `CustomResNet50`
     (`"architecture": "custom_resnet50"`), atau untuk `torchvision.models.resnet50(num_classes=4)`
     (`"architecture": "torchvision_resnet50"`). Untuk grayscale, `conv1` menerima 1 kanal.
2. **`model/config.json`** diisi sesuai training:
   - `input_mode`: `"rgb"` atau `"grayscale"` (model pemenang eksperimen).
   - `classes`: **urutan indeks output saat training**. `ImageFolder` mengurutkan alfabetis →
     `["angry","happy","relaxed","sad"]`. Salah urutan = label tertukar.
   - `resize_mode`: `"direct"` (stretch), `"pad"` (jaga aspect ratio + padding), atau
     `"center_crop"` — harus sama dengan training.
   - `mean`/`std`: `null` bila hanya x/255; isi bila training memakai `transforms.Normalize`.
   - `metrics.test_accuracy`: akurasi data uji (opsional, untuk dokumentasi).
3. Output model = **logits** (tanpa softmax di dalam model); softmax dilakukan di website.

Bila torch atau bobot belum ada, app tetap bisa dibuka tetapi **tidak menampilkan prediksi apa pun**:
tombol "Baca emosinya" nonaktif dan panel hasil kosong. Tidak ada angka buatan, sehingga setiap
hasil yang tampil pasti berasal dari model.

Daftar telinga/mata/mulut/postur pada hasil adalah ciri umum kelas terprediksi (dari Tabel 3.3),
bukan hasil deteksi per bagian wajah; ResNet-50 hanya mengeluarkan probabilitas 4 kelas.

## 5. Menjalankan lokal

```bash
cd deployment
pip install -r requirements.txt
streamlit run app.py
```

## 6. Opsi hosting

Bobot ResNet-50 4 kelas ≈ 90 MB (float32), di bawah batas keras 100 MB per file GitHub
(GitHub hanya memberi peringatan untuk file > 50 MB), jadi bisa di-push biasa tanpa LFS.

| Opsi | Kelebihan | Catatan |
|---|---|---|
| **Streamlit Community Cloud** (rekomendasi) | Gratis, deploy dari repo GitHub, URL `*.streamlit.app` | Simpan bobot via Git LFS, atau isi `weights_url` (mis. Hugging Face Hub) agar diunduh saat startup. RAM ±1 GB cukup untuk inferensi CPU. App tidur bila lama tak dipakai. |
| Hugging Face Spaces (Docker) | Bobot & app di satu tempat, 16 GB RAM gratis | `Dockerfile` sudah tersedia (port 7860). Buat Space SDK *Docker*, upload isi folder `deployment/`. |
| Lokal + ngrok / laptop | Paling cepat untuk demo kelas | Tidak permanen. |

Langkah Streamlit Community Cloud:
1. Push folder `deployment/` ke repo GitHub (termasuk `model/resnet50_v2_rgb.pth`).
2. share.streamlit.io → New app → pilih repo, branch, `app.py` (set main file path bila di subfolder).
3. Uji 40 citra primer sesuai Gambar 4.4: unggah satu per satu di halaman utama, catat label
   prediksi dan keyakinan di spreadsheet, lalu bandingkan dengan label aktual.

## 7. Checklist integrasi (mitigasi risiko Tabel 5.4)

- [ ] Prediksi 5–10 citra test di notebook training == prediksi di website (cek preprocessing sama).
- [ ] Urutan `classes` sama dengan `train_dataset.class_to_idx`.
- [ ] Model grayscale menerima tensor `(1,1,224,224)`; RGB `(1,3,224,224)`.
- [ ] Waktu inferensi CPU < 3 detik per citra di hosting.
- [ ] Spreadsheet pencatatan data primer siap (nama file, label aktual, prediksi, keyakinan, benar/salah).
