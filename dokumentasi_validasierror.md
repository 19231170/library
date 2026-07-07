# Dokumentasi Pengujian Validasi Error di Odoo

Dokumentasi ini menjelaskan jenis-jenis validasi error yang diterapkan pada modul `contoh_mylibrary`, cara mengujinya secara manual melalui antarmuka pengguna (Web UI), serta cara menjalankan pengujian otomatis (automated unit tests).

---

## 1. Validasi Error yang Diterapkan

Pada model `library.book` yang didefinisikan dalam [library_book.py](file:///c:/Program%20Files/Odoo%2018.0.20260308/server/odoo/addons/contoh_mylibrary/models/library_book.py), terdapat dua jenis validasi error utama:

### A. Validasi Format ISBN (`ValidationError`)
Validasi ini memastikan bahwa nomor ISBN yang dimasukkan harus tepat 13 digit angka saja. Validasi menggunakan ekspresi reguler (Regex) `r'^\d{13}$'`.

* **Kode Implementasi:**
  ```python
  @api.constrains('isbn')
  def _check_isbn(self):
      for record in self:
          if record.isbn:
              if not re.match(r'^\d{13}$', record.isbn):
                  raise ValidationError("ISBN must be exactly 13 digits (numbers only).")
  ```

### B. Validasi Penghapusan Buku (`UserError`)
Validasi ini mencegah penghapusan buku yang statusnya (`state`) bukan `draft` (misal: `available`, `borrowed`, atau `lost`).

* **Kode Implementasi:**
  ```python
  def unlink(self):
      for record in self:
          if record.state != 'draft':
              raise UserError("You cannot delete a book that is not in Draft state.")
      return super(LibraryBook, self).unlink()
  ```

---

## 2. Pengujian Manual melalui Web UI

Anda dapat menguji validasi ini secara visual melalui peramban (browser) dengan langkah-langkah berikut:

### A. Menguji Validasi ISBN
1. Masuk ke aplikasi Odoo dan buka menu **Library** (atau **Buku**).
2. Buat buku baru dengan mengeklik **New**.
3. Isi nama buku, lalu pada field **ISBN**, masukkan nilai yang tidak valid, misalnya:
   * Mengandung huruf: `123456789012A`
   * Jumlah digit salah (kurang/lebih dari 13): `12345`
4. Klik tombol **Save** (Simpan).
5. Sistem akan menampilkan popup pesan kesalahan:
   > **Validation Error**
   > ISBN must be exactly 13 digits (numbers only).

### B. Menguji Validasi Penghapusan Buku
1. Buka salah satu data buku yang memiliki status selain **Draft** (misal: **Available**).
2. Klik tombol **Action** (Tindakan) di bagian atas layar form, lalu pilih **Delete** (Hapus).
3. Konfirmasi penghapusan.
4. Sistem akan memblokir tindakan ini dan menampilkan popup pesan kesalahan:
   > **User Error**
   > You cannot delete a book that is not in Draft state.

---

## 3. Pengujian Otomatis (Automated Unit Tests)

Unit test telah didefinisikan dalam file pengujian [test_library_book.py](file:///c:/Program%20Files/Odoo%2018.0.20260308/server/odoo/addons/contoh_mylibrary/tests/test_library_book.py). File ini berisi test case berikut:

* **`test_01_create_book_valid`**: Menguji pembuatan buku dengan ISBN yang valid dan memeriksa apakah field compute `is_available` berfungsi dengan benar.
* **`test_02_isbn_invalid_letters`**: Menguji bahwa ISBN yang mengandung huruf akan memicu `ValidationError`.
* **`test_03_isbn_invalid_length`**: Menguji bahwa ISBN dengan panjang kurang dari 13 digit akan memicu `ValidationError`.
* **`test_04_unlink_restriction`**: Menguji bahwa menghapus buku dengan status selain `draft` akan memicu `UserError`, sedangkan pada status `draft` buku dapat dihapus dengan sukses.

### Perintah untuk Menjalankan Unit Test

Untuk menjalankan pengujian unit test tersebut dari CLI/PowerShell, gunakan perintah berikut:

```powershell
& "C:\Program Files\Odoo 18.0.20260308\python\python.exe" "C:\Program Files\Odoo 18.0.20260308\server\odoo-bin" -c "C:\Program Files\Odoo 18.0.20260308\server\odoo.conf" -d my_odoo --test-enable --stop-after-init -i contoh_mylibrary
```

**Penjelasan Parameter Perintah:**
* **`-c`**: Menentukan file konfigurasi Odoo ([odoo.conf](file:///c:/Program%20Files/Odoo%2018.0.20260308/server/odoo.conf)).
* **`-d`**: Menentukan nama database yang digunakan (contoh: `my_odoo`, `belajar_002`, atau database aktif Anda).
* **`--test-enable`**: Mengaktifkan eksekusi unit test ketika modul dimuat.
* **`--stop-after-init`**: Menghentikan server Odoo segera setelah inisialisasi dan pengujian selesai (tidak membiarkan server berjalan di latar belakang).
* **`-i contoh_mylibrary`**: Menginstruksikan Odoo untuk menginstal/memuat ulang modul agar pengujian dijalankan.

---

## 4. Cara Melihat Hasil Pengujian (Logs)

Secara default, konfigurasi Odoo pada sistem Anda mengarahkan seluruh log keluaran ke file log khusus yang ditentukan di dalam `odoo.conf`:
`C:\Program Files\Odoo 18.0.20260308\server\odoo.log`

### Memeriksa Log Hasil Uji
Anda dapat memantau log atau memeriksa hasil pengujian yang baru saja dijalankan menggunakan perintah PowerShell berikut:

```powershell
# Melihat 100 baris terakhir log
Get-Content -Path "C:\Program Files\Odoo 18.0.20260308\server\odoo.log" -Tail 100

# Menyaring hasil pengujian spesifik untuk modul contoh_mylibrary
Select-String -Path "C:\Program Files\Odoo 18.0.20260308\server\odoo.log" -Pattern "test_library_book" | Select-Object -Last 30
```

### Membaca Hasil Sukses
Jika pengujian berhasil, Anda akan menemukan baris log seperti berikut di dalam [odoo.log](file:///c:/Program%20Files/Odoo%2018.0.20260308/server/odoo.log):
```text
... INFO my_odoo odoo.addons.contoh_mylibrary.tests.test_library_book: Starting TestLibraryBook.test_01_create_book_valid ...
... INFO my_odoo odoo.addons.contoh_mylibrary.tests.test_library_book: Starting TestLibraryBook.test_02_isbn_invalid_letters ...
... INFO my_odoo odoo.addons.contoh_mylibrary.tests.test_library_book: Starting TestLibraryBook.test_03_isbn_invalid_length ...
... INFO my_odoo odoo.addons.contoh_mylibrary.tests.test_library_book: Starting TestLibraryBook.test_04_unlink_restriction ...
... INFO my_odoo odoo.tests.stats: contoh_mylibrary: 6 tests 73.35s 59 queries
... INFO my_odoo odoo.tests.result: 0 failed, 0 error(s) of 4 tests when loading database 'my_odoo'
```

> [!NOTE]
> Selama pengujian di Windows, Anda mungkin melihat pesan kesalahan logging internal Python seperti `AttributeError: 'One2many' object has no attribute 'name'` di terminal. Hal ini adalah masalah formatting logging internal Odoo pada platform Windows dan tidak memengaruhi hasil akhir unit test Anda. Pastikan untuk memeriksa hasil akhir yang tercatat di dalam `odoo.log`.
