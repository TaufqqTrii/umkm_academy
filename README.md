# UMKM Academy

Platform web (Django) untuk melatih pelaku UMKM berbisnis sekaligus mempromosikan produk mereka di etalase.

## Menjalankan di localhost

```bash
python -m venv venv
venv\Scripts\activate            # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata gallery_data.json   # data contoh etalase (opsional)
python manage.py createsuperuser              # akun Admin / Pengelola
python manage.py runserver
```

Buka http://127.0.0.1:8000/ — panel admin di `/admin/`.

## Pemetaan Use Case -> Kode

| UC | Aktor | Fitur | URL | Kode |
|----|-------|-------|-----|------|
| UC1 | Pengunjung | Beranda & artikel | `/`, `/materi/`, `/materi/<id>/` | `articles/views.py` |
| UC2 | Pengunjung | Jelajah & filter galeri (kategori, cari, urutkan) | `/gallery/` | `gallery/views.py::gallery_list` |
| UC3 | Pengunjung | Detail produk | `/gallery/<id>/` | `gallery/views.py::product_detail` |
| UC4 | Pengunjung | Hubungi penjual via WhatsApp | tombol di detail produk | `Product.whatsapp_url` |
| UC5 | Pengunjung, UMKM, Admin | Pesan kontak / konsultasi | `/kontak/` | app `contact` |
| UC6 | Pengunjung | Registrasi akun UMKM | `/accounts/register/` | `accounts/views.py::register_view` |
| UC7 | UMKM | Login / logout | `/accounts/login/`, `/accounts/logout/` (POST) | `accounts/views.py` |
| UC8 | UMKM | Kelola profil & logo usaha | `/accounts/dashboard/` | `dashboard_view` |
| UC9 | UMKM | Unggah produk ke galeri | `/accounts/dashboard/` | `dashboard_view` |
| UC10 | Admin | Moderasi produk, pesan kontak & data UMKM | `/admin/` | `gallery/admin.py`, `contact/admin.py`, `accounts/admin.py` |

### Alur moderasi (UC10)
Produk yang diunggah pelaku UMKM berstatus **Menunggu Moderasi** dan baru tampil di etalase publik setelah
admin memilih aksi *"Setujui produk terpilih"* di `/admin/gallery/product/`. Admin yang menolak bisa mengisi
"Catatan moderasi" yang akan terlihat oleh pemilik di dashboard. Untuk demo tanpa moderasi:

```bash
set GALLERY_REQUIRE_APPROVAL=0      # Windows (Linux/Mac: export GALLERY_REQUIRE_APPROVAL=0)
```

## Menyambungkan ke Firebase (Firestore)

Django ORM tidak mendukung Firestore secara langsung, jadi pendekatan yang dipakai: SQLite tetap menjadi
database utama (login, admin, dan form tetap berfungsi), dan data **disalin ke Firestore** lewat perintah
`sync_firestore`. Bentuk dokumen Firestore didefinisikan di satu tempat: `core/serializers.py`.

1. Firebase Console -> Project settings -> Service accounts -> *Generate new private key*.
2. Simpan sebagai `firebase-credentials.json` di folder yang sama dengan `manage.py`
   (sudah ada di `.gitignore`, **jangan pernah di-commit**).
3. `pip install -r requirements-firebase.txt`
4. Aktifkan Firestore di Firebase Console, lalu:

```bash
python manage.py sync_firestore --dry-run          # lihat dokumen yang akan dikirim (tanpa koneksi)
set FIREBASE_ENABLED=1
python manage.py sync_firestore                    # kirim semua
python manage.py sync_firestore --only products    # atau sebagian: products profiles messages articles
```

ID dokumen = primary key Django, sehingga sinkronisasi berulang hanya memperbarui (tidak menggandakan).
Koleksi: `products`, `umkm_profiles`, `contact_messages`, `articles`. Kolom gambar hanya menyimpan path file;
mengunggah gambar ke Firebase Storage belum termasuk.

## Tes

```bash
python manage.py test
```
