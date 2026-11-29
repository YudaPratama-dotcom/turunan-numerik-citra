# Aplikasi Turunan Numerik & Deteksi Tepi Citra Digital

Aplikasi interaktif terpadu untuk menyelesaikan persoalan turunan numerik 1 dimensi (data tabel & fungsi matematika) dan implementasi turunan numerik 2 dimensi untuk deteksi tepi citra digital (*edge detection*).

Dibuat berdasarkan materi kuliah **IF4058 Topik Khusus Informatika I: Turunan Numerik** oleh **Dr. Rinaldi Munir (IF-STEI ITB)**.

---

## 🚀 Fitur Utama

### 1. Kalkulator Turunan Numerik 1D (Matematis & Data Tabel)
* **Mode Data Tabel Diskrit**:
  * Input pasangan titik data $(x, f(x))$.
  * Tombol cepat **"Muat Soal Slide 27"** untuk langsung mengisi data tabel contoh:
    $x \in [1.3, 2.5]$, $h = 0.2$.
  * Otomatis memvalidasi ketersediaan titik maju/mundur/pusat sesuai batas data.
* **Mode Fungsi Kontinu Eksplisit**:
  * Masukkan fungsi seperti `exp(x)`, `x*sin(x)`, `x^3 - 2*x^2 + 5`, `log(x)`, dll.
  * Menghitung nilai hampiran numerik sekaligus nilai analitis (eksak) secara simbolik dan galat mutlak serta relatif ($O(h)$ hingga $O(h^4)$).
* **Tingkat Turunan Lengkap**:
  * **Turunan Pertama ($f'(x)$)**: Selisih Maju $O(h)$ & $O(h^2)$, Selisih Mundur $O(h)$ & $O(h^2)$, Selisih Pusat $O(h^2)$ & $O(h^4)$.
  * **Turunan Kedua ($f''(x)$)**: Selisih Pusat $O(h^2)$ & $O(h^4)$, Selisih Maju $O(h)$ & $O(h^2)$, Selisih Mundur $O(h)$.
  * **Turunan Ketiga ($f'''(x)$)**: Selisih Maju $O(h)$, Selisih Pusat $O(h^2)$.
  * **Turunan Keempat ($f^{(4)}(x)$)**: Selisih Maju $O(h)$, Selisih Pusat $O(h^2)$.
* **Visualisasi & Langkah Terinci**:
  * Rumus matematis dirender menggunakan **KaTeX**.
  * Substitusi nilai langkah demi langkah (*step-by-step substitution*).
  * Grafik interaktif titik data beserta garis singgung kemiringan (*tangent line*) menggunakan **Chart.js**.

---

### 2. Terapan Pengolahan Citra Digital (Deteksi Tepi - Slide 31-43)
* **Sumber Gambar**:
  * **Unggah Gambar Sendiri** (JPG, PNG, WEBP).
  * **Citra Sampel Bawaan**:
    * *Botol & Tomat* (Sintetis menyerupai Slide 34 & 43).
    * *Bentuk Geometris* (Pengujian tepi landai vs curam, Slide 41).
* **Metode Turunan Citra**:
  1. **Turunan Pertama Selisih Maju** (Slide 36-37):
     $$D_1(x) = f(x+1, y) - f(x, y), \quad D_1(y) = f(x, y+1) - f(x, y)$$
  2. **Turunan Pertama Selisih Pusat** (Slide 39):
     $$D_2(x) = \frac{f(x+1, y) - f(x-1, y)}{2}, \quad D_2(y) = \frac{f(x, y+1) - f(x, y-1)}{2}$$
  3. **Turunan Kedua Operator Laplace / Laplacian** (Slide 40):
     $$\nabla^2 f(x, y) = f(x+1, y) + f(x-1, y) + f(x, y+1) + f(x, y-1) - 4f(x, y)$$
  4. **Turunan Kedua Laplacian Selisih Maju** (Slide 42).
* **Pengaturan Interaktif**:
  * Rumus Kekuatan Tepi: $G = |f_x| + |f_y|$ (Slide 38), $G = \max(|f_x|, |f_y|)$, atau Euclidean $\sqrt{f_x^2 + f_y^2}$.
  * Slider Nilai Ambang (*Threshold*): $0 - 255$.
  * Tampilan Biner vs Gradasi Kontinu.
  * Opsi Invers Warna (Latar Gelap vs Latar Terang seperti di slide).
* **Galeri 4 Tampilan Komparatif**:
  * Citra Asli (Grayscale)
  * Komponen Gradien Horisontal $f_x$ / $\partial f/\partial x$
  * Komponen Gradien Vertikal $f_y$ / $\partial f/\partial y$
  * Peta Tepi Hasil Akhir (*Edge Map*) beserta persentase piksel tepi.

---

### 3. Buku Rumus & Cheatsheet Teori
* Rangkuman lengkap seluruh formula dari Slide 24 - 26, tingkat ketelitian, galat pemotongan, serta kaidah pemilihan metode (titik batas awal $x_0 \to$ maju, batas akhir $x_n \to$ mundur, titik dalam $\to$ pusat).

---

## 🛠️ Cara Menjalankan

### Cara 1: Menggunakan File Batch (Windows)
Cukup klik ganda file `run.bat` di dalam folder `d:\Numerik`. Browser akan terbuka otomatis ke `http://localhost:5000`.

### Cara 2: Menjalankan via Terminal
1. Buka terminal di folder project `d:\Numerik`.
2. Jalankan perintah:
   ```bash
   python app.py
   ```
3. Buka browser dan kunjungi `http://localhost:5000`.

---

## 📂 Struktur Direktori Proyek
```text
d:\Numerik\
│
├── app.py                # Server Flask & REST API
├── numerical_deriv.py    # Mesin kalkulasi rumus turunan 1D & evaluasi simbolik
├── image_deriv.py        # Mesin deteksi tepi citra digital (gradien & Laplacian)
├── run.bat               # Script launcher satu-klik untuk Windows
├── README.md             # Dokumentasi lengkap
│
└── static\               # Antarmuka Pengguna (Web UI)
    ├── index.html        # Struktur UI interaktif dengan Tailwind & KaTeX
    ├── style.css         # Styling kustom & tema
    └── app.js            # Logika reaktif, request AJAX, dan visualisasi Chart.js
```
