# Dokumentasi Compute Field di Odoo

**Compute Field** adalah field yang nilainya dihitung secara dinamis menggunakan fungsi Python, bukan diinput secara manual oleh user. Di Odoo, nilai ini biasanya dihitung ulang setiap kali field dependensinya berubah.

## 1. Analisis Contoh yang Sudah Ada

Di dalam file [library_book.py](file:///c:/Program%20Files/Odoo%2018.0.20260308/server/odoo/addons/contoh_mylibrary/models/library_book.py#L20-L24), Anda memiliki field `is_available` yang bertipe compute field:

```python
    is_available = fields.Boolean(
        string='Is Available',
        compute='_compute_is_available',
        store=True
    )
```

### Penjelasan Parameter:
* **`compute='_compute_is_available'`**: Menentukan nama method Python yang bertanggung jawab untuk menghitung nilai field ini.
* **`store=True`**: Menyimpan hasil kalkulasi ke dalam database (PostgreSQL). 
  * *Penting:* Jika `store=True`, nilai hanya dihitung ulang jika dependensi yang didefinisikan pada `@api.depends` berubah. Jika `store=False` (default), nilai akan dihitung ulang secara real-time setiap kali record diakses/dibaca, namun field tersebut tidak bisa dicari (`search`) atau difilter secara langsung di database kecuali didefinisikan fungsi pencarian khusus (`search`).

---

## 2. Struktur Method Compute

Method compute didefinisikan sebagai berikut di [library_book.py](file:///c:/Program%20Files/Odoo%2018.0.20260308/server/odoo/addons/contoh_mylibrary/models/library_book.py#L34-L37):

```python
    @api.depends('state')
    def _compute_is_available(self):
        for record in self:
            record.is_available = (record.state == 'available')
```

### Aturan Utama Menulis Method Compute:
1. **Decorator `@api.depends`**: 
   * Digunakan untuk memberi tahu Odoo field mana saja yang memicu kalkulasi ulang. Jika field yang ada di dalam `@api.depends` berubah nilainya, Odoo otomatis memanggil kembali method compute tersebut.
   * Contoh: `@api.depends('state')` berarti jika status buku berubah (misalnya dari `draft` ke `available`), method `_compute_is_available` akan dijalankan ulang.
2. **Looping `for record in self`**:
   * Di Odoo, variabel `self` merepresentasikan sebuah *recordset* (kumpulan data/baris).
   * Anda **harus selalu** menggunakan perulangan (`for record in self`) untuk menetapkan nilai ke setiap record, guna menghindari error ketika Odoo memproses banyak record sekaligus (operasi bulk/massal).
3. **Wajib Mengisi Nilai**:
   * Setiap record di dalam `self` **harus** diberi nilai untuk field compute tersebut. Jika tidak, Odoo akan menghasilkan error atau nilai default/kosong.

---

## 3. Contoh Tambahan (Membuat Compute Field Baru)

Misalkan Anda ingin menambahkan field baru bernama `age_days` untuk menghitung berapa hari sejak buku diterbitkan (`publication_date`) hingga hari ini.

### Langkah 1: Definisikan Field di Model Python
Tambahkan kode berikut ke dalam class `LibraryBook` di [library_book.py](file:///c:/Program%20Files/Odoo%2018.0.20260308/server/odoo/addons/contoh_mylibrary/models/library_book.py):

```python
    age_days = fields.Integer(
        string='Age (Days)',
        compute='_compute_age_days',
        store=False # Kita buat False karena tanggal hari ini selalu berubah
    )
```

### Langkah 2: Buat Method Compute
Tambahkan method pendukungnya:

```python
    @api.depends('publication_date')
    def _compute_age_days(self):
        today = fields.Date.today()
        for record in self:
            if record.publication_date:
                delta = today - record.publication_date
                record.age_days = delta.days
            else:
                record.age_days = 0
```

### Langkah 3: Tampilkan di XML (View)
Tambahkan field baru tersebut ke dalam XML view agar muncul di layar user, misalnya di [library_book_views.xml](file:///c:/Program%20Files/Odoo%2018.0.20260308/server/odoo/addons/contoh_mylibrary/views/library_book_views.xml):

```xml
<field name="age_days"/>
```

---

## 4. Tips & Best Practices

* **Kapan menggunakan `store=True`?**
  * Gunakan jika field tersebut sering digunakan untuk filter (search view), dikelompokkan (group by), atau diurutkan (order).
* **Selalu periksa nilai kosong (`None`/`False`):**
  * Selalu lakukan validasi sebelum kalkulasi (seperti `if record.publication_date:`), karena field kosong akan bernilai `False` di Python dan dapat memicu error tipe data (`TypeError`).
