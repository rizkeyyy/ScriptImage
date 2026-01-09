# ScriptImage
# Delete Images by Date (Python)

Script Python untuk **menghapus file gambar berdasarkan tanggal** di sebuah folder.  
Mendukung **custom folder**, **rentang tanggal**, **dry-run**, **Trash / Recycle Bin**, dan **cross-platform** (Windows, Linux, macOS).

---

## ✨ Fitur
- ✅ Hapus image berdasarkan **tanggal tertentu**
- ✅ Support **rentang tanggal** (start–end)
- ✅ **Dry-run** (cek dulu tanpa hapus)
- ✅ Pindahkan ke **Recycle Bin / Trash** (aman)
- ✅ Include **subfolder (recursive)**
- ✅ Opsional pakai **EXIF DateTimeOriginal**
- ✅ Jalan di **Windows, Ubuntu/Linux, macOS**

---

## 📂 Supported Image Formats

## 🚀 Cara Pakai
### Windows
1. Install Python 3.7+
2. Clone atau download repo ini
3. Buka terminal dan jalankan `python deleteImages.py -f "$env:USERPROFILE\Downloads" -d 2026-01-09 --dry-run`

### Linux / macOS
1. Install Python 3.7+
2. Clone atau download repo ini
3. Buka terminal dan jalankan `python deleteImages.py -f "$HOME/Downloads" -d 2026-01-09 --dry-run`

## Hapus
1. Clone atau download repo ini
2. Buka terminal dan jalankan `python deleteImages.py -f ~/Downloads -d 2026-01-09 --trash`
