# Menyesuaikan naskah

Gunakan editor teks dengan UTF-8. Jangan edit hasil DOCX bila perubahan perlu bertahan setelah build. Jalankan perintah dari akar repo.

## Profil kampus

Profil `umum` memakai A4 dengan margin 3 cm. Profil `unimal-teknik` memakai A4, Times New Roman 12 pt, spasi 1,5, margin atas dan kiri 4 cm, bawah dan kanan 3 cm. Ini titik awal yang mengikuti ukuran dasar pedoman FT Unimal 2022. Cocokkan lagi urutan bagian, sampul dan format dengan pedoman terbaru dari program studi.

Untuk mengganti aturan, edit kunci yang sudah ada di `lokal/config.yaml`. Profil yang dipilih tetap berlaku untuk nilai yang tidak diganti. Format desimal YAML menggunakan titik.

```yaml
profil: umum
tahap: proposal
metode: kualitatif
sitasi: apa
logo: assets/logo.png
format:
  kertas: A4
  font: Liberation Serif
  ukuran: 12
  spasi: 1.5
  atas: 4
  kiri: 4
  bawah: 3
  kanan: 3
istilah:
  responden: partisipan
```

Biarkan `logo: ""` jika tidak memakai logo. Kertas yang didukung A4 dan Letter. Pastikan font terpasang di perangkat tempat membuat PDF. Untuk mengganti gaya sitasi, simpan berkas CSL di lokal/ lalu isi `sitasi: gaya.csl`. Gunakan tanda kutip pada NIM agar angka nol di depan tetap ada. Pembimbing berupa daftar YAML. Tanggal pengantar harus diisi manual sekali jika ada pengantar.

## Naskah

- Gunakan satu judul utama per berkas bab, misalnya `# BAB I PENDAHULUAN`. Gunakan `## 1.1 Latar Belakang` dan `### 1.1.1 Subbagian` untuk turunannya. Nomor judul mengikuti teks Markdown.
- Sesuaikan subbagian untuk desain penelitian. Isi metode pada konfigurasi dipakai sebagai konteks pendampingan, sedangkan isi Bab III tetap ditulis mahasiswa.
- Isi `pengantar.md`, `abstrak.md`, `jadwal.md`, dan `lampiran.md` tanpa judul tingkat satu. Hapus isi untuk menghilangkan bagian opsional. Abstrak hanya masuk skripsi. Jadwal hanya masuk proposal.
- Ekspor BibTeX dari Mendeley atau Zotero ke `lokal/references.bib`. Sisipkan kunci valid seperti `[@kunci]` atau `@kunci`. Daftar pustaka dibentuk oleh Pandoc. Sitasi di Word berupa teks hasil render tanpa kontrol Mendeley Cite.
- Tempatkan gambar di `lokal/assets/` dan tulis `![Gambar 1.1 Alur penelitian](assets/alur.png){width=12cm}`. Render Mermaid dengan memasang CLI `mmdc` lalu jalankan `python kit.py diagram`. Perintah ini mengganti PNG yang namanya sama dengan sumber .mmd.
- Tabel memakai sintaks tabel Markdown. Nomor dan judul tabel, gambar, serta rujukan silang diisi penulis. Cek tabel lintas halaman dan daftar tambahan secara manual.

## Memeriksa PDF

Perintah `pdf` membuat ulang DOCX tahap aktif juga. Daftar isi pada pasangan berkas tersebut mengikuti posisi judul di PDF LibreOffice. Nomor dapat berubah jika DOCX dibuka di Word dengan font lain. Perintah `proposal` atau `skripsi` menghasilkan DOCX dengan field daftar isi untuk diperbarui di Word. Gunakan satu mesin render untuk cetak awal dan revisi.

Simpan salinan PDF yang sudah dicetak sebelum build baru. Jalankan `konfirmasi-cetak` hanya setelah memastikan edisinya. Arsip tersimpan terpisah per tahap di lokal/arsip/. Pembanding membandingkan tampilan halaman pada posisi yang sama untuk cetakan satu sisi. Sisipan dapat membuat banyak halaman berikutnya ikut tercetak. Lihat laporan HTML untuk halaman lama yang perlu dilepas. Jika tidak ada halaman baru, paket lama dihapus agar tidak tercetak ulang secara tidak sengaja.
