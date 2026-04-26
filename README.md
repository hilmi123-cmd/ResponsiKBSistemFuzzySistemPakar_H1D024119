# Responsi Praktikum Kecerdasan Buatan

Proyek ini merupakan tugas responsi mata kuliah Praktikum Kecerdasan Buatan. Aplikasi ini mengimplementasikan dua sistem berbasis kecerdasan buatan dalam bentuk aplikasi web menggunakan bahasa pemrograman Python dengan framework Flask, serta HTML, CSS, dan JavaScript pada sisi frontend.

## Daftar Fitur

### 1. Sistem Fuzzy Logic — Penentu Skor Kelayakan Beli Gadget Bekas

Sistem ini menerapkan metode Fuzzy Mamdani dengan teknik defuzzifikasi Centroid untuk menghitung skor kelayakan pembelian gadget atau laptop bekas. Terdapat 27 aturan fuzzy yang disusun berdasarkan seluruh kombinasi dari tiga variabel input.

**Variabel Input (Slider):**
- Umur Perangkat (skala 0–10, dari Baru hingga Tua)
- Kondisi Fisik (skala 0–10, dari Lecet hingga Seperti Baru)
- Harga Dibandingkan Harga Pasar (skala 0–10, dari Murah hingga Mahal)

**Output:**
- Skor Kelayakan (0–100) beserta kategori: Sangat Layak Dibeli, Pertimbangkan, atau Jangan Dibeli

**Fungsi Keanggotaan:**
- Input menggunakan kombinasi fungsi trapesium dan segitiga dengan overlap yang cukup lebar agar transisi antar kategori berjalan halus
- Output menggunakan tiga himpunan fuzzy: Jangan Dibeli, Pertimbangkan, dan Sangat Layak

### 2. Sistem Pakar — Diagnosa Mandiri Masalah Koneksi Internet

Sistem ini menerapkan metode Forward Chaining berbasis aturan (rule-based) untuk mendiagnosa penyebab gangguan koneksi internet berdasarkan gejala yang dipilih oleh pengguna. Terdapat 12 aturan inferensi dengan 8 pilihan gejala.

**Input (Checkbox):**
- Gejala-gejala yang dialami pengguna, antara lain lampu router merah, WiFi tidak terdeteksi, internet lambat, dan lain sebagainya

**Output:**
- Hasil diagnosa berupa kemungkinan penyebab masalah beserta langkah-langkah solusi yang disarankan

## Teknologi yang Digunakan

- Python 3
- Flask
- HTML, CSS, JavaScript (Vanilla)

## Cara Menjalankan

1. Pastikan Python 3 telah terpasang pada sistem.

2. Install dependensi yang diperlukan:
```bash
pip install -r requirements.txt
```

3. Jalankan aplikasi:
```bash
python app.py
```

4. Buka browser dan akses alamat berikut:
```
http://127.0.0.1:5001
```

## Struktur Direktori

```
ReponsiKB/
├── app.py                  # File utama aplikasi Flask
├── requirements.txt        # Daftar dependensi
├── .gitignore
├── README.md
├── static/
│   └── css/
│       └── style.css       # Stylesheet
└── templates/
    ├── base.html           # Template dasar (navbar, footer)
    ├── index.html          # Halaman beranda
    ├── fuzzy.html          # Halaman Sistem Fuzzy
    └── expert.html         # Halaman Sistem Pakar
```
