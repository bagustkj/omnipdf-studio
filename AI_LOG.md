# Catatan Pemanfaatan AI (AI Log) — OmniPDF Studio

Dokumen ini mencatat pemanfaatan kecerdasan buatan (AI) secara transparan selama proses pengembangan proyek akhir semester **OmniPDF Studio**.

## 1. Informasi Proyek
* **Nama Pembuat:** Bagus Isman Hafiizh (XI TKJ 1 / Absen 06)
* **Nama Proyek:** OmniPDF Studio (Aplikasi Web Pengolah PDF Berbasis Python Flask)
* **Alat AI yang Digunakan:** Google Gemini

## 2. Tujuan Penggunaan AI
AI digunakan sebagai asisten belajar (tutor) dan referensi teknis untuk:
1. Memahami penyebab error pemrosesan gambar transparan (`RGBA`) pada library `Pillow`.
2. Mencari contoh sintaks pembuatan teks miring transparan (watermark) pada library `ReportLab`.
3. Merapikan struktur tata letak kartu form responsif pada kerangka kerja Bootstrap 5 agar nyaman dibuka di layar HP.

## 3. Contoh Prompt yang Digunakan
* **Prompt 1 (Debugging Pillow):**
  > *"Bagaimana cara mengatasi error OSError: cannot write mode RGBA as PDF pada library Pillow saat mengubah foto PNG transparan menjadi PDF, serta cara memperbaiki orientasi foto HP yang terbalik?"*
* **Prompt 2 (Fitur Keamanan & Watermark):**
  > *"Bagaimana cara mengunci file PDF dengan password menggunakan pypdf dan cara membuat watermark teks transparan miring 45 derajat memakai ReportLab?"*

## 4. Bagian yang Dikerjakan & Dimodifikasi Sendiri
* **Arsitektur & Rute Flask (`app.py`):** Merancang dan menyusun sendiri 6 rute endpoint web (`/convert-image`, `/convert-text`, `/merge-pdf`, `/split-pdf`, `/protect-pdf`, `/watermark-pdf`).
* **Optimasi Memori RAM:** Mengubah penyimpanan sementara file dari folder fisik server ke objek biner di memori RAM (`io.BytesIO`) agar penyimpanan akun gratis PythonAnywhere tidak penuh.
* **Antarmuka Pengguna (`templates/index.html`):** Menyusun desain halaman web, sistem notifikasi peringatan (`flash`), serta penyesuaian warna dan tombol form secara mandiri.
* **Pengujian & Deployment:** Melakukan pengujian seluruh skenario (file valid maupun input kosong/salah) dan mengelola deployment langsung di PythonAnywhere serta GitHub.

## 5. Pelajaran yang Didapat
Memahami cara kerja manipulasi warna citra digital (`RGBA` ke `RGB`), penggabungan objek layer halaman PDF di memori RAM, serta pentingnya validasi input pengguna sebelum file diproses oleh server.
