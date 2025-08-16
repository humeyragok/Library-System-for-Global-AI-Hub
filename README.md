# Kütüphane Yönetim Sistemi

## Özellikler

###  Aşama 1: Temel CRUD İşlemleri
-  Book ve Library sınıfları
-  JSON dosyası ile veri saklama
-  Terminal tabanlı kullanıcı arayüzü
-  Kitap ekleme, silme, arama, güncelleme
-  ISBN ile benzersiz kitap yönetimi

###  Aşama 2: API Entegrasyonu
-  Open Library API entegrasyonu
-  ISBN ile otomatik kitap bilgisi çekme
-  HTTP istekleri (httpx kütüphanesi)
-  Async/sync API çağrıları
-  Hata yönetimi ve timeout kontrolü

###  Aşama 3: FastAPI Web Servisi
-  RESTful API endpoints
-  Otomatik API dokümantasyonu
-  Pydantic veri modelleri
-  HTTP status kodları
-  İnteraktif API arayüzü (/docs)

## Kurulum

### 1. Repoyu Klonlayın
```bash
git clone https://github.com/humeyragok/Library-System-for-Global-AI-Hub.git
```

### 2. Bağımlılıkları Kurun
```bash
pip install -r requirements.txt
```

## Kullanım

### 📱 Terminal Uygulaması
```bash
python main.py
```

#### Menü Seçenekleri:
1. **Kitap Ekle (Manuel)** - Tüm bilgileri elle girme
2. **Kitap Ekle (ISBN ile API)** - Open Library'den otomatik çekme
3. **Kitap Sil** - ISBN ile kitap silme
4. **Tüm Kitapları Listele** - Kütüphane içeriğini görme
5. **ISBN'e Göre Kitap Bul** - Tek kitap arama
6. **Başlığa Göre Kitap Bul** - Başlık ile arama
7. **Yazara Göre Kitap Bul** - Yazar ile arama
8. **Kitap Bilgilerini Güncelle** - Mevcut kitap düzenleme
9. **Kütüphane İstatistikleri** - Özet bilgiler
10. **Tüm Kitapları Sil** - Kütüphaneyi temizleme

### 🌐 Web API
```bash
uvicorn api:app --reload
```
API http://127.0.0.1:8000 adresinde çalışacak.

**İnteraktif Dokümantasyon:** http://127.0.0.1:8000/docs

## API Endpoints

### 📚 Temel İşlemler

| Method | Endpoint | Açıklama | Body Örneği |
|--------|----------|----------|-------------|
| `GET` | `/` | API bilgi sayfası | - |
| `GET` | `/books` | Tüm kitapları listele | - |
| `POST` | `/books` | ISBN ile kitap ekle | `{"isbn": "9780451524935"}` |
| `POST` | `/books/manual` | Manuel kitap ekle | `{"title": "1984", "author": "George Orwell", "year": 1949}` |
| `DELETE` | `/books/{isbn}` | Kitap sil | - |

### 🔍 Arama İşlemleri

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| `GET` | `/books/{isbn}` | ISBN ile kitap bul |
| `GET` | `/books/search/title/{title}` | Başlığa göre ara |
| `GET` | `/books/search/author/{author}` | Yazara göre ara |

### 📊 İstatistikler

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| `GET` | `/stats` | Kütüphane istatistikleri |
| `DELETE` | `/books` | Tüm kitapları sil |

## Test Etme

### 🧪 Testleri Çalıştırma
```bash
# Tüm testler
pytest -v

# Kapsam raporu ile
pytest --cov=library --cov=api --cov-report=term-missing

# Sadece API testleri
pytest test_api_integration.py::TestFastAPIEndpoints -v

# Sadece Library testleri
pytest test_library.py::TestLibrary -v
```

### Test Kapsamı:
- Unit testler (Book, Library sınıfları)
- API entegrasyon testleri (Open Library)
- FastAPI endpoint testleri
- Mock testler (HTTP istekleri)
- Tam iş akışı testleri

## Proje Yapısı

```
library-management-system/
├── library.py              # Temel sınıflar ve API servisi
├── main.py                 # Terminal uygulaması
├── api.py                  # FastAPI web servisi
├── test_library.py         # Library sınıfı testleri
├── test_api_integration.py # API ve entegrasyon testleri
├── requirements.txt        # Python bağımlılıkları
├── README.md              # Bu dosya
├── books.json             # Terminal app veri dosyası
└── api_books.json         # Web API veri dosyası
```

## Kullanılan Teknolojiler

### Backend
- **Python 3.9+** - Ana programlama dili
- **httpx** - HTTP istemci kütüphanesi
- **asyncio** - Asenkron programlama
- **json** - Veri saklama formatı

### Web API
- **FastAPI** - Modern web framework
- **Pydantic** - Veri validasyonu ve serializasyon
- **Uvicorn** - ASGI sunucu

### Test Framework
- **pytest** - Test framework
- **pytest-cov** - Kod kapsama analizi
- **pytest-asyncio** - Async test desteği
