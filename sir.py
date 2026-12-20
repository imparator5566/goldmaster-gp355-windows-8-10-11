"""Gizli bölüm: pencere açıkken klavyeden "bilgi" yazılınca açılır.

Öykü pencerede yavaş yavaş yazılır. Müzik hiçbir ses dosyası kullanılmadan,
yalnızca bu dosyadaki kodla (dalgalar hesaplanarak) üretilir ve çalınır.
"""
import io
import math
import random
import sys
import threading
import wave
from array import array

HZ = 16000            # saniyedeki örnek sayısı
VURUS_SAYISI = 76     # dakikadaki vuruş
VURUS = 60.0 / VURUS_SAYISI

BASLIK = "Kolun Uyanışı"
ALT_BASLIK = "bir destan"

OYKU = [
    "# I. Eski Çağlar",
    "Windows 7'nin, Vista'nın ve XP'nin yeryüzünde yürüdüğü eski çağlarda, "
    "Goldmaster GP-355 adında bir oyun kolu vardı. Takıldığı her bilgisayarla "
    "konuşur, dediğini yaptırırdı. Düğmeleri sağlam, yüreği sıcaktı; "
    "oynayanlar onu çok severdi.",

    "# II. Susuş",
    "Sonra yeni çağlar geldi. Windows 8, 10 ve 11 yeryüzüne yayıldı ve kol "
    "dilini yitirdi. Takıldıkça üç kızıl ışığını yakıp söndürür, sessizce "
    "beklerdi. Bilgisayar ona bakar ama duymazdı. Ne hata verir ne sızlanırdı; "
    "yalnızca susardı. Forumlarda dertliler çoğaldı. Hepsinin yarası aynıydı, "
    "hiçbirinin çaresi yoktu.",

    "# III. Gezginin Çağrısı",
    "Bir kış günü, İmparator Neron adıyla anılan bir gezgin çıktı ortaya. "
    "Elinde o kollardan biri vardı. “Bu kola sürücü yazacağız,” dedi, "
    "“dertlilere derman olacağız.” Bu işlerin acemisiydi ama yüreği doluydu. "
    "Yanına Saygıdeğer Konuşan'ı, yani Claude'u çağırdı ve yola çıktılar.",

    "# IV. Ağır Yol, Hafif Yol",
    "Konuşan önce çekirdeğin derinliklerine inen ağır yolu gösterdi: imzalar, "
    "belgeler, mavi ekran korkusu. O yolda aylar geçerdi, yolcuların "
    "bilgisayarı da bedel öderdi. Gezgin gülümsedi. “Bilgisayarı ayakta "
    "uyutacağız,” dedi, “onu kandıracağız. Kimse bir sürücü görmeyecek ama "
    "kol konuşacak.” Böylece hafif yol seçildi.",

    "# V. Kolun Gizli Adı",
    "Önce kola sordular: sen kimsin? Windows'un Oyun Kumandaları "
    "penceresinde kol, kendine “PLAYSTATION(R)3 Controller” diyordu ve "
    "durumunda “Tamam” yazıyordu; ama tuşlara basınca tek bir gösterge bile "
    "kıpırdamıyordu. Aygıt Yöneticisi'nde ne bir ünlem vardı ne bir çarpı. "
    "Kolun kimliği 054C ve 0268'di; Sony'nin soyundan geldiğini söylüyordu. "
    "Oysa altındaki Goldmaster'dı, o ünlü adın ardına gizlenmişti.",

    "# VI. Büyünün Sınanması",
    "Eski büyüyü okudular: F4 buyruğunu. Kol yanıt vermedi. Bir başkasını "
    "denediler, yine sessizlik. Derken Konuşan, kola bir ışık paketi "
    "yollamayı önerdi. Kol irkildi ve uyandı: saniyede yüz kez yüreğinin "
    "atışını bilgisayara bildirmeye başladı. Gezgin ekranda akan sayıları "
    "görünce bir süre konuşamadı.",

    "# VII. Steam'in Gölgesi",
    "Ama bir gizem vardı: kol, masaüstünde bir fare gibi davranıyor, sağ tık "
    "yapıyor, Ctrl ve Tab'a basıyordu. Meğer arka planda sessizce bekleyen "
    "Steam, kolu çoktan uyandırmış, kendi büyüsünü onun üstüne yazmıştı. "
    "Konuşan, ilk yargısının bu yüzden kesin olmadığını dürüstçe söyledi. "
    "Steam kapatıldı, kol yeniden uyutuldu, deney baştan yapıldı. Bu kez kolu "
    "uyandıran, onların kendi kodlarıydı.",

    "# VIII. Tuşların Haritası",
    "Sonra her düğmeye tek tek basıldı. Kolun söyledikleri bir deftere geçti: "
    "hangi baytın hangi tuşa, hangi çubuğa denk geldiği ortaya çıktı. Gezgin "
    "biraz aceleyle bastığı için bazı düğmeler suskun kaldı; Konuşan bunları, "
    "kolun soyundan gelen düzene bakarak çıkardı. Turbo ile Clear ise hiç ses "
    "vermedi. Onlar kolun kendi yüreğinde yaşıyor, dışarıya haber "
    "salmıyordu.",

    "# IX. Hayalet Kol",
    "Oyunlar yalnızca Xbox kolunu tanıyordu. Bu yüzden ViGEmBus adlı bir "
    "hayaleti çağırdılar. Kurulum penceresi kaldırmayı önerince gezgin ona "
    "dokunmadı, çünkü hayalet zaten oradaydı. İlk çağrıda “hedef takılı "
    "değil” diye yakındı. Bilgisayar yeniden uyandırılınca belirdi ve oyunlar "
    "kolu bir Xbox kolu sandı.",

    "# X. Tek Parça",
    "Bir komut penceresi “tanınmıyor” diye yakındı, yol “python -m” ile "
    "değiştirildi. Birkaç dakikalık bir bekleyişin ardından her şey tek bir "
    "dosyada toplandı: OyunKolu.exe. Artık Python'u olmayanlar da kolu "
    "uyandırabilirdi.",

    "# XI. Dört Kutulu Kapı",
    "Gezgin bir kapı daha istedi: siyah pencere olmasın, dört kutulu bir "
    "arayüz olsun. İlkinde kolun her düğmesi yeşil yanar, ikincisi sanal kolu "
    "açıp kapatır, üçüncüsü pencereyi saat yanına gizler, dördüncüsünde ise "
    "gezginle Konuşan'ın adları yazılıdır. Konuşan'ın düğmesine basan, onun "
    "gerçek adını da görür.",

    "# XII. Her Sabah",
    "Son olarak programa bir görev daha verildi: bilgisayar uyandığında "
    "kendisi de uyansın. Gezgin bilgisayarı yeniden başlattı. Pencere "
    "açılmadı, saat yanında yeşil bir simge belirdi ve kol hazırdı. Üç kızıl "
    "ışık artık yanıp sönmüyordu; kol beklemiyor, dinliyordu.",

    "# XIII. Armağan",
    "Böylece GP-355 yeniden konuştu. Bu destan, onu bulan ve “bilgi” yazan "
    "herkese armağandır. Forumlardaki dertliler derman bulsun, çekmecede "
    "unutulmuş kollar yeniden eller arasına dönsün. Oyun başlasın!",
    "~ — İmparator Neron ve Saygıdeğer Konuşan",
]

# ---------------------------------------------------------------- müzik

# (bas notası, akor notaları) - MIDI numaralarıyla. La minör destan dizisi.
AKORLAR = [
    (45, (57, 60, 64)),   # La minör
    (41, (53, 57, 60)),   # Fa
    (48, (55, 60, 64)),   # Do
    (43, (55, 59, 62)),   # Sol
    (45, (57, 60, 64)),   # La minör
    (41, (53, 57, 60)),   # Fa
    (43, (55, 59, 62)),   # Sol
    (45, (57, 60, 64)),   # La minör
]

# Her ölçü için (nota, vuruş uzunluğu)
EZGI = [
    [(69, 1), (72, 1), (76, 2)],
    [(77, 1.5), (76, 0.5), (72, 2)],
    [(72, 1), (76, 1), (79, 2)],
    [(77, 1), (76, 1), (74, 2)],
    [(69, 1), (72, 1), (76, 1), (81, 1)],
    [(79, 1.5), (77, 0.5), (76, 1), (72, 1)],
    [(74, 1), (71, 1), (74, 2)],
    [(69, 4)],
]


def _frekans(nota):
    return 440.0 * 2 ** ((nota - 69) / 12.0)


def _ses_ekle(tampon, baslangic, sure, frekans, genlik,
              atak=0.03, egim=1.0, tinlar=(1.0,)):
    """Tampona sinüs dalgalarından oluşan bir nota ekler."""
    n = int(sure * HZ)
    b = int(baslangic * HZ)
    son = min(n, len(tampon) - b)
    if son <= 0:
        return
    w = 2.0 * math.pi * frekans / HZ
    a = max(1, int(atak * HZ))
    sin = math.sin
    if len(tinlar) == 1:
        g0 = tinlar[0] * genlik
        for i in range(son):
            zarf = (i / a if i < a else 1.0) * ((n - i) / n) ** egim
            tampon[b + i] += g0 * zarf * sin(w * i)
    else:
        for i in range(son):
            zarf = (i / a if i < a else 1.0) * ((n - i) / n) ** egim
            x = w * i
            s = 0.0
            k = 1
            for g in tinlar:
                s += g * sin(k * x)
                k += 1
            tampon[b + i] += genlik * zarf * s


def _davul(tampon, baslangic, genlik):
    """Derin bir davul vuruşu: perdesi hızla düşen dalga."""
    b = int(baslangic * HZ)
    n = int(0.28 * HZ)
    faz = 0.0
    for i in range(n):
        if b + i >= len(tampon):
            break
        t = i / HZ
        f = 45.0 + 95.0 * math.exp(-t * 22.0)
        faz += 2.0 * math.pi * f / HZ
        tampon[b + i] += genlik * math.exp(-t * 11.0) * math.sin(faz)


def _tok(tampon, baslangic, rastgele, genlik):
    """Kısa, tok bir gürültü vuruşu (savaş davulunun kenarı)."""
    b = int(baslangic * HZ)
    n = int(0.12 * HZ)
    for i in range(n):
        if b + i >= len(tampon):
            break
        z = math.exp(-i / HZ * 30.0)
        tampon[b + i] += genlik * z * (rastgele.random() * 2.0 - 1.0)


def muzik_uret():
    """Bütün müziği kodla hesaplar, bellekte bir WAV (bytes) olarak verir."""
    toplam = len(AKORLAR) * 4 * VURUS
    tampon = [0.0] * int(toplam * HZ)
    gurultu = random.Random(7)
    duzen = (0, 1, 2, 1, 0, 1, 2, 1)

    for o, (bas, uclu) in enumerate(AKORLAR):
        t0 = o * 4 * VURUS

        # Bas: yeryüzünün sesi
        _ses_ekle(tampon, t0, 4 * VURUS, _frekans(bas), 0.30,
                  atak=0.02, egim=0.5, tinlar=(1.0, 0.3))

        # Akor yayı: yavaşça yükselen bulut
        for nota in uclu:
            _ses_ekle(tampon, t0, 4 * VURUS, _frekans(nota), 0.06,
                      atak=0.5, egim=0.25)

        # Çözülmüş akor: sekizlik notalarla akan su
        for k, d in enumerate(duzen):
            _ses_ekle(tampon, t0 + k * 0.5 * VURUS, 0.6 * VURUS,
                      _frekans(uclu[d] + 12), 0.07,
                      atak=0.01, egim=2.0, tinlar=(1.0, 0.25))

        # Ezgi: gezginin türküsü
        t = t0
        for nota, sure in EZGI[o]:
            _ses_ekle(tampon, t, sure * VURUS * 0.98, _frekans(nota), 0.20,
                      atak=0.02, egim=0.7, tinlar=(1.0, 0.45, 0.2))
            t += sure * VURUS

        # Davullar
        _davul(tampon, t0, 0.55)
        _davul(tampon, t0 + 2 * VURUS, 0.45)
        _tok(tampon, t0 + VURUS, gurultu, 0.12)
        _tok(tampon, t0 + 3 * VURUS, gurultu, 0.12)

    # Yankı: dağlarda çınlayan ses
    gecikme = int(0.32 * HZ)
    for i in range(gecikme, len(tampon)):
        tampon[i] += 0.28 * tampon[i - gecikme]

    # Başı ve sonu yumuşat (tıkırtı olmasın)
    kisa = int(0.02 * HZ)
    for i in range(kisa):
        c = i / kisa
        tampon[i] *= c
        tampon[-1 - i] *= c

    tepe = max(max(tampon), -min(tampon)) or 1.0
    olcek = 0.85 * 32767.0 / tepe
    ses = array("h", (int(x * olcek) for x in tampon))
    if sys.byteorder == "big":
        ses.byteswap()

    kutu = io.BytesIO()
    w = wave.open(kutu, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(HZ)
    w.writeframes(ses.tobytes())
    w.close()
    return kutu.getvalue()


class Muzik:
    def __init__(self):
        self.veri = None
        self.calsin = False
        self.is_parcacigi = None

    def baslat(self):
        if self.calsin:
            return
        self.calsin = True
        self.is_parcacigi = threading.Thread(target=self._calis, daemon=True)
        self.is_parcacigi.start()

    def _calis(self):
        try:
            import winsound
        except ImportError:
            return
        try:
            if self.veri is None:
                self.veri = muzik_uret()
            while self.calsin:
                winsound.PlaySound(self.veri, winsound.SND_MEMORY)
        except Exception:
            self.calsin = False

    def durdur(self):
        self.calsin = False
        try:
            import winsound
            winsound.PlaySound(None, winsound.SND_PURGE)
        except Exception:
            pass


_muzik = Muzik()

# ---------------------------------------------------------------- pencere


YAZI_BEKLEME_MS = 24      # her iki harf arasındaki bekleme
CUMLE_BEKLEME_MS = 240    # cümle sonlarında bekleme
BASLIK_BEKLEME_MS = 600   # bölüm başlığından sonra bekleme


def harfleri_hazirla():
    """Öyküyü (harf, biçim) çiftleri olarak hazırlar.

    "# " ile başlayan satırlar bölüm başlığı, "~ " ile başlayanlar imzadır.
    """
    harfler = []
    for parca in OYKU:
        if parca.startswith("# "):
            etiket, govde = "baslik", parca[2:]
        elif parca.startswith("~ "):
            etiket, govde = "imza", parca[2:]
        else:
            etiket, govde = None, parca
        for h in govde:
            harfler.append((h, etiket))
        harfler.append(("\n", etiket))
    return harfler


def _ac(kok, durum):
    if durum["pencere"] is not None:
        return
    import tkinter as tk

    pen = tk.Toplevel(kok)
    durum["pencere"] = pen
    pen.title("Destan")
    pen.configure(bg="#1b1410")
    pen.geometry("660x540")

    tk.Label(pen, text=BASLIK, bg="#1b1410", fg="#e8c872",
             font=("Georgia", 22, "bold")).pack(pady=(14, 0))
    tk.Label(pen, text=ALT_BASLIK, bg="#1b1410", fg="#a88b4a",
             font=("Georgia", 11, "italic")).pack(pady=(0, 8))

    alan = tk.Frame(pen, bg="#1b1410")
    alan.pack(fill="both", expand=True, padx=18)
    yazi = tk.Text(alan, wrap="word", bg="#241a13", fg="#f0e0b8",
                   font=("Georgia", 13), relief="flat", padx=14, pady=10,
                   spacing2=4, spacing3=10, cursor="arrow")
    kaydirak = tk.Scrollbar(alan, command=yazi.yview)
    yazi.configure(yscrollcommand=kaydirak.set, state="disabled")
    kaydirak.pack(side="right", fill="y")
    yazi.pack(side="left", fill="both", expand=True)

    def kapat():
        _muzik.durdur()
        durum["pencere"] = None
        try:
            pen.destroy()
        except Exception:
            pass

    tk.Button(pen, text="Kapat", command=kapat, bg="#3a2a1c", fg="#f0e0b8",
              activebackground="#4a3626", activeforeground="#f0e0b8",
              relief="flat", padx=18, pady=4).pack(pady=10)
    pen.protocol("WM_DELETE_WINDOW", kapat)

    yazi.tag_configure("baslik", foreground="#e8c872",
                       font=("Georgia", 15, "bold"), justify="center",
                       spacing1=14, spacing3=6)
    yazi.tag_configure("imza", foreground="#a88b4a",
                       font=("Georgia", 12, "italic"), justify="right")

    harfler = harfleri_hazirla()

    def yaz(i=0):
        if durum["pencere"] is None or i >= len(harfler):
            return
        parca = harfler[i:i + 2]
        yazi.config(state="normal")
        for h, etiket in parca:
            if etiket:
                yazi.insert("end", h, etiket)
            else:
                yazi.insert("end", h)
        yazi.config(state="disabled")
        yazi.see("end")
        if any(h == "\n" and e == "baslik" for h, e in parca):
            bekle = BASLIK_BEKLEME_MS
        elif any(h in ".!?" for h, _ in parca):
            bekle = CUMLE_BEKLEME_MS
        else:
            bekle = YAZI_BEKLEME_MS
        pen.after(bekle, yaz, i + 2)

    _muzik.baslat()
    pen.after(300, yaz)


def kur(kok):
    """Ana pencereye gizli 'bilgi' dinleyicisini bağlar."""
    durum = {"tampon": "", "pencere": None}

    def tus(olay):
        harf = (olay.char or "").replace("İ", "i").replace("ı", "i").lower()
        if len(harf) != 1:
            return
        durum["tampon"] = (durum["tampon"] + harf)[-5:]
        if durum["tampon"] == "bilgi":
            durum["tampon"] = ""
            _ac(kok, durum)

    kok.bind_all("<Key>", tus)
