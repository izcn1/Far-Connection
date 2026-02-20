# 📡 Far Connection - Professional Remote Desktop

Far Connection, TeamViewer kısıtlamalarına (süre sınırı, bağlantı kopması) takılmadan, kendi özel ağınız üzerinden (Tailscale, Local vb.) bilgisayarınızı yönetmenizi sağlayan yüksek hızlı ve güvenli bir uzak masaüstü uygulamasıdır.

## ✨ Öne Çıkan Özellikler

- **♾️ Sınırsız Bağlantı:** Hiçbir süre kısıtlaması olmadan saatlerce bağlı kalabilirsiniz.
- **🕒 Kesintisiz Çalışma:** TeamViewer gibi sizi sistemden atmaz.
- **🔐 Güvenlik:** `config.json` üzerinden ayarlanabilir şifre koruması.
- **📋 Pano Senkronizasyonu (Clipboard):** Bir bilgisayarda kopyaladığınız metni diğerine anında (Ctrl+C / Ctrl+V) yapıştırın.
- **📁 Dosya Transferi:** Uzaktaki bilgisayara anında dosya gönderin (Masaüstüne kaydedilir).
- **🖥️ Tam Ekran Desteği:** Tek tuşla tam ekrana geçiş.
- **🌐 IP Bağımsızlığı:** Tailscale desteği ile modem ayarı (Port Forwarding) gerektirmeden dünyanın her yerinden bağlanın.

---

## 🚀 Hızlı Kurulum

### 1. Gereksinimler
Bilgisayarınızda Python yüklü olmalıdır. Ardından terminalde şu komutu çalıştırarak gerekli kütüphaneleri yükleyin:
```bash
pip install -r requirements.txt
```

### 2. Dosyaları EXE Yapma (Opsiyonel)
Python yüklü olmayan bilgisayarlarda çalıştırmak için projeyi EXE haline getirebilirsiniz:
```bash
# Host (Ofis PC) için
python -m PyInstaller host.py --onefile --noconsole

# Client (Ev PC) için
python -m PyInstaller client.py --onefile
```

---

## 🛠️ Kullanım Rehberi

### Adım 1: Tailscale Kurulumu (Önerilen)
Bilgisayarlar farklı ağlardaysa (ev-ofis gibi), en güvenli yol Tailscale kullanmaktır:
1. Her iki bilgisayara [Tailscale](https://tailscale.com/) kurun ve aynı hesapla giriş yapın.
2. Tailscale size `100.x.x.x` şeklinde sabit ve özel bir IP adresi verecektir.

### Adım 2: Ofis Bilgisayarını Hazırlama (Host)
1. `host.exe` (veya `host.py`) dosyasını çalıştırın.
2. Program ilk açıldığında aynı klasörde bir `config.json` dosyası oluşturacaktır. 
3. **Şifreyi Değiştirme:** `config.json` dosyasını açıp `"password": "yeni_sifreniz"` şeklinde düzenleyebilirsiniz.
4. Programı çalıştırdığınızda ekranda görünen **Tailscale IP** adresini not alın.

### Adım 3: Kendi Bilgisayarınızdan Bağlanma (Client)
1. `client.exe` (veya `client.py`) dosyasını çalıştırın.
2. Ofis bilgisayarının IP adresini ve belirlediğiniz şifreyi girin.
3. Bağlantı kuruldu!

---

## 🎮 Kontrol Tuşları

| Tuş | İşlev |
| :--- | :--- |
| **ENTER** | Tam Ekran moduna geçer / çıkar. |
| **F** | Dosya gönderim penceresini açar. |
| **ESC** | Bağlantıyı güvenli bir şekilde kapatır. |
| **Ctrl+C / Ctrl+V** | Pano paylaşımı otomatiktir, metinleri anında taşıyabilirsiniz. |

---

## 📦 Proje Yapısı

- `host.py`: Uzaktaki makinede çalışır. Ekranı yayınlar ve komutları uygular.
- `client.py`: Bağlanmak için kullanılır. Görüntüyü alır, klavye/fareyi iletir.
- `config.json`: Host tarafındaki şifre ayarını tutar.
- `requirements.txt`: Gerekli Python kütüphaneleri.

---

## 👨‍💻 Geliştirici Notu
Bu proje, ticari uygulamaların getirdiği sınırlamaları ortadan kaldırmak amacıyla hobi olarak geliştirilmiştir. Güvenliğiniz için kendi şifrenizi belirlemeyi ve Tailscale gibi güvenli bir VPN katmanı kullanmayı unutmayın.

---
*Keyifli kullanımlar!*
