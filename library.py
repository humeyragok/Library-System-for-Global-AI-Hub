import random
import json
import os
import httpx
from typing import Optional, Dict, Any, List


class Book:
    def __init__(self, title: str, author: str, year: int, isbn: str = None):
        self.title = title
        self.author = author
        self.year = year
        self.isbn = isbn if isbn else self.generate_isbn()
    
    def generate_isbn(self):
        """13 haneli benzersiz ISBN numarası üretir"""
        return str(random.randint(1000000000000, 9999999999999))
    
    def __str__(self):
        return f"ISBN: {self.isbn} | {self.title} by {self.author} ({self.year})"
    
    def __eq__(self, other):
        """İki kitabın ISBN'leri aynıysa eşit kabul eder"""
        if isinstance(other, Book):
            return self.isbn == other.isbn
        return False
    
    def to_dict(self):
        """Book objesini dictionary'e çevirir"""
        return {
            'isbn': self.isbn,
            'title': self.title,
            'author': self.author,
            'year': self.year
        }
    
    @classmethod
    def from_dict(cls, data):
        """Dictionary'den Book objesi oluşturur"""
        return cls(
            title=data['title'],
            author=data['author'],
            year=data['year'],
            isbn=data['isbn']
        )


class BookAPIService:
    """Open Library API ile kitap bilgilerini çekme servisi"""
    
    @staticmethod
    async def fetch_book_by_isbn(isbn: str) -> Optional[Dict[str, Any]]:
        """
        Open Library API'sinden ISBN ile kitap bilgilerini çeker
        
        Args:
            isbn: Kitap ISBN numarası
            
        Returns:
            Kitap bilgileri dictionary'si veya None (bulunamazsa)
        """
        url = f"https://openlibrary.org/isbn/{isbn}.json"
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
                
                if response.status_code == 200:
                    data = response.json()
                    return BookAPIService._parse_book_data(data, isbn)
                elif response.status_code == 404:
                    return None
                else:
                    print(f"API hatası: HTTP {response.status_code}")
                    return None
                    
        except httpx.TimeoutException:
            print("Zaman aşımı hatası: API yanıt vermiyor")
            return None
        except httpx.RequestError as e:
            print(f"Bağlantı hatası: {e}")
            return None
        except Exception as e:
            print(f"Beklenmeyen hata: {e}")
            return None
    
    @staticmethod
    def _parse_book_data(data: Dict[str, Any], isbn: str) -> Dict[str, Any]:
        """
        Open Library API verilerini parse eder
        
        Args:
            data: API'den gelen ham veri
            isbn: Kitap ISBN'i
            
        Returns:
            Parse edilmiş kitap bilgileri
        """
        title = data.get('title', 'Bilinmeyen Başlık')
        
        # Yazarları parse et
        authors = []
        if 'authors' in data:
            for author in data['authors']:
                if isinstance(author, dict) and 'key' in author:
                    # Yazar anahtarından isim çıkar (örn: /authors/OL23919A -> OL23919A)
                    author_key = author['key'].split('/')[-1]
                    authors.append(author_key)
        
        # Eğer yazar bulunamazsa varsayılan değer
        author = ', '.join(authors) if authors else 'Bilinmeyen Yazar'
        
        # Yayın yılını parse et
        year = None
        if 'publish_date' in data:
            publish_date = data['publish_date']
            # Yılı string'den çıkarmaya çalış
            import re
            year_match = re.search(r'\d{4}', str(publish_date))
            if year_match:
                year = int(year_match.group())
        
        if not year:
            year = 2000  # Varsayılan yıl
        
        return {
            'title': title,
            'author': author,
            'year': year,
            'isbn': isbn
        }
    
    @staticmethod
    def fetch_book_by_isbn_sync(isbn: str) -> Optional[Dict[str, Any]]:
        """
        Senkron wrapper - async fonksiyonu senkron şekilde çağırır
        Terminal uygulaması için kullanılır
        """
        import asyncio
        
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # Eğer zaten bir event loop çalışıyorsa, thread pool kullan
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, BookAPIService.fetch_book_by_isbn(isbn))
                    return future.result(timeout=15)
            else:
                return loop.run_until_complete(BookAPIService.fetch_book_by_isbn(isbn))
        except Exception:
            # Yeni event loop oluştur
            return asyncio.run(BookAPIService.fetch_book_by_isbn(isbn))


class Library:
    def __init__(self, filename="books.json"):
        self.books = []
        self.filename = filename
        self.load_from_file()
    
    def add_book(self, book):
        """Kitap ekler - ISBN kontrolü yapar"""
        if self.find_book_by_isbn(book.isbn):
            raise ValueError(f"Bu ISBN ({book.isbn}) zaten mevcut!")
        self.books.append(book)
        self.save_to_file()
        return f"Kitap başarıyla eklendi. ISBN: {book.isbn}"
    
    async def add_book_by_isbn(self, isbn: str) -> str:
        """
        ISBN ile kitap ekler - Open Library API'sinden bilgileri çeker
        
        Args:
            isbn: Kitap ISBN numarası
            
        Returns:
            Başarı/hata mesajı
        """
        # Önce kitabın zaten mevcut olup olmadığını kontrol et
        if self.find_book_by_isbn(isbn):
            return f"Bu ISBN ({isbn}) zaten mevcut!"
        
        # API'den kitap bilgilerini çek
        book_data = await BookAPIService.fetch_book_by_isbn(isbn)
        
        if book_data is None:
            return f"ISBN {isbn} ile kitap bulunamadı veya API'ye erişim sağlanamadı."
        
        try:
            # Kitap objesi oluştur ve ekle
            book = Book(
                title=book_data['title'],
                author=book_data['author'],
                year=book_data['year'],
                isbn=book_data['isbn']
            )
            
            self.books.append(book)
            self.save_to_file()
            return f"Kitap başarıyla eklendi: {book.title} - {book.author} ({book.year})"
            
        except Exception as e:
            return f"Kitap ekleme hatası: {e}"
    
    def add_book_by_isbn_sync(self, isbn: str) -> str:
        """
        Senkron wrapper - terminal uygulaması için
        """
        import asyncio
        
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # Eğer zaten bir event loop çalışıyorsa, thread pool kullan
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, self.add_book_by_isbn(isbn))
                    return future.result(timeout=15)
            else:
                return loop.run_until_complete(self.add_book_by_isbn(isbn))
        except Exception:
            # Yeni event loop oluştur
            return asyncio.run(self.add_book_by_isbn(isbn))
    
    def remove_book_by_isbn(self, isbn):
        """ISBN'e göre kitap siler"""
        book = self.find_book_by_isbn(isbn)
        if book:
            self.books.remove(book)
            self.save_to_file()
            return f"Kitap silindi: {book.title}"
        return "Kitap bulunamadı!"
    
    def remove_book(self, book):
        """Book objesi ile kitap siler"""
        if book in self.books:
            self.books.remove(book)
            self.save_to_file()
            return f"Kitap silindi: {book.title}"
        return "Kitap bulunamadı!"
    
    def list_books(self):
        """Tüm kitapları listeler"""
        if not self.books:
            return ["Kütüphanede hiç kitap yok."]
        return [str(book) for book in self.books]
    
    def find_book_by_isbn(self, isbn):
        """ISBN'e göre kitap bulur"""
        for book in self.books:
            if book.isbn == isbn:
                return book
        return None
    
    def find_book_by_title(self, title):
        """Başlığa göre kitap bulur (kısmi eşleşme destekler)"""
        found_books = []
        for book in self.books:
            if title.lower() in book.title.lower():
                found_books.append(book)
        return found_books
    
    def find_book_by_author(self, author):
        """Yazara göre kitap bulur (kısmi eşleşme destekler)"""
        found_books = []
        for book in self.books:
            if author.lower() in book.author.lower():
                found_books.append(book)
        return found_books
    
    def update_book_by_isbn(self, isbn, title=None, author=None, year=None):
        """ISBN'e göre kitap bilgilerini günceller"""
        book = self.find_book_by_isbn(isbn)
        if not book:
            return "Kitap bulunamadı!"
        
        if title:
            book.title = title
        if author:
            book.author = author
        if year:
            book.year = year
        
        self.save_to_file()
        return f"Kitap güncellendi: {book.title}"
    
    def get_book_count(self):
        """Toplam kitap sayısını döndürür"""
        return len(self.books)
    
    def save_to_file(self):
        """Kitapları JSON dosyasına kaydeder"""
        try:
            books_data = [book.to_dict() for book in self.books]
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(books_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Dosya kaydetme hatası: {e}")
    
    def load_from_file(self):
        """JSON dosyasından kitapları yükler"""
        if not os.path.exists(self.filename):
            return
        
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                books_data = json.load(f)
            
            self.books = []
            for book_data in books_data:
                try:
                    book = Book.from_dict(book_data)
                    self.books.append(book)
                except KeyError as e:
                    print(f"Geçersiz kitap verisi atlandı: {e}")
                    
        except json.JSONDecodeError:
            print("Dosya formatı geçersiz, yeni bir dosya oluşturulacak.")
        except Exception as e:
            print(f"Dosya yükleme hatası: {e}")  # DÜZELTME: f-string eklendi
    
    def clear_all_books(self):
        """Tüm kitapları siler"""
        self.books = []
        self.save_to_file()
        return "Tüm kitaplar silindi."