from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from library import Library, Book, BookAPIService

# FastAPI uygulaması
app = FastAPI(
    title="Kütüphane Yönetim Sistemi API",
    description="Kitap ekleme, silme, listeleme ve arama işlemleri için RESTful API",
    version="1.0.0"
)

# Global kütüphane instance
library = Library("api_books.json")

# Pydantic modelleri
class BookResponse(BaseModel):
    """Kitap response modeli"""
    isbn: str
    title: str
    author: str
    year: int
    
    class Config:
        from_attributes = True

class ISBNRequest(BaseModel):
    """ISBN request modeli"""
    isbn: str = Field(..., description="13 haneli ISBN numarası", example="9780140449136")

class BookCreateRequest(BaseModel):
    """Manuel kitap oluşturma request modeli"""
    title: str = Field(..., description="Kitap başlığı", example="1984")
    author: str = Field(..., description="Yazar adı", example="George Orwell")
    year: int = Field(..., description="Yayın yılı", example=1949)
    isbn: Optional[str] = Field(None, description="ISBN numarası (opsiyonel)")

class SuccessResponse(BaseModel):
    """Başarı response modeli"""
    message: str
    data: Optional[dict] = None

class ErrorResponse(BaseModel):
    """Hata response modeli"""
    error: str
    detail: Optional[str] = None

# API Endpoints

@app.get("/", summary="Ana sayfa")
async def root():
    """API bilgi sayfası"""
    return {
        "message": "Kütüphane Yönetim Sistemi API",
        "version": "1.0.0",
        "documentation": "/docs",
        "endpoints": {
            "GET /books": "Tüm kitapları listele",
            "POST /books": "ISBN ile kitap ekle",
            "POST /books/manual": "Manuel kitap ekle",
            "DELETE /books/{isbn}": "Kitap sil",
            "GET /books/{isbn}": "ISBN ile kitap bul",
            "GET /books/search/title/{title}": "Başlığa göre kitap ara",
            "GET /books/search/author/{author}": "Yazara göre kitap ara"
        }
    }

@app.get("/books", response_model=List[BookResponse], summary="Tüm kitapları listele")
async def get_all_books():
    """
    Kütüphanedeki tüm kitapları listeler
    
    Returns:
        List[BookResponse]: Tüm kitapların listesi
    """
    books = []
    for book in library.books:
        books.append(BookResponse(
            isbn=book.isbn,
            title=book.title,
            author=book.author,
            year=book.year
        ))
    return books

@app.post("/books", response_model=SuccessResponse, summary="ISBN ile kitap ekle")
async def add_book_by_isbn(request: ISBNRequest):
    """
    Open Library API'sinden ISBN ile kitap bilgilerini çekerek kütüphaneye ekler
    
    Args:
        request (ISBNRequest): ISBN numarası içeren request
        
    Returns:
        SuccessResponse: Başarı mesajı ve eklenen kitap bilgisi
        
    Raises:
        HTTPException: Kitap bulunamazsa veya zaten mevcutsa 400 hatası
    """
    try:
        # Önce kitabın zaten mevcut olup olmadığını kontrol et
        existing_book = library.find_book_by_isbn(request.isbn)
        if existing_book:
                raise HTTPException(
                status_code=400, 
                detail=f"Bu ISBN ({request.isbn}) zaten mevcut!"
            )
        
        # API'den kitap bilgilerini çek
        book_data = await BookAPIService.fetch_book_by_isbn(request.isbn)
        
        if book_data is None:
            raise HTTPException(
                status_code=404,
                detail=f"ISBN {request.isbn} ile kitap bulunamadı"
            )
        
        # Kitap objesi oluştur ve ekle
        book = Book(
            title=book_data['title'],
            author=book_data['author'],
            year=book_data['year'],
            isbn=book_data['isbn']
        )
        
        library.books.append(book)
        library.save_to_file()
        
        return SuccessResponse(
            message="Kitap başarıyla eklendi",
            data={
                "isbn": book.isbn,
                "title": book.title,
                "author": book.author,
                "year": book.year
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Kitap ekleme hatası: {str(e)}")

@app.post("/books/manual", response_model=SuccessResponse, summary="Manuel kitap ekle")
async def add_book_manual(request: BookCreateRequest):
    """
    Kitap bilgilerini manuel olarak girerek kütüphaneye ekler
    
    Args:
        request (BookCreateRequest): Kitap bilgileri
        
    Returns:
        SuccessResponse: Başarı mesajı ve eklenen kitap bilgisi
        
    Raises:
        HTTPException: Kitap zaten mevcutsa 400 hatası
    """
    try:
        book = Book(
            title=request.title,
            author=request.author,
            year=request.year,
            isbn=request.isbn
        )
        
        # ISBN kontrolü
        if library.find_book_by_isbn(book.isbn):
            raise HTTPException(
                status_code=400,
                detail=f"Bu ISBN ({book.isbn}) zaten mevcut!"
            )
        
        library.books.append(book)
        library.save_to_file()
        
        return SuccessResponse(
            message="Kitap başarıyla eklendi",
            data={
                "isbn": book.isbn,
                "title": book.title,
                "author": book.author,
                "year": book.year
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Kitap ekleme hatası: {str(e)}")

@app.delete("/books/{isbn}", response_model=SuccessResponse, summary="Kitap sil")
async def delete_book(isbn: str):
    """
    ISBN numarasıyla kitap siler
    
    Args:
        isbn (str): Silinecek kitabın ISBN numarası
        
    Returns:
        SuccessResponse: Başarı mesajı
        
    Raises:
        HTTPException: Kitap bulunamazsa 404 hatası
    """
    book = library.find_book_by_isbn(isbn)
    
    if not book:
        raise HTTPException(
            status_code=404,
            detail=f"ISBN {isbn} ile kitap bulunamadı"
        )
    
    library.books.remove(book)
    library.save_to_file()
    
    return SuccessResponse(
        message=f"Kitap başarıyla silindi: {book.title}",
        data={
            "isbn": book.isbn,
            "title": book.title
        }
    )

@app.get("/books/{isbn}", response_model=BookResponse, summary="ISBN ile kitap bul")
async def get_book_by_isbn(isbn: str):
    """
    ISBN numarasıyla kitap bulur
    
    Args:
        isbn (str): Aranacak kitabın ISBN numarası
        
    Returns:
        BookResponse: Bulunan kitap bilgileri
        
    Raises:
        HTTPException: Kitap bulunamazsa 404 hatası
    """
    book = library.find_book_by_isbn(isbn)
    
    if not book:
        raise HTTPException(
            status_code=404,
            detail=f"ISBN {isbn} ile kitap bulunamadı"
        )
    
    return BookResponse(
        isbn=book.isbn,
        title=book.title,
        author=book.author,
        year=book.year
    )

@app.get("/books/search/title/{title}", response_model=List[BookResponse], summary="Başlığa göre kitap ara")
async def search_books_by_title(title: str):
    """
    Başlığa göre kitap arar (kısmi eşleşme destekler)
    
    Args:
        title (str): Aranacak kitap başlığı
        
    Returns:
        List[BookResponse]: Bulunan kitapların listesi
    """
    found_books = library.find_book_by_title(title)
    
    result = []
    for book in found_books:
        result.append(BookResponse(
            isbn=book.isbn,
            title=book.title,
            author=book.author,
            year=book.year
        ))
    
    return result

@app.get("/books/search/author/{author}", response_model=List[BookResponse], summary="Yazara göre kitap ara")
async def search_books_by_author(author: str):
    """
    Yazara göre kitap arar (kısmi eşleşme destekler)
    
    Args:
        author (str): Aranacak yazar adı
        
    Returns:
        List[BookResponse]: Bulunan kitapların listesi
    """
    found_books = library.find_book_by_author(author)
    
    result = []
    for book in found_books:
        result.append(BookResponse(
            isbn=book.isbn,
            title=book.title,
            author=book.author,
            year=book.year
        ))
    
    return result

@app.get("/stats", summary="Kütüphane istatistikleri")
async def get_library_stats():
    """
    Kütüphane istatistiklerini döndürür
    
    Returns:
        dict: İstatistik bilgileri
    """
    total_books = library.get_book_count()
    
    if total_books == 0:
        return {
            "total_books": 0,
            "message": "Kütüphanede hiç kitap yok"
        }
    
    # İstatistikleri hesapla
    authors = {}
    years = {}
    
    for book in library.books:
        # Yazar istatistikleri
        if book.author in authors:
            authors[book.author] += 1
        else:
            authors[book.author] = 1
        
        # Yıl istatistikleri
        if book.year in years:
            years[book.year] += 1
        else:
            years[book.year] = 1
    
    # En çok kitabı olan yazar
    top_author = max(authors, key=authors.get) if authors else None
    
    return {
        "total_books": total_books,
        "total_authors": len(authors),
        "oldest_book_year": min(years.keys()) if years else None,
        "newest_book_year": max(years.keys()) if years else None,
        "top_author": {
            "name": top_author,
            "book_count": authors[top_author] if top_author else 0
        } if top_author else None,
        "books_by_year": dict(sorted(years.items())),
        "books_by_author": dict(sorted(authors.items()))
    }

@app.delete("/books", response_model=SuccessResponse, summary="Tüm kitapları sil")
async def clear_all_books():
    """
    Kütüphanedeki tüm kitapları siler
    
    Returns:
        SuccessResponse: Başarı mesajı
    """
    book_count = library.get_book_count()
    library.clear_all_books()
    
    return SuccessResponse(
        message=f"Tüm kitaplar silindi ({book_count} kitap)",
        data={"deleted_count": book_count}
    )

# Hata handler'ları
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {"error": "Kaynak bulunamadı", "detail": str(exc.detail)}

@app.exception_handler(400)
async def bad_request_handler(request, exc):
    return {"error": "Geçersiz istek", "detail": str(exc.detail)}

@app.exception_handler(500)
async def internal_server_error_handler(request, exc):
    return {"error": "Sunucu hatası", "detail": str(exc.detail)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)