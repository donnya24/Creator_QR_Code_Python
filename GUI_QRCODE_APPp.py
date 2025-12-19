import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta

class SistemBookingPerpustakaan:
    def __init__(self, root):  # Ubah dari _init_ ke __init__
        self.root = root
        self.root.title("Sistem Booking Perpustakaan Mahasiswa")
        self.root.geometry("600x400")

        # Data
        self.meja_status = {i: "Kosong" for i in range(1, 41)}  # 41 meja untuk demonstrasi
        self.ruang_diskusi_status = {1: {"status": "Kosong", "waktu_selesai": None},2: {"status": "Kosong", "waktu_selesai": None}}
        self.riwayat_booking = []
        self.previous_screen = None  # Simpan referensi ke tampilan sebelumnya

        # Elemen GUI
        self.create_main_screen()
        self.check_time_expired()  # Mulai pengecekan waktu booking

    # Simpan referensi ke tampilan sebelumnya
    def set_previous_screen(self, callback):
        self.previous_screen = callback

    # Membuat tampilan utama
    def create_main_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        # Judul
        tk.Label(self.root, text="Sistem Booking Perpustakaan Mahasiswa", font=("Arial", 16, "bold")).pack(pady=10)

        # Input Nama, NIM, Prodi
        self.nama = self.create_labeled_entry("Nama:")
        self.nim = self.create_labeled_entry("NIM:")
        self.prodi = self.create_labeled_entry("Prodi:")

        # Tombol Lanjut
        tk.Button(self.root, text="Lanjut", command=self.show_activity_screen, bg="blue", fg="white").pack(pady=10)

        # Jam
        self.jam_label = tk.Label(self.root, text="", font=("Arial", 12))
        self.jam_label.pack()
        self.update_time()

        # Riwayat Pemesanan dan Peminjaman
        tk.Label(self.root, text="Riwayat Pemesanan/Peminjaman", font=("Arial", 12, "bold")).pack(pady=10)
        
        self.riwayat_listbox = tk.Listbox(self.root, width=50, height=5, selectmode=tk.SINGLE)
        self.riwayat_listbox.pack(pady=10)

        # Update riwayat
        self.update_history()

    # Membuat input dengan label
    def create_labeled_entry(self, label_text):
        frame = tk.Frame(self.root)
        frame.pack(pady=5)
        tk.Label(frame, text=label_text, width=15, anchor="w").pack(side="left")
        entry = tk.Entry(frame, width=30)
        entry.pack(side="left")
        return entry

    # Perbarui waktu setiap detik
    def update_time(self):
        now = datetime.now().strftime("%H:%M:%S")
        if hasattr(self, 'jam_label') and self.jam_label.winfo_exists():
            self.jam_label.config(text=f"Jam: {now}")
        self.root.after(1000, self.update_time)

    # Tampilan untuk memilih aktivitas
    def show_activity_screen(self):
        if not (self.nama.get() and self.nim.get() and self.prodi.get()):
            messagebox.showerror("Error", "Semua kolom harus diisi!")
            return
        if not self.validate_nim(self.nim.get()):
            messagebox.showerror("Error", "NIM tidak valid! Harus terdiri dari 11 digit.")
            return
        
        self.set_previous_screen(self.create_main_screen)  # Simpan tampilan sebelumnya

        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="Pilih Aktivitas", font=("Arial", 14, "bold")).pack(pady=10)

        self.activity_var = tk.StringVar(value="Membaca Buku")
        tk.OptionMenu(self.root, self.activity_var, "Membaca Buku", "Meminjam Buku").pack(pady=5)

        tk.Button(self.root, text="Lanjutkan", command=self.process_activity, bg="green", fg="white").pack(pady=10)
        tk.Button(self.root, text="Keluar", command=self.quit_program, bg="red", fg="white").pack(pady=5)

    # Cek NIM 
    def validate_nim(self, nim):
        return nim.isdigit() and len(nim) == 11

    # Pembatalan booking
    def cancel_booking(self):
        messagebox.showinfo("Pembatalan", "Booking telah dibatalkan!")
        self.riwayat_booking.clear()  # Hapus riwayat pemesanan
        self.update_history()  # Perbarui tampilan riwayat

    # Proses pilihan aktivitas
    def process_activity(self):
        activity = self.activity_var.get()
        if activity == "Membaca Buku":
            self.show_table_selection()
        elif activity == "Meminjam Buku":
            self.show_book_category()

    # Pilih meja atau ruang diskusi
    def show_table_selection(self):
        self.set_previous_screen(self.show_activity_screen)  # Simpan tampilan sebelumnya
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="Pilih Meja atau Ruang Diskusi", font=("Arial", 14, "bold")).pack(pady=10)
        tk.Button(self.root, text="Ruang Diskusi 1", command=lambda: self.book_room(1), bg="orange", fg="black").pack(pady=5)
        tk.Button(self.root, text="Ruang Diskusi 2", command=lambda: self.book_room(2), bg="orange", fg="black").pack(pady=5)
        tk.Button(self.root, text="Meja", command=self.show_table_list, bg="green", fg="white").pack(pady=5)
        tk.Button(self.root, text="Keluar", command=self.quit_program, bg="red", fg="white").pack(pady=5)

    # Tampilkan daftar meja dalam format tabel
    def show_table_list(self):
        self.set_previous_screen(self.show_table_selection)

        table_window = tk.Toplevel(self.root)
        table_window.title("Pilih Meja")
        tk.Label(table_window, text="Daftar Meja", font=("Arial", 14, "bold")).pack(pady=10)
        table_frame = tk.Frame(table_window)
        table_frame.pack()

        rows, cols = 5, 8  # Tabel 5 baris x 8 kolom
        for row in range(rows):
            for col in range(cols):
                table_id = row * cols + col + 1
                if table_id in self.meja_status:
                    status = self.meja_status[table_id]
                    color = "green" if status == "Kosong" else "red"
                    btn = tk.Button(table_frame,text=f"Meja {table_id}\n({status})",bg=color,fg="white",width=10,height=2,command=lambda i=table_id: self.book_table(i, table_window))
                    btn.grid(row=row, column=col, padx=5, pady=5)


        tk.Button(table_window, text = "Kembali", command=table_window.destroy, bg="blue", fg="white").pack(pady=5)
        tk.Button(table_window, text="Keluar", command=table_window.destroy, bg="red", fg="white").pack(pady=5)

        for row in range(rows):
                for col in range(cols):
                    table_id = row * cols + col + 1
                    if table_id in self.meja_status and self.meja_status[table_id] == "Terisi":
                        cancel_btn = tk.Button(table_window, text=f"Batal Booking Meja {table_id}", bg="yellow", fg="black",command=lambda i=table_id: self.cancel_table_booking(i, table_window))
                        cancel_btn.pack(pady=5)  
    # Booking meja
    def book_table(self, table_id, window):
        if self.meja_status[table_id] == "Kosong":
            self.meja_status[table_id] = "Terisi"
            self.riwayat_booking.append(f"Meja {table_id} berhasil dibooking.")
            messagebox.showinfo("Berhasil", f"Meja {table_id} berhasil dibooking!")
            window.destroy()
            self.update_history()
        else:
            messagebox.showerror("Gagal", f"Meja {table_id} sudah terisi!")
    
    # Pembatalan booking meja
    def cancel_table_booking(self, table_id, window):
        if self.meja_status[table_id] == "Terisi":
            self.meja_status[table_id] = "Kosong"
            self.riwayat_booking.append(f"Meja {table_id} dibatalkan pembookingannya.")
            messagebox.showinfo("Pembatalan", f"Meja {table_id} batal dibooking!")
            window.destroy()
            self.update_history()  # Update riwayat
        else:
            messagebox.showerror("Gagal", f"Meja {table_id} tidak terisi!")

    # Booking ruang diskusi
    def book_room(self, room_id):
        room = self.ruang_diskusi_status[room_id]
        if room["status"] == "Kosong":
            room["status"] = "Terisi"
            room["waktu_selesai"] = datetime.now() + timedelta(seconds=5)
            self.riwayat_booking.append(f"Ruang Diskusi {room_id} berhasil dibooking hingga {room['waktu_selesai'].strftime('%H:%M:%S')}.")
            messagebox.showinfo("Berhasil", f"Ruang Diskusi {room_id} berhasil dibooking selama 5 detik!")
            self.update_history()
        else:
            messagebox.showerror("Gagal", f"Ruang Diskusi {room_id} penuh!")

    # Notif untuk waktu selesai booking Rudis
    def check_time_expired(self):
        now = datetime.now()
        for room_id, room in self.ruang_diskusi_status.items():
            if room["status"] == "Terisi" and room["waktu_selesai"] and now >= room["waktu_selesai"]:
                room["status"] = "Kosong"
                room["waktu_selesai"] = None
                messagebox.showinfo("Waktu Habis", f"Waktu booking untuk Ruang Diskusi {room_id} sudah habis!")
        
        self.root.after(1000, self.check_time_expired)  # Periksa setiap detik

    def reset_table_or_room_status(self):
        now = datetime.now()
        for room_id, room in self.ruang_diskusi_status.items():
            if room["status"] == "Terisi" and room["waktu_selesai"] <= now:
                room["status"] = "Kosong"
                room["waktu_selesai"] = None
        self.root.after(60000, self.reset_table_or_room_status)  # Periksa setiap menit

    # Pilih kategori buku
    def show_book_category(self):
        self.set_previous_screen(self.show_activity_screen)

        book_window = tk.Toplevel(self.root)
        book_window.title("Pilih Kategori Buku")

        tk.Label(book_window, text="Pilih Kategori Buku", font=("Arial", 14, "bold")).pack(pady=10)
        categories = ["Fisika", "Biologi", "Matematika", "Kimia", "Pendidikan Matematika","Pendidikan Biologi", "Pendidikan Fisika", "Pendidikan IPA","Pendidikan Kimia", "Aktuaria", "Sains Data"]
        category_var = tk.StringVar(value=categories[0])
        tk.OptionMenu(book_window, category_var, *categories).pack(pady=5)

        tk.Button(book_window,text="Konfirmasi",command=lambda: self.book_book(category_var.get(), book_window),bg="blue",fg="white").pack(pady=10)
        tk.Button(book_window, text="Keluar", command=book_window.destroy, bg="red", fg="white").pack(pady=5)

    # Peminjaman buku
    def book_book(self, category, window):
        self.riwayat_booking.append(f"Buku kategori {category} dipinjam!")
        messagebox.showinfo("Berhasil", f"Buku kategori {category} dipinjam!")
        window.destroy()
        self.update_history()

    # Update riwayat pemesanan/peminjaman
    def update_history(self):
        self.riwayat_listbox.delete(0, tk.END)
        for riwayat in self.riwayat_booking:
            self.riwayat_listbox.insert(tk.END, riwayat)

    # Keluar dan kembali ke tampilan utama
    def quit_program(self):
        self.create_main_screen() # Untuk mengatur ulang elemen GUI dan Menampilkan tampilan utama


if __name__ == "__main__":
    root = tk.Tk()
    app = SistemBookingPerpustakaan(root)
    root.mainloop()