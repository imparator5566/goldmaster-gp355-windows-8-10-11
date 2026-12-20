# Oyun Kolu Dönüştürücü

**Goldmaster GP-355 (PC/PS3) oyun kolunu Windows 8, 8.1, 10 ve 11'de çalıştırır.**

Goldmaster GP-355 gibi PS3 uyumlu bazı oyun kolları Windows XP, Vista ve 7'de sorunsuz çalışır, yeni Windows sürümlerinde ise çalışmaz: kol takılınca üç ışığı yanıp söner, Aygıt Yöneticisi hata göstermez ama tuşlara basınca hiçbir şey olmaz.

Nedeni sürücünün eksik olması değil. Kol, bilgisayardan bir "uyan" paketi bekliyor. Eski Windows sürümleri bunu kendiliğinden gönderiyordu, yenileri göndermiyor. Bu program kolu uyandırır, okur ve oyunlara **Xbox 360 kolu** olarak sunar. Böylece yeni oyunlar da kolu tanır.

Ek bir sürücü imzası, test modu ya da Steam gerekmez.

## İndirme

Hazır program: [**Releases**](../../releases/latest) sayfasındaki `OyunKolu.exe`.

## Gerekenler

1. Windows 8, 8.1, 10 ya da 11 (64 bit)
2. [ViGEmBus](https://github.com/nefarius/ViGEmBus/releases) sanal kol sürücüsü
3. USB ile bağlı kol

## Kurulum

1. **ViGEmBus'ı kurun.** Yukarıdaki bağlantıdaki en son sürümün `ViGEmBus_..._x64_x86_arm64.exe` dosyasını indirip kurun, ardından bilgisayarı yeniden başlatın. Bu adımı atlamayın, program sanal kolu bu sürücü sayesinde oluşturur.
2. `OyunKolu.exe` dosyasını kalıcı bir klasöre koyun (örneğin Belgeler içinde `OyunKolu`). Silebileceğiniz bir yere koymayın, otomatik başlatma dosyanın yerini hatırlar.
3. Kolu USB'ye takın.
4. `OyunKolu.exe` dosyasına çift tıklayın.

## Kullanım

Pencerede dört kutu vardır:

| Kutu | Ne yapar |
|---|---|
| **Deneme** | Kolun tuşlarına, çubuklarına ve tetiklerine basın. Basılan düğme yeşil yanar. Üstte "Kol: bağlı" yazmalıdır. |
| **Denetleyici** | "Kapat" sanal Xbox kolunu çıkarır, "Aç" geri getirir. "Bilgisayar açılınca otomatik başlat" kutusu programı her açılışta pencere göstermeden başlatır. |
| **Arkaya Küçült** | Pencereyi gizler, program çalışmaya devam eder. Saat yanındaki yeşil simgeye tıklayınca pencere döner. Simgeye sağ tıklayıp "Çık" derseniz program kapanır. |
| **Emeği Geçenler** | Programın yapımına katkıda bulunanlar. |

Doğrulamak için tarayıcıda [hardwaretester.com/gamepad](https://hardwaretester.com/gamepad) adresine gidip tuşlara basabilirsiniz.

Turbo (hızlı basma) tuşu kolun kendi içinde çalışır: Turbo'ya basıp bir oyun tuşunu basılı tutunca kol o tuşa art arda basar. Program bu tuşlara karışmaz.

## Sorun giderme

- **"Kol: bekleniyor" yazıyor:** Kolu çıkarıp tekrar takın, başka bir USB girişi deneyin (mümkünse USB 2.0).
- **"Sanal sürücü (ViGEmBus) bulunamadı":** ViGEmBus kurulu değil ya da kurulumdan sonra bilgisayar yeniden başlatılmadı.
- **Oyunda iki kol görünüyor ya da tuşlar iki kez basılıyor:** Büyük olasılıkla Steam kolu da yönetiyor. Steam'de *Ayarlar > Denetleyici > Genel Denetleyici Ayarları* altında "PlayStation yapılandırma desteği"ni kapatın.
- **"Program zaten çalışıyor":** Program arka planda açık. Saat yanındaki yeşil simgeye tıklayın.

## Antivirüs ve Windows uyarıları

`OyunKolu.exe`, Python programının PyInstaller ile tek dosyaya çevrilmiş halidir. Bu yöntemle üretilen dosyalar Windows SmartScreen ve bazı antivirüsler tarafından "tanınmayan yayıncı" ya da zararlı olarak işaretlenebilir. Bu bir yanlış alarmdır.

"Otomatik başlat" kutusunu işaretlerseniz program, Windows'un başlangıç listesine (kullanıcı kaydı) kendini ekler. Kutuyu kaldırınca kayıt silinir.

Güvenmek istemiyorsanız kaynak koddan kendiniz çalıştırabilirsiniz:

```
pip install -r requirements.txt
python kol_arayuz.py
```

## Sınırlar

- Program yalnızca bir **Goldmaster GP-355** üzerinde denendi (USB kimliği `VID 054C`, `PID 0268`; kol kendini Sony DualShock 3 olarak tanıtıyor).
- Yalnızca **Windows 10**'da denendi. Windows 8, 8.1 ve 11'de denenmedi.
- Aynı model kolun farklı üretim partilerinde farklı çipler olabilir. Kolunuz farklı davranırsa tuş eşlemesi uymayabilir.
- Titreşim (rumble) desteklenmez. Yalnızca tuşlar, çubuklar ve tetikler çalışır.
- Kol hareket algılayıcıları (Sixaxis) kullanılmaz.

**Çalışmadıysa** bir *Issue* açıp kolunuzun VID ve PID numarasını (Aygıt Yöneticisi > Ayrıntılar > Donanım Kimlikleri) ve hangi tuşun yanlış çıktığını yazın.

## Kaldırma

1. Programda "Bilgisayar açılınca otomatik başlat" kutusunun işaretini kaldırın.
2. Saat yanındaki simgeye sağ tıklayıp "Çık" deyin.
3. `OyunKolu.exe` dosyasını silin.
4. ViGEmBus'ı da kaldırmak isterseniz: *Ayarlar > Uygulamalar* bölümünden "Nefarius Virtual Gamepad Emulation Bus Driver"ı kaldırın.

## Emeği geçenler

İmparator Neron · Saygıdeğer Konuşan

Dertlilere derman olması dileğiyle.
