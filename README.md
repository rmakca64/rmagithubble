# rmagithubble

Published with RMA GitHub Publisher.

## Latest Release: `v5.5.0`
# 🚀 RMA GitHub Publisher & Repository Manager (v5.5)

[🇹🇷 Türkçe](#-türkçe) | [🇬🇧 English](#-english) | [🇩🇪 Deutsch](#-deutsch)

---

## 🇹🇷 Türkçe

**RMA GitHub Publisher**, karmaşık Git terminal komutlarıyla (`git add`, `commit`, `push`, `tag` vb.) uğraşmadan projelerinizi görsel bir masaüstü arayüzü üzerinden GitHub'a yüklemenizi, sürüm (Release) paketleri oluşturmanızı, depo içeriklerini yönetmenizi ve GitHub genelinde arama yapmanızı sağlayan çok dilli yönetim aracıdır.

### 🆕 v5.5 Sürüm Güncelleme Notları (Neler Yeni?)
* **🌍 Çoklu Dil Desteği (TR / EN / DE):** Arayüz, uyarı pencereleri ve işlem günlükleri tek tıkla **Türkçe**, **İngilizce** ve **Almanca** arasında anında geçiş yapar.
* **⚡ Akıllı Diff & Tam Eşitleme (Mirror Sync):** Yerel dosyalarınızın Git `SHA-1` özetlerini GitHub'daki uzak dosyalarla karşılaştırarak **Yeni**, **Değişti** ve **Güncel** durumlarını gösterir; yalnızca değişen dosyaları seçip yüklemenize olanak tanır. İsteğe bağlı Tam Eşitleme ile bilgisayarda sildiğiniz dosyaları GitHub'dan da otomatik kaldırır.
* **💾 Çoklu Proje Profilleri:** Farklı projelerinizin klasör yollarını, hedef depo adlarını, lisans ve şablon ayarlarını profil olarak kaydedip tek tıkla geçiş yapabilirsiniz.
* **📜 Otomatik Lisans (`LICENSE`) ve `.gitignore` Oluşturucu:** `PHP / Web`, `Python`, `Node.js / React` veya `Genel` şablonlarına göre gereksiz dosyaları otomatik filtreler ve depoya **MIT**, **Apache-2.0** veya **GPL-3.0** lisans dosyası ekler.
* **📦 Çoklu Sürüm Dosyası (Release Asset) Yönetimi:** Sürüm yayınlarken otomatik `.zip` paketine ek olarak birden fazla `.exe`, `.zip` veya `.pdf` dosyası ekleyebilir; mevcut sürümlere sonradan yeni dosya yükleyip silebilirsiniz.
* **📊 GitHub Trafik & İndirme İstatistikleri:** Seçili projenizin son 14 günlük görüntülenme, tekil ziyaretçi ve klonlama sayılarını, ayrıca her bir sürüm dosyasının toplam indirme adedini canlı gösterir.
* **🍴 Tek Tıkla Çatallama (Fork) & Global Arama:** GitHub genelinde açık kaynak projeleri arayabilir, tek tıkla kendi hesabınıza çatallayabilir (Fork) veya doğrudan `.zip` arşivi olarak indirebilirsiniz.

### ✨ Temel Özellikler
* **📁 Tam Klasör ve Alt Klasör Desteği:** Tüm alt klasör hiyerarşisini Git Trees API ile tek seferde eksiksiz aktarır.
* **👁️ Uygulama İçi Dosya Önizleme & Silme:** Depo içindeki dosyalara çift tıklayarak içeriğini görüntüleyebilir; tek bir dosyayı, bir alt klasörün tamamını veya tüm depoyu kalıcı olarak silebilirsiniz.
* **🔒 Güvenli Token Saklama:** Personal Access Token anahtarınız proje klasöründe değil, işletim sisteminin kullanıcı dizininde (`~/.rma_github_publisher/`) izole olarak saklanır.

### 🛠️ Kurulum ve Çalıştırma
```bash
pip install requests
python rma_github_publisher.py

---
*Published via RMA GitHub Publisher | [www.rmasoft.com](https://www.rmasoft.com)*
