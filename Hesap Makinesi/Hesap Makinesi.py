import tkinter as tk
from tkinter import messagebox, filedialog
import math
import datetime

pencere = tk.Tk()
pencere.title("Gelişmiş Hesap Makinesi")
pencere.geometry("420x650")
pencere.configure(bg="#2c2f33")
pencere.resizable(True,True)

giris = tk.Entry(pencere, font=("Arial", 24), borderwidth=5, relief="flat",
                 justify="right", bg="#23272a", fg="white")
giris.grid(row=0, column=0, columnspan=5, padx=10, pady=20, ipadx=5, ipady=15)

gecmis = []

def butona_tikla(karakter):
    giris.insert(tk.END, karakter)

def temizle():
    giris.delete(0, tk.END)

def geri_al():
    mevcut = giris.get()
    giris.delete(0, tk.END)
    giris.insert(0, mevcut[:-1])

def hesapla():
    try:
        ifade = giris.get()
        ifade = ifade.replace("^", "**")
        ifade = ifade.replace("√", "math.sqrt")
        ifade = ifade.replace("log", "math.log10")
        ifade = ifade.replace("ln", "math.log")
        ifade = ifade.replace("π", str(math.pi))
        ifade = ifade.replace("e", str(math.e))
        ifade = ifade.replace("sin", "math.sin")
        ifade = ifade.replace("cos", "math.cos")
        ifade = ifade.replace("tan", "math.tan")
        ifade = ifade.replace("%", "/100")

        sonuc = eval(ifade)
        giris.delete(0, tk.END)
        giris.insert(tk.END, str(sonuc))
        gecmis.append(f"{ifade} = {sonuc}")
    except:
        giris.delete(0, tk.END)
        giris.insert(tk.END, "HATA")

def gecmisi_goster():
    messagebox.showinfo("İşlem Geçmişi", "\n".join(gecmis) if gecmis else "Geçmiş boş.")

def gecmisi_temizle():
    gecmis.clear()
    messagebox.showinfo("Geçmiş", "Geçmiş temizlendi.")

def kaydet():
    if not gecmis:
        messagebox.showwarning("Uyarı", "Kaydedilecek geçmiş yok.")
        return
    yol = filedialog.asksaveasfilename(defaultextension=".txt")
    if yol:
        with open(yol, "w") as f:
            for satir in gecmis:
                f.write(satir + "\n")
        messagebox.showinfo("Kaydedildi", "Geçmiş başarıyla kaydedildi.")

def saat_ekle():
    simdi = datetime.datetime.now()
    giris.insert(tk.END, simdi.strftime("%H:%M"))

# Butonlar: geri alma '←' C ve diğerleriyle birlikte, sütun numaraları güncel
butonlar = [
    ('C', 1, 0), ('←', 1, 1), ('(', 1, 2), (')', 1, 3), ('/', 1, 4),
    ('7', 2, 0), ('8', 2, 1), ('9', 2, 2), ('*', 2, 3), ('%', 2, 4),
    ('4', 3, 0), ('5', 3, 1), ('6', 3, 2), ('-', 3, 3), ('^', 3, 4),
    ('1', 4, 0), ('2', 4, 1), ('3', 4, 2), ('+', 4, 3), ('√', 4, 4),
    ('0', 5, 0), ('.', 5, 1), ('=', 5, 2), ('sin', 5, 3), ('cos', 5, 4),
    ('tan', 6, 0), ('log', 6, 1), ('ln', 6, 2), ('π', 6, 3), ('e', 6, 4),
    ('Saat', 7, 0), ('Geçmiş', 7, 1), ('Kaydet', 7, 2), ('Temizle', 7, 3, 2)
]

for buton in butonlar:
    yazi = buton[0]
    satir = buton[1]
    sutun = buton[2]
    colspan = buton[3] if len(buton) == 4 else 1

    if yazi == 'C':
        komut = temizle
        renk = "#e74c3c"
    elif yazi == '←':
        komut = geri_al
        renk = "#f39c12"
    elif yazi == '=':
        komut = hesapla
        renk = "#2ecc71"
    elif yazi == 'Geçmiş':
        komut = gecmisi_goster
        renk = "#7289da"
    elif yazi == 'Temizle':
        komut = gecmisi_temizle
        renk = "#c0392b"
    elif yazi == 'Kaydet':
        komut = kaydet
        renk = "#7289da"
    elif yazi == 'Saat':
        komut = saat_ekle
        renk = "#7289da"
    else:
        komut = lambda x=yazi: butona_tikla(x)
        renk = "#7289da"

    btn = tk.Button(pencere, text=yazi, width=6, height=2, font=("Arial", 14),
                    bg=renk, fg="white", command=komut, relief="flat", activebackground="#99aab5")
    btn.grid(row=satir, column=sutun, columnspan=colspan, padx=5, pady=5, ipadx=5, ipady=10)

pencere.mainloop()
