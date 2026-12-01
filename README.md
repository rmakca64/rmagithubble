# rmagithubble

GitHub kodu bilmeden GitHub'a proje yükleme, silme, indirme, arama uygulaması

# 🚀 RMA GitHub Publisher & Repository Manager (v4.2)

[🇹🇷 Türkçe](#-türkçe) | [🇬🇧 English](#-english)

---

## 🇹🇷 Türkçe

**RMA GitHub Publisher**, terminal veya karmaşık Git komutlarıyla (`git add`, `commit`, `push`, `tag` vb.) uğraşmadan projelerinizi görsel bir arayüz üzerinden GitHub'a yüklemenizi, sürüm (Release) paketleri oluşturmanızı ve mevcut depolarınızı yönetmenizi sağlayan masaüstü uygulamasıdır.

### ✨ Öne Çıkan Özellikler

* **📁 Tam Klasör ve Alt Klasör Desteği:** Seçtiğiniz ana proje klasörünü ve içindeki tüm alt klasörleri (`css`, `js`, `img`, `includes` vb.) Git Trees API kullanarak tek seferde, eksiksiz şekilde GitHub'a yükler.
* **☑️ Akıllı Dosya Filtreleme:** `.git` gibi sistem klasörlerini otomatik gizler; listedeki herhangi bir dosyaya çift tıklayarak yüklenip yüklenmeyeceğini tek tıkla belirleyebilirsiniz.
* **🏷️ Tek Tıkla Sürüm (Release) & Otomatik ZIP/EXE Paketleme:** Sürüm etiketini (`v1.0.0`, `v1.0.1` vb.) girip seçili tüm dosyaları otomatik `.zip` arşivi olarak veya bilgisayarınızdaki hazır `.exe` kurulum dosyasını sürüm içine indirilebilir paket (Asset) olarak ekleyebilirsiniz.
* **📝 Otomatik `README.md` Oluşturucu:** Proje açıklamanızdan ve sürüm notlarınızdan yola çıkarak depo ana sayfası için düzenli bir `README.md` dosyasını otomatik üretir.
* **🗂️ Paylaşımlarım, Dosya Önizleme & Silme Yöneticisi:**
  * GitHub hesabınızdaki tüm projeleri (Açık/Gizli) ve sürümleri listeler.
  * Depo içindeki dosya ve alt klasörleri görüntüler; dosyaya **çift tıklayarak** satır numaralı uygulama içi kod penceresinde önizleme yapmanızı sağlar.
  * İstenmeyen tek bir dosyayı, bir alt klasörün tamamını, eski bir sürümü veya tüm projeyi kalıcı olarak silebilirsiniz.
* **🔍 GitHub Global Arama & ZIP İndirme:** GitHub genelinde anahtar kelimeyle proje arayabilir, yıldız sayısına göre sıralayabilir ve beğendiğiniz açık kaynak projeleri tek tıkla bilgisayarınıza `.zip` olarak indirebilirsiniz.
* **🔒 Güvenli Token Saklama:** GitHub Personal Access Token (PAT) anahtarınız proje klasöründe değil, doğrudan işletim sisteminin kullanıcı dizininde (`~/.rma_github_publisher/`) izole olarak saklanır; projelerinizi paylaşırken anahtarınız asla dışarı sızmaz.

### 🛠️ Kurulum ve Çalıştırma

1. Bilgisayarınızda **Python 3.8+** kurulu olduğundan emin olun.
2. Gerekli tek harici kütüphaneyi yükleyin:
   ```bash
   pip install requests

## Son Sürüm: `v1.0.0`
• İlk kararlı sürüm yayınlandı.
• Tüm proje dosyaları ve alt klasörler eklendi.

Uygulamadan Görüntüler.
<img width="1920" height="1140" alt="image" src="https://github.com/user-attachments/assets/41d41f16-9cd0-4818-8391-fd55bbf6e8e3" />

<img width="1920" height="1140" alt="image" src="https://github.com/user-attachments/assets/34d43f0c-9454-4424-ac11-2fcd5857c42a" />

<img width="1920" height="1140" alt="image" src="https://github.com/user-attachments/assets/37716eb4-5d85-46df-ad18-85fa9f6ba873" />

<img width="1177" height="890" alt="image" src="https://github.com/user-attachments/assets/7450cdf6-c925-4fcd-9943-330b6dc39cc5" />



---
*Geliştirici: RMA Soft | [www.rmasoft.com](https://www.rmasoft.com)*
