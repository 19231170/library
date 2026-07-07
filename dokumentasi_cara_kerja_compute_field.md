# Dokumentasi Penerapan & Cara Kerja Compute Field Odoo 18

Compute Field `age_days` telah berhasil diterapkan pada model `library.book` di addon **contoh_mylibrary**.

---

## 1. File yang Terlibat

1. **Python Model**: [library_book.py](file:///c:/Program%20Files/Odoo%2018.0.20260308/server/odoo/addons/contoh_mylibrary/models/library_book.py)
   * Mendefinisikan field `age_days` dan logic perhitungannya.
2. **XML View**: [library_book_views.xml](file:///c:/Program%20Files/Odoo%2018.0.20260308/server/odoo/addons/contoh_mylibrary/views/library_book_views.xml)
   * Menampilkan field `age_days` pada Form View buku.

---

## 2. Kode Penerapan

### A. Python Model (`library_book.py`)

Di dalam kelas `LibraryBook`, field didefinisikan dan dihitung sebagai berikut:

```python
    # 1. Definisi Field
    age_days = fields.Integer(
        string='Age (Days)', 
        compute='_compute_age_days', 
        store=False
    )

    # 2. Logic Perhitungan (Compute Method)
    @api.depends('publication_date')
    def _compute_age_days(self):
        today = fields.Date.today()
        for record in self:
            if record.publication_date:
                record.age_days = (today - record.publication_date).days
            else:
                record.age_days = 0
```

### B. XML View (`library_book_views.xml`)

Field `age_days` diletakkan di dalam Form View agar dapat dibaca oleh user:

```xml
    <group>
        <field name="publication_date"/>
        <field name="age_days"/> <!-- Menampilkan umur buku dalam hari -->
        <field name="is_available" readonly="1"/>
    </group>
```

---

## 3. Cara Kerja Compute Field di Odoo

Berikut adalah penjelasan konsep utama bagaimana compute field ini berjalan:

### 1. Definisi Parameter Field
* **`compute='_compute_age_days'`**: Memberitahu Odoo untuk memanggil method `_compute_age_days` untuk mengisi/menghitung nilai field ini.
* **`store=False`** (Default): Nilai field **tidak disimpan** di database (PostgreSQL). Nilainya akan dihitung ulang secara real-time setiap kali record diakses/dibaca oleh user di layar.
  > [!NOTE]
  > Karena field ini bergantung pada tanggal hari ini (`fields.Date.today()`) yang selalu berubah seiring waktu, menggunakan `store=False` adalah pilihan yang tepat agar data selalu akurat (real-time).

### 2. Decorator `@api.depends`
* `@api.depends('publication_date')` mendefinisikan dependensi field. Odoo akan memicu pemanggilan method compute ini jika nilai dari field `publication_date` pada form berubah.

### 3. Perulangan `for record in self`
* Di Odoo, variabel `self` bertindak sebagai *recordset* (kumpulan data/baris).
* Perulangan `for record in self` **wajib** digunakan agar kode aman saat Odoo memproses beberapa record sekaligus secara massal (bulk operations).

### 4. Penanganan Nilai Kosong (Null/False Safety)
* Sebelum melakukan operasi matematika pengurangan tanggal `(today - record.publication_date)`, kode melakukan pengecekan `if record.publication_date:`.
* Jika field tanggal kosong, Odoo akan membaca nilainya sebagai `False` di Python. Tanpa pengecekan ini, operasi pengurangan akan menyebabkan error `TypeError` (pengurangan antara objek `date` dan `bool`).

---

## 4. Cara Update Perubahan Code ke Odoo
Setiap kali ada perubahan pada file Python atau XML, Anda harus:
1. Meng-upgrade module melalui CLI:
   ```bash
   python odoo-bin -c odoo.conf -d <nama_db> -u contoh_mylibrary --stop-after-init
   ```
2. Me-restart service Odoo (di Windows):
   ```powershell
   Restart-Service -Name odoo-server-18.0
   ```
*(Langkah-langkah di atas telah kami eksekusi dan berjalan dengan sukses).*
