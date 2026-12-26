# SkripsiKit

Dari kerangka Bab I sampai PDF siap diperiksa. Tulis naskah dalam Markdown, kelola referensi dengan BibTeX, dan cetak ulang halaman yang berubah. Bisa dijalankan tanpa akun AI, kunci API, atau Microsoft Word.

## Mulai dengan pendamping AI

Pilih **Use this template → Create a new repository** di GitHub. Pilih **Private** untuk pekerjaan pribadi dan unduh atau klon repositori baru. Buka foldernya di agen pemrograman yang Anda percaya, lalu kirim pesan ini.

> Baca AGENTS.md dan bantu saya memulai SkripsiKit. Tanyakan satu hal setiap giliran. Jangan minta identitas pribadi. Setelah saya menyetujui pengaturan, buat draf awal dan periksa hasilnya.

Agen akan menanyakan tahap, topik, pedoman, metode, sitasi, dan prioritas. Jika sudah ada proyek, agen akan melanjutkan dari catatan. Agen yang mendukung AGENTS.md dapat langsung membaca instruksi. Ada juga panduan masuk untuk Claude Code, Gemini CLI dan GitHub Copilot. Perilaku otomatis bergantung pada klien. Isi identitas di editor lokal.

## Mulai tanpa AI

Pasang [Python 3.10+](https://www.python.org/downloads/) dan [LibreOffice Writer](https://www.libreoffice.org/download/download-libreoffice/) untuk PDF. Pandoc disertakan melalui pypandoc_binary saat setup. Pada macOS atau Linux, gunakan python3 jika diperlukan. Buka terminal di folder proyek.

```sh
python kit.py setup
python kit.py doctor
python kit.py init
python kit.py check
python kit.py pdf
```

`setup` membuat lingkungan Python terpisah dan memasang pemeriksa commit lokal jika Git belum memiliki pengaturan hook. `init` memandu pengisian lewat terminal. Tekan Enter untuk melewati isian, atau gunakan `python kit.py init --defaults` untuk mencoba contoh kosong. Perintah ini menolak menimpa folder yang sudah ada.

**Mulai menulis di lokal/bab1.md**. Edit identitas dan format di lokal/config.yaml. Hasil tersedia di lokal/hasil/. Setiap tahap bisa dibangun berulang kali. Simpan salinan hasil edit manual di tempat terpisah.

| Perintah setelah `python kit.py` | Hasil |
|---|---|
| `check` | Periksa konfigurasi, judul bab, istilah, TODO dan konversi sitasi |
| `check --strict` | Gagalkan pemeriksaan jika isian bawaan atau peringatan masih ada |
| `proposal` | DOCX Bab I–III dan jadwal opsional |
| `skripsi` | DOCX Bab I–V dan abstrak opsional |
| `pdf` | DOCX dan PDF tahap aktif dengan daftar isi berdasarkan halaman PDF |
| `diagram` | Ubah sumber Mermaid menjadi PNG melalui mmdc lokal |
| `test` | Uji perangkat lunak dengan contoh terpisah |

Jika memakai GNU Make, contoh padanannya adalah `make setup`, `make init`, `make proposal` dan `make pdf`. Untuk Python 3 gunakan `make pdf PYTHON=python3`.

## Sesudah bimbingan

1. Setelah mencetak PDF lengkap, simpan acuannya dengan `python kit.py konfirmasi-cetak --file lokal/hasil/proposal.pdf`.
2. Catat keputusan di `lokal/CATATAN.md`, revisi Markdown, lalu bangun ulang dengan `python kit.py pdf`.
3. Jalankan `python kit.py cetak-ulang`. Buka `lokal/hasil/cetak-ulang.html` untuk memeriksa perbedaan sebelum mencetak paket PDF. Tanggal pengantar tetap sama sampai diubah sendiri.

## Privasi dan batas penggunaan

**Folder lokal/ tidak dicadangkan Git.** Buat cadangan privat terpisah. Simpan identitas, data, dokumen kampus, dan kredensial di luar sumber template. Jangan mengedit templates/ untuk mengisi naskah pribadi. Jangan memaksa Git menambahkan berkas yang diabaikan. Periksa sendiri `git diff --cached` sebelum berbagi.

Pemeriksa commit membantu mendeteksi pola umum. Nama, lokasi, dan isi penelitian sensitif masih perlu ditinjau sendiri. Abaikan Git tidak berarti data disembunyikan dari agen AI. Jangan berikan akses ke berkas sensitif pada agen daring. GitHub Actions hanya memeriksa contoh anonim di repo dan tidak menerbitkan dokumen.

Pemeriksaan otomatis tidak memvalidasi kebenaran hasil, keaslian referensi, atau kepatuhan penuh terhadap pedoman kampus. Gunakan sesuai aturan institusi dan keputusan pembimbing.

- [Profil kampus, sitasi, dan tata letak](docs/FORMAT.md)
- [Panduan pendampingan dan tinjauan akademik](docs/PENDAMPINGAN.md)
- [Instruksi agen](AGENTS.md)

Kode dan template asli menggunakan [MIT](LICENSE). Gaya [APA CSL](https://www.zotero.org/styles/apa) menyertakan kredit penyusun dan lisensi [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) di styles/apa.csl. Lisensi naskah dan sumber mahasiswa ditentukan pemilik masing-masing.
