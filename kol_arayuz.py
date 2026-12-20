import ctypes
import gc
import os
import sys
import threading
import time
import tkinter as tk
import winreg
from tkinter import ttk

import hid
import vgamepad as vg

try:
    import pystray
    from PIL import Image, ImageDraw
    TEPSI_VAR = True
except Exception:
    TEPSI_VAR = False

VID, PID = 0x054C, 0x0268
B = vg.XUSB_BUTTON

LED = [0x01] + [0]*8 + [0x02] + [0xFF, 0x27, 0x10, 0x00, 0x32]*4
LED += [0]*(49 - len(LED))

XBOX_BAYT2 = {
    0x01: B.XUSB_GAMEPAD_BACK,
    0x02: B.XUSB_GAMEPAD_LEFT_THUMB,
    0x04: B.XUSB_GAMEPAD_RIGHT_THUMB,
    0x08: B.XUSB_GAMEPAD_START,
    0x10: B.XUSB_GAMEPAD_DPAD_UP,
    0x20: B.XUSB_GAMEPAD_DPAD_RIGHT,
    0x40: B.XUSB_GAMEPAD_DPAD_DOWN,
    0x80: B.XUSB_GAMEPAD_DPAD_LEFT,
}
XBOX_BAYT3 = {
    0x04: B.XUSB_GAMEPAD_LEFT_SHOULDER,
    0x08: B.XUSB_GAMEPAD_RIGHT_SHOULDER,
    0x10: B.XUSB_GAMEPAD_Y,
    0x20: B.XUSB_GAMEPAD_B,
    0x40: B.XUSB_GAMEPAD_A,
    0x80: B.XUSB_GAMEPAD_X,
}
XBOX_BAYT4 = {0x01: B.XUSB_GAMEPAD_GUIDE}

DUGMELER = [
    ("Yukarı", 2, 0x10), ("Aşağı", 2, 0x40), ("Sol", 2, 0x80),
    ("Sağ", 2, 0x20), ("Üçgen", 3, 0x10), ("Daire", 3, 0x20),
    ("Çarpı", 3, 0x40), ("Kare", 3, 0x80), ("Sol omuz", 3, 0x04),
    ("Sağ omuz", 3, 0x08), ("Seç", 2, 0x01), ("Başlat", 2, 0x08),
    ("Sol çubuk bas", 2, 0x02), ("Sağ çubuk bas", 2, 0x04),
    ("Ana tuş", 4, 0x01),
]

ACIK = "#2ecc71"
KAPALI = "#e6e6e6"

KAYIT_YOLU = r"Software\Microsoft\Windows\CurrentVersion\Run"
KAYIT_ADI = "OyunKoluDonusturucu"


def baslatma_komutu():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --gizli'
    betik = os.path.abspath(sys.argv[0])
    pythonw = sys.executable.replace("python.exe", "pythonw.exe")
    return f'"{pythonw}" "{betik}" --gizli'


def baslangic_acik_mi():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KAYIT_YOLU) as k:
            winreg.QueryValueEx(k, KAYIT_ADI)
            return True
    except OSError:
        return False


def baslangic_ayarla(acik):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KAYIT_YOLU, 0,
                        winreg.KEY_SET_VALUE) as k:
        if acik:
            winreg.SetValueEx(k, KAYIT_ADI, 0, winreg.REG_SZ, baslatma_komutu())
        else:
            try:
                winreg.DeleteValue(k, KAYIT_ADI)
            except FileNotFoundError:
                pass


def eksen(v):
    f = (v - 128) / 127.0
    if abs(f) < 0.08:
        return 0.0
    return max(-1.0, min(1.0, f))


class Kopru:
    """Kolu okuyup sanal Xbox koluna aktaran arka plan işi."""

    def __init__(self):
        self.calisiyor = True
        self.etkin = True
        self.bagli = False
        self.rapor = None
        self.hata = ""
        self.pad = None
        self.is_parcacigi = threading.Thread(target=self.dongu, daemon=True)
        self.is_parcacigi.start()

    def kol_ac(self):
        try:
            d = hid.device()
            d.open(VID, PID)
            d.set_nonblocking(True)
            d.write(LED)
            return d
        except Exception:
            return None

    def pad_ayarla(self):
        if self.etkin and self.pad is None:
            try:
                self.pad = vg.VX360Gamepad()
                self.hata = ""
            except Exception:
                self.hata = "Sanal sürücü (ViGEmBus) bulunamadı."
                self.etkin = False
        elif not self.etkin and self.pad is not None:
            self.pad = None
            gc.collect()

    def pad_guncelle(self, r):
        maske = 0
        for bit, dugme in XBOX_BAYT2.items():
            if r[2] & bit:
                maske |= dugme
        for bit, dugme in XBOX_BAYT3.items():
            if r[3] & bit:
                maske |= dugme
        for bit, dugme in XBOX_BAYT4.items():
            if r[4] & bit:
                maske |= dugme
        p = self.pad
        p.report.wButtons = maske
        p.left_joystick_float(x_value_float=eksen(r[6]), y_value_float=-eksen(r[7]))
        p.right_joystick_float(x_value_float=eksen(r[8]), y_value_float=-eksen(r[9]))
        p.left_trigger(value=r[18])
        p.right_trigger(value=r[19])
        p.update()

    def dongu(self):
        dev = None
        son_veri = time.time()
        while self.calisiyor:
            self.pad_ayarla()
            if dev is None:
                dev = self.kol_ac()
                if dev is None:
                    self.bagli = False
                    self.rapor = None
                    time.sleep(0.5)
                    continue
                self.bagli = True
                son_veri = time.time()
            try:
                r = dev.read(64)
            except Exception:
                try:
                    dev.close()
                except Exception:
                    pass
                dev = None
                self.bagli = False
                self.rapor = None
                continue

            if not r or len(r) < 26:
                if time.time() - son_veri > 2:
                    try:
                        dev.write(LED)
                    except Exception:
                        pass
                    son_veri = time.time()
                time.sleep(0.002)
                continue

            son_veri = time.time()
            self.rapor = r
            if self.pad is not None:
                try:
                    self.pad_guncelle(r)
                except Exception:
                    pass

        self.pad = None
        gc.collect()
        if dev is not None:
            try:
                dev.close()
            except Exception:
                pass


class Arayuz:
    def __init__(self):
        self.kopru = Kopru()
        if baslangic_acik_mi():
            try:
                baslangic_ayarla(True)
            except Exception:
                pass
        self.kok = tk.Tk()
        self.kok.title("Oyun Kolu Dönüştürücü")
        self.kok.resizable(False, False)
        self.tepsi = None
        self.istek = None
        self.kok.protocol("WM_DELETE_WINDOW", self.kapat)
        self.arayuz_kur()
        try:
            import sir
            sir.kur(self.kok)
        except Exception:
            pass
        if "--gizli" in sys.argv:
            self.arkaya_kucult()
        self.yenile()
        self.kok.mainloop()

    def arayuz_kur(self):
        # 1) Deneme kutusu
        sol = ttk.LabelFrame(self.kok, text="Deneme", padding=8)
        sol.grid(row=0, column=0, rowspan=3, padx=8, pady=8, sticky="n")

        self.kol_etiketi = tk.Label(sol, text="", font=("Segoe UI", 10, "bold"))
        self.kol_etiketi.pack(pady=(0, 6))

        dugme_alani = tk.Frame(sol)
        dugme_alani.pack()
        self.etiketler = {}
        for i, (ad, bayt, bit) in enumerate(DUGMELER):
            e = tk.Label(dugme_alani, text=ad, width=12, relief="groove", bg=KAPALI)
            e.grid(row=i // 3, column=i % 3, padx=2, pady=2)
            self.etiketler[ad] = (e, bayt, bit)

        cubuk_alani = tk.Frame(sol)
        cubuk_alani.pack(pady=8)
        self.tuvaller = []
        for ad in ("Sol çubuk", "Sağ çubuk"):
            k = tk.Frame(cubuk_alani)
            k.pack(side="left", padx=14)
            tk.Label(k, text=ad).pack()
            t = tk.Canvas(k, width=110, height=110, bg="white",
                          highlightthickness=1, highlightbackground="#888")
            t.create_oval(5, 5, 105, 105, outline="#aaa")
            nokta = t.create_oval(50, 50, 60, 60, fill="#c0392b", outline="")
            t.pack()
            self.tuvaller.append((t, nokta))

        tetik_alani = tk.Frame(sol)
        tetik_alani.pack(fill="x")
        self.tetikler = []
        for ad in ("Sol tetik", "Sağ tetik"):
            k = tk.Frame(tetik_alani)
            k.pack(fill="x", pady=2)
            tk.Label(k, text=ad, width=10, anchor="w").pack(side="left")
            c = ttk.Progressbar(k, maximum=255, length=220)
            c.pack(side="left")
            self.tetikler.append(c)

        # 2) Denetleyici kutusu
        k2 = ttk.LabelFrame(self.kok, text="Denetleyici", padding=8)
        k2.grid(row=0, column=1, padx=8, pady=(8, 4), sticky="ew")
        self.durum_etiketi = tk.Label(k2, text="", wraplength=200, justify="left")
        self.durum_etiketi.pack(anchor="w")
        self.hata_etiketi = tk.Label(k2, text="", fg="#c0392b", wraplength=200, justify="left")
        self.hata_etiketi.pack(anchor="w")
        self.acma_dugmesi = ttk.Button(k2, text="Kapat", command=self.ac_kapa)
        self.acma_dugmesi.pack(fill="x", pady=(6, 0))
        self.baslangic_degisken = tk.BooleanVar(value=baslangic_acik_mi())
        ttk.Checkbutton(k2, text="Bilgisayar açılınca\notomatik başlat",
                        variable=self.baslangic_degisken,
                        command=self.baslangic_degistir).pack(anchor="w", pady=(8, 0))

        # 3) Arkaya küçült kutusu
        k3 = ttk.LabelFrame(self.kok, text="Arkaya Küçült", padding=8)
        k3.grid(row=1, column=1, padx=8, pady=4, sticky="ew")
        tk.Label(k3, text="Pencere gizlenir, program\narka planda çalışmaya devam eder.",
                 justify="left").pack(anchor="w")
        ttk.Button(k3, text="Arkaya küçült", command=self.arkaya_kucult).pack(fill="x", pady=(6, 0))

        # 4) Emeği geçenler kutusu
        k4 = ttk.LabelFrame(self.kok, text="Emeği Geçenler", padding=8)
        k4.grid(row=2, column=1, padx=8, pady=(4, 8), sticky="new")
        tk.Label(k4, text="İmparator Neron").pack(anchor="w")
        self.konusan = ttk.Button(k4, text="Saygıdeğer Konuşan", command=self.konusan_bas)
        self.konusan.pack(fill="x", pady=(6, 0))

    # ---- düğme işlevleri ----
    def baslangic_degistir(self):
        try:
            baslangic_ayarla(self.baslangic_degisken.get())
        except Exception:
            self.baslangic_degisken.set(baslangic_acik_mi())
            self.kopru.hata = "Başlangıç ayarı değiştirilemedi."

    def ac_kapa(self):
        k = self.kopru
        if not k.etkin:
            k.hata = ""
        k.etkin = not k.etkin

    def konusan_bas(self):
        if self.konusan.cget("text") == "Claude":
            self.konusan.config(text="Saygıdeğer Konuşan")
        else:
            self.konusan.config(text="Claude")

    def tepsi_baslat(self):
        if not TEPSI_VAR or self.tepsi is not None:
            return
        resim = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        cizim = ImageDraw.Draw(resim)
        cizim.ellipse((4, 4, 60, 60), fill=(30, 132, 73, 255))
        cizim.ellipse((14, 24, 28, 38), fill=(255, 255, 255, 255))
        cizim.ellipse((36, 24, 50, 38), fill=(255, 255, 255, 255))
        menu = pystray.Menu(
            pystray.MenuItem("Göster", self.tepsi_goster, default=True),
            pystray.MenuItem("Çık", self.tepsi_cik),
        )
        self.tepsi = pystray.Icon("kol", resim, "Oyun Kolu Dönüştürücü", menu)
        self.tepsi.run_detached()

    def tepsi_goster(self, icon=None, item=None):
        self.istek = "goster"

    def tepsi_cik(self, icon=None, item=None):
        self.istek = "kapat"

    def arkaya_kucult(self):
        if TEPSI_VAR:
            self.tepsi_baslat()
            self.kok.withdraw()
        else:
            self.kok.iconify()

    def goster(self):
        self.kok.deiconify()
        self.kok.lift()
        if self.tepsi is not None:
            try:
                self.tepsi.stop()
            except Exception:
                pass
            self.tepsi = None

    def kapat(self):
        self.kopru.calisiyor = False
        if self.tepsi is not None:
            try:
                self.tepsi.stop()
            except Exception:
                pass
        self.kopru.is_parcacigi.join(timeout=1.5)
        self.kok.destroy()

    # ---- ekranı yenileme ----
    def yenile(self):
        if self.istek == "goster":
            self.istek = None
            self.goster()
        elif self.istek == "kapat":
            self.istek = None
            self.kapat()
            return

        k = self.kopru
        r = k.rapor

        if k.bagli:
            self.kol_etiketi.config(text="Kol: bağlı", fg="#1e8449")
        else:
            self.kol_etiketi.config(text="Kol: bekleniyor (USB'ye takın)", fg="#b9770e")

        if k.etkin:
            self.durum_etiketi.config(text="Açık: oyunlar kolu\nXbox kolu olarak görür.", fg="#1e8449")
            self.acma_dugmesi.config(text="Kapat")
        else:
            self.durum_etiketi.config(text="Kapalı: oyunlar kolu görmez.", fg="#7b241c")
            self.acma_dugmesi.config(text="Aç")
        self.hata_etiketi.config(text=k.hata)

        for ad, (e, bayt, bit) in self.etiketler.items():
            basili = bool(r and (r[bayt] & bit))
            renk = ACIK if basili else KAPALI
            if e.cget("bg") != renk:
                e.config(bg=renk)

        for (tuval, nokta), (ix, iy) in zip(self.tuvaller, ((6, 7), (8, 9))):
            x = y = 0.0
            if r:
                x = (r[ix] - 128) / 127.0
                y = (r[iy] - 128) / 127.0
            cx, cy = 55 + x * 48, 55 + y * 48
            tuval.coords(nokta, cx - 5, cy - 5, cx + 5, cy + 5)

        for cubuk, i in zip(self.tetikler, (18, 19)):
            cubuk["value"] = r[i] if r else 0

        self.kok.after(30, self.yenile)


def tek_kopya():
    ctypes.windll.kernel32.CreateMutexW(None, False, "OyunKoluDonusturucuKilidi")
    return ctypes.windll.kernel32.GetLastError() != 183


if __name__ == "__main__":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    if not tek_kopya():
        ctypes.windll.user32.MessageBoxW(0, "Program zaten çalışıyor.", "Oyun Kolu Dönüştürücü", 0x40)
        sys.exit()
    Arayuz()
