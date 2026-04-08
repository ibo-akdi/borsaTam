# BIST Algoritmik Trading Platformu KULLANIM KILAVUZU

Bu proje, Borsa İstanbul (BIST) hisselerini analiz eden, portföy optimizasyonu yapan ve backtesting sunan kapsamlı bir algoritmik al-sat sistemidir. Proje **Backend (FastAPI tabanlı Python)** ve **Frontend (React/Vite tabanlı Node.js)** olarak iki hizmetten (servis) oluşmaktadır.

Sistemi sağlıklı kullanabilmek için iki servisi aynı anda çalıştırmanız gerekmektedir.

---

## 🛠️ Ön Gereksinimler

Sistemi çalıştırmadan önce bilgisayarınızda aşağıdakilerin kurulu olduğundan emin olun:
- **Python (3.9 veya üstü)**: Backend sunucusu için. (Kurulu değilse [python.org](https://www.python.org/downloads/)'dan indirebilirsiniz)
- **Node.js (16.x veya üstü)**: Frontend arayüzü için. (Kurulu değilse [nodejs.org](https://nodejs.org/)'dan indirebilirsiniz)

---

## 🚀 1. Adım: Backend'i Başlatmak (Python)

Tüm verilerin çekildiği, algoritmaların, makine öğrenmesi modellerinin ve hesaplamaların yapıldığı arka plan sistemidir.

1. Terminal'i (veya Komut İstemcisi / CMD) açın.
2. Projenin bulunduğu ana klasöre gidin ve `backend` klasörüne girin:
   ```bash
   cd c:\Users\acer\OneDrive\Masaüstü\sistem\backend
   ```
3. *(Eğer ilk defa kuruyorsanız)* Gerekli kütüphaneleri indirin:
   ```bash
   pip install -r requirements.txt
   ```
4. Sunucuyu başlatın:
   ```bash
   python main.py
   ```
   *Not: Eğer yukarıdaki kod hata verirse alternatif olarak `uvicorn main:app --reload` komutunu da kullanabilirsiniz.*

✅ **Başarılı olursa:** Terminalde `Application startup complete` ve `Uvicorn running on http://127.0.0.1:8000` yazılarını göreceksiniz. Bu pencereyi kapatmayın, simge durumunda küçültün.

*(İpucu: Backend API dokümantasyonuna tarayıcınızdan `http://localhost:8000/docs` adresinden erişebilirsiniz.)*

---

## 💻 2. Adım: Frontend'i Başlatmak (Arayüz)

Grafikleri göreceğiniz ve sistemi kullanacağınız görsel web arayüzüdür.

1. **YENİ bir terminal (veya sekme)** açın (Backend'in çalıştığı terminali KESİNLİKLE kapatmayın).
2. Projenin bulunduğu ana klasöre gidin ve `frontend` klasörüne girin:
   ```bash
   cd c:\Users\acer\OneDrive\Masaüstü\sistem\frontend
   ```
3. *(Eğer ilk defa kuruyorsanız)* Gerekli UI paketlerini indirin:
   ```bash
   npm install
   ```
4. Arayüz sunucusunu başlatın:
   ```bash
   npm run dev
   ```

✅ **Başarılı olursa:** Terminalde `Local: http://localhost:5173/` gibi bir internet adresi belirecektir. Tarayıcınızı açıp `http://localhost:5173` yazarak platforma girebilirsiniz.

---

## 📖 Özelliklere Hızlı Bakış

Tarayıcınız üzerinden platformu açtığınızda soldaki menüleri kullanarak sistemde dolaşabilirsiniz:

*   **Piyasa Özeti (Dashboard):** Güncel BIST piyasalarını, top kazandıran/kaybettirenleri ve en güncel AI sinyallerini özetler.
*   **Hisse Analizi:** Seçtiğiniz bir hisseyi (Örn: THYAO) detaylı inceleyebilirsiniz. TradingView grafikleri ile indikatörlere bakabilir, temel analiz oranlarını (F/K, PD/DD vs.) okuyabilir veya yapay zekanın (XGBoost) hisse hakkındaki tahminini öğrenebilirsiniz.
*   **Sinyal Paneli:** Tüm hisseler üzerinde sistem analiz yapar. Hangi hissenin alıma ne kadar uygun olduğunu `Al/Sat/Tut` formatında 100 üzerinden bir skorla liste halinde verir.
*   **Portföy Yönetimi:** Al-sat işlemlerini sisteme işleyerek güncel varlıklarınızı (P&L ve Yüzdelik Oranlar) görüntüleyebilirsiniz. "Optimizasyon" sekmesini kullanarak sistem size en iyi Sharpe (Risk/Kazanç) veya en düşük dalgalanma (Min Variance) oranlarına sahip portföy dağılım ağırlıklarını önerecektir.
*   **Backtesting (Geçmiş Test Motoru):** Hazır stratejileri (RSI, Breakout, Trend vs.) seçtiğiniz hisse üzerinde örneğin son 2 yıl boyunca denersiniz. "Sistemin dediklerine uysaydım ne kadar kâr/zarar ederdim, riskim neydi?" sorusunun istatistiksel yanıtını ve grafiğini döker. Walk-Forward butonu size sistemin uzun ömürlü olup olmadığını parça parça test ederek ispatlar.
*   **Alarm Sistemi (Alerts):** Belirlediğiniz hisse için (örn: Fiyat 300'ü geçince, RSI 30'un altına inince) alarmlar kurarsınız. Sistem piyasayı sizin için tarayıp anında uyarır.

---

### Sık Karşılaşılan Sorunlar

**"API'ye bağlanılamıyor" - "Veriler Gelmiyor Yükleniyor'da Kalıyor":**
Bunun sebebi büyük ihtimalle "1. Adım" olan Backend'in kapalı olması veya düzgün başlatılmamış olmasıdır. Lütfen Python (Backend) terminalinin çalıştığından emin olun. 

**"Terminalde 'pip' is not recognized / tanımlanamadı hatası alyorum"** 
Özellikle Windows'ta Python kurulurken "Add to Path" (Yol olarak ekle) seçeneğinin unutulmasından kaynaklanır. Python'u baştan kurarak alt kısımdaki "add to path" tikini onaylayınız.
