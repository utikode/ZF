import tkinter as tk
from tkinter import messagebox

def on_button_click():
    """Fungsi yang dipanggil ketika tombol diklik"""
    name = entry_name.get()
    if name:
        messagebox.showinfo("Sapaan", f"Halo, {name}! Selamat datang di aplikasi GUI Python.")
    else:
        messagebox.showwarning("Input Kosong", "Silakan masukkan nama Anda terlebih dahulu.")

# Membuat jendela utama
root = tk.Tk()
root.title("Aplikasi GUI Sederhana")
root.geometry("400x300")

# Label judul
label_title = tk.Label(root, text="Selamat Datang!", font=("Arial", 16))
label_title.pack(pady=20)

# Label instruksi
label_instruction = tk.Label(root, text="Masukkan nama Anda:")
label_instruction.pack()

# Entry untuk input nama
entry_name = tk.Entry(root, width=30)
entry_name.pack(pady=10)

# Tombol untuk memicu aksi
button_greet = tk.Button(root, text="Sapa Saya", command=on_button_click, bg="#4CAF50", fg="white")
button_greet.pack(pady=10)

# Tombol untuk keluar
button_exit = tk.Button(root, text="Keluar", command=root.quit, bg="#f44336", fg="white")
button_exit.pack(pady=10)

# Menjalankan loop utama aplikasi
root.mainloop()
