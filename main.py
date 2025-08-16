from library import Book, Library

def display_menu():
    """Ana menüyü gösterir"""
    print("\n" + "="*50)
    print("    KÜTÜPHANE YÖNETİM SİSTEMİ")
    print("="*50)
    print("1. Kitap Ekle (Manuel)")
    print("2. Kitap Ekle (ISBN ile API)")
    print("3. Kitap Sil (ISBN ile)")
    print("4. Tüm Kitapları Listele")
    print("5. ISBN'e Göre Kitap Bul")
    print("6. Başlığa Göre Kitap Bul")
    print("7. Yazara Göre Kitap Bul")
    print("8. Kitap Bilgilerini Güncelle")
    print("9. Kütüphane İstatistikleri")
    print("10. Tüm Kitapları Sil")
    print("0. Çıkış")
    print("="*50)

def add_book_manual_menu(library):
    """Manuel kitap ekleme menüsü"""
    print("\n--- MANUEL KİTAP EKLE ---")
    try:
        title = input("Kitap başlığı: ").strip()
        if not title:
            print("Kitap başlığı boş olamaz!")
            return
        
        author = input("Yazar adı: ").strip()
        if not author:
            print("Yazar adı boş olamaz!")
            return
        
        year_input = input("Yayın yılı: ").strip()
        try:
            year = int(year_input)
            if year < 0 or year > 2025:
                print("Geçerli bir yıl giriniz!")
                return
        except ValueError:
            print("Yıl sayı olmalıdır!")
            return
        
        isbn_input = input("ISBN (boş bırakırsanız otomatik oluşturulur): ").strip()
        isbn = isbn_input if isbn_input else None
        
        book = Book(title, author, year, isbn)
        result = library.add_book(book)
        print(f"✓ {result}")
        
    except ValueError as e:
        print(f"❌ Hata: {e}")
    except Exception as e:
        print(f"❌ Beklenmedik hata: {e}")

def add_book_api_menu(library):
    """API ile kitap ekleme menüsü"""
    print("\n--- ISBN İLE KİTAP EKLE (API) ---")
    print("Open Library API'sinden kitap bilgileri otomatik çekilecek.")
    
    isbn = input("ISBN numarası: ").strip()
    if not isbn:
        print("ISBN boş olamaz!")
        return
    
    print("🔍 Kitap bilgileri API'den çekiliyor...")
    
    try:
        result = library.add_book_by_isbn_sync(isbn)
        
        if "başarıyla eklendi" in result:
            print(f"✓ {result}")
        else:
            print(f"❌ {result}")
            
    except Exception as e:
        print(f"❌ API hatası: {e}")

def remove_book_menu(library):
    """Kitap silme menüsü"""
    print("\n--- KİTAP SİL ---")
    isbn = input("Silinecek kitabın ISBN'i: ").strip()
    if not isbn:
        print("ISBN boş olamaz!")
        return
    
    result = library.remove_book_by_isbn(isbn)
    if "silindi" in result:
        print(f"✓ {result}")
    else:
        print(f"❌ {result}")

def list_books_menu(library):
    """Kitapları listeleme menüsü"""
    print("\n--- TÜM KİTAPLAR ---")
    books = library.list_books()
    for i, book in enumerate(books, 1):
        print(f"{i}. {book}")
    print(f"\nToplam: {library.get_book_count()} kitap")

def find_by_isbn_menu(library):
    """ISBN'e göre arama menüsü"""
    print("\n--- ISBN'E GÖRE ARAMA ---")
    isbn = input("Aranacak ISBN: ").strip()
    if not isbn:
        print("ISBN boş olamaz!")
        return
    
    book = library.find_book_by_isbn(isbn)
    if book:
        print(f"✓ Bulunan kitap: {book}")
    else:
        print("❌ Kitap bulunamadı!")

def find_by_title_menu(library):
    """Başlığa göre arama menüsü"""
    print("\n--- BAŞLIĞA GÖRE ARAMA ---")
    title = input("Aranacak başlık (kısmi kelime de olabilir): ").strip()
    if not title:
        print("Başlık boş olamaz!")
        return
    
    books = library.find_book_by_title(title)
    if books:
        print(f"✓ {len(books)} kitap bulundu:")
        for i, book in enumerate(books, 1):
            print(f"{i}. {book}")
    else:
        print("❌ Kitap bulunamadı!")

def find_by_author_menu(library):
    """Yazara göre arama menüsü"""
    print("\n--- YAZARA GÖRE ARAMA ---")
    author = input("Aranacak yazar (kısmi isim de olabilir): ").strip()
    if not author:
        print("Yazar adı boş olamaz!")
        return
    
    books = library.find_book_by_author(author)
    if books:
        print(f"✓ {len(books)} kitap bulundu:")
        for i, book in enumerate(books, 1):
            print(f"{i}. {book}")
    else:
        print("❌ Kitap bulunamadı!")

def update_book_menu(library):
    """Kitap güncelleme menüsü"""
    print("\n--- KİTAP GÜNCELLE ---")
    isbn = input("Güncellenecek kitabın ISBN'i: ").strip()
    if not isbn:
        print("ISBN boş olamaz!")
        return
    
    book = library.find_book_by_isbn(isbn)
    if not book:
        print("❌ Kitap bulunamadı!")
        return
    
    print(f"Mevcut kitap: {book}")
    print("Güncellemek istediğiniz alanları doldurun (boş bırakırsanız değişmez):")
    
    new_title = input(f"Yeni başlık [{book.title}]: ").strip()
    new_author = input(f"Yeni yazar [{book.author}]: ").strip()
    new_year_input = input(f"Yeni yıl [{book.year}]: ").strip()
    
    new_year = None
    if new_year_input:
        try:
            new_year = int(new_year_input)
            if new_year < 0 or new_year > 2025:
                print("Geçerli bir yıl giriniz!")
                return
        except ValueError:
            print("Yıl sayı olmalıdır!")
            return
    
    result = library.update_book_by_isbn(
        isbn,
        title=new_title if new_title else None,
        author=new_author if new_author else None,
        year=new_year
    )
    
    if "güncellendi" in result:
        print(f"✓ {result}")
    else:
        print(f"❌ {result}")

def statistics_menu(library):
    """İstatistikler menüsü"""
    print("\n--- KÜTÜPHANE İSTATİSTİKLERİ ---")
    total_books = library.get_book_count()
    print(f"Toplam kitap sayısı: {total_books}")
    
    if total_books > 0:
        # Yazarlara göre istatistik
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
        
        print(f"Toplam yazar sayısı: {len(authors)}")
        print(f"En eski kitap: {min(years.keys())}")
        print(f"En yeni kitap: {max(years.keys())}")
        
        # En çok kitabı olan yazar
        top_author = max(authors, key=authors.get)
        print(f"En çok kitabı olan yazar: {top_author} ({authors[top_author]} kitap)")

def clear_all_menu(library):
    """Tüm kitapları silme menüsü"""
    print("\n--- TÜM KİTAPLARI SİL ---")
    if library.get_book_count() == 0:
        print("Zaten hiç kitap yok!")
        return
    
    print(f"⚠️  DİKKAT: {library.get_book_count()} kitap silinecek!")
    confirm = input("Emin misiniz? (EVET yazın): ").strip()
    
    if confirm == "EVET":
        result = library.clear_all_books()
        print(f"✓ {result}")
    else:
        print("İşlem iptal edildi.")

def main():
    """Ana program"""
    print("Kütüphane sistemi başlatılıyor...")
    library = Library("books.json")
    
    while True:
        try:
            display_menu()
            choice = input("\nSeçiminiz (0-10): ").strip()
            
            if choice == "1":
                add_book_manual_menu(library)
            elif choice == "2":
                add_book_api_menu(library)
            elif choice == "3":
                remove_book_menu(library)
            elif choice == "4":
                list_books_menu(library)
            elif choice == "5":
                find_by_isbn_menu(library)
            elif choice == "6":
                find_by_title_menu(library)
            elif choice == "7":
                find_by_author_menu(library)
            elif choice == "8":
                update_book_menu(library)
            elif choice == "9":
                statistics_menu(library)
            elif choice == "10":
                clear_all_menu(library)
            elif choice == "0":
                print("\n👋 Programdan çıkılıyor... Görüşürüz!")
                break
            else:
                print("❌ Geçersiz seçim! Lütfen 0-10 arası bir sayı giriniz.")
            
            # Devam etmek için enter bekle
            input("\nDevam etmek için Enter'a basınız...")
            
        except KeyboardInterrupt:
            print("\n\n👋 Program sonlandırıldı.")
            break
        except Exception as e:
            print(f"❌ Beklenmedik hata: {e}")

if __name__ == "__main__":
    main()