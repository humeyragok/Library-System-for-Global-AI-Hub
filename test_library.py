import pytest
import json
import os
import tempfile
from unittest.mock import patch, mock_open
from library import Book, Library


class TestBook:
    """Book sınıfı için test sınıfı"""
    
    def test_book_creation_with_isbn(self):
        """ISBN ile kitap oluşturma testi"""
        book = Book("Test Kitap", "Test Yazar", 2023, "1234567890123")
        assert book.title == "Test Kitap"
        assert book.author == "Test Yazar"
        assert book.year == 2023
        assert book.isbn == "1234567890123"
    
    def test_book_creation_without_isbn(self):
        """ISBN olmadan kitap oluşturma testi (otomatik ISBN)"""
        book = Book("Test Kitap", "Test Yazar", 2023)
        assert book.title == "Test Kitap"
        assert book.author == "Test Yazar"
        assert book.year == 2023
        assert book.isbn is not None
        assert len(book.isbn) == 13
        assert book.isbn.isdigit()
    
    @patch('random.randint')
    def test_generate_isbn(self, mock_randint):
        """ISBN üretme testi"""
        mock_randint.return_value = 1234567890123
        book = Book("Test", "Test", 2023)
        assert book.isbn == "1234567890123"
        mock_randint.assert_called_once_with(1000000000000, 9999999999999)
    
    def test_book_str(self):
        """Book __str__ metodu testi"""
        book = Book("1984", "George Orwell", 1949, "1234567890123")
        expected = "ISBN: 1234567890123 | 1984 by George Orwell (1949)"
        assert str(book) == expected
    
    def test_book_equality_same_isbn(self):
        """Aynı ISBN'li kitapların eşitlik testi"""
        book1 = Book("Kitap 1", "Yazar 1", 2020, "1234567890123")
        book2 = Book("Kitap 2", "Yazar 2", 2021, "1234567890123")
        assert book1 == book2
    
    def test_book_equality_different_isbn(self):
        """Farklı ISBN'li kitapların eşitsizlik testi"""
        book1 = Book("Kitap 1", "Yazar 1", 2020, "1234567890123")
        book2 = Book("Kitap 1", "Yazar 1", 2020, "9876543210987")
        assert book1 != book2
    
    def test_book_equality_with_non_book(self):
        """Book objesi olmayan ile karşılaştırma testi"""
        book = Book("Test", "Test", 2023, "1234567890123")
        assert book != "string"
        assert book != 123
        assert book != None
    
    def test_to_dict(self):
        """Book to_dict metodu testi"""
        book = Book("1984", "George Orwell", 1949, "1234567890123")
        expected = {
            'isbn': '1234567890123',
            'title': '1984',
            'author': 'George Orwell',
            'year': 1949
        }
        assert book.to_dict() == expected
    
    def test_from_dict(self):
        """Book from_dict metodu testi"""
        data = {
            'isbn': '1234567890123',
            'title': '1984',
            'author': 'George Orwell',
            'year': 1949
        }
        book = Book.from_dict(data)
        assert book.isbn == '1234567890123'
        assert book.title == '1984'
        assert book.author == 'George Orwell'
        assert book.year == 1949


class TestLibrary:
    """Library sınıfı için test sınıfı"""
    
    @pytest.fixture
    def temp_library(self):
        """Geçici dosya ile Library fixture"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_filename = f.name
        
        library = Library(temp_filename)
        yield library
        
        # Temizlik
        if os.path.exists(temp_filename):
            os.unlink(temp_filename)
    
    @pytest.fixture
    def sample_books(self):
        """Test için örnek kitaplar"""
        return [
            Book("1984", "George Orwell", 1949, "1234567890123"),
            Book("Hayvan Çiftliği", "George Orwell", 1945, "2345678901234"),
            Book("Suç ve Ceza", "Dostoyevski", 1866, "3456789012345")
        ]
    
    def test_library_creation(self, temp_library):
        """Library oluşturma testi"""
        assert isinstance(temp_library, Library)
        assert temp_library.books == []
        assert temp_library.get_book_count() == 0
    
    def test_add_book_success(self, temp_library):
        """Kitap ekleme başarı testi"""
        book = Book("Test Kitap", "Test Yazar", 2023)
        result = temp_library.add_book(book)
        
        assert book in temp_library.books
        assert temp_library.get_book_count() == 1
        assert "başarıyla eklendi" in result
        assert book.isbn in result
    
    def test_add_book_duplicate_isbn(self, temp_library):
        """Aynı ISBN'li kitap ekleme hata testi"""
        book1 = Book("Kitap 1", "Yazar 1", 2020, "1234567890123")
        book2 = Book("Kitap 2", "Yazar 2", 2021, "1234567890123")
        
        temp_library.add_book(book1)
        
        with pytest.raises(ValueError) as exc_info:
            temp_library.add_book(book2)
        
        assert "zaten mevcut" in str(exc_info.value)
        assert temp_library.get_book_count() == 1
    
    def test_remove_book_by_isbn_success(self, temp_library, sample_books):
        """ISBN ile kitap silme başarı testi"""
        book = sample_books[0]
        temp_library.add_book(book)
        
        result = temp_library.remove_book_by_isbn(book.isbn)
        
        assert book not in temp_library.books
        assert "silindi" in result
        assert book.title in result
    
    def test_remove_book_by_isbn_not_found(self, temp_library):
        """Olmayan ISBN ile kitap silme testi"""
        result = temp_library.remove_book_by_isbn("9999999999999")
        assert result == "Kitap bulunamadı!"
    
    def test_remove_book_object_success(self, temp_library, sample_books):
        """Book objesi ile kitap silme başarı testi"""
        book = sample_books[0]
        temp_library.add_book(book)
        
        result = temp_library.remove_book(book)
        
        assert book not in temp_library.books
        assert "silindi" in result
        assert book.title in result
    
    def test_remove_book_object_not_found(self, temp_library):
        """Olmayan Book objesi ile silme testi"""
        book = Book("Test", "Test", 2023)
        result = temp_library.remove_book(book)
        assert result == "Kitap bulunamadı!"
    
    def test_list_books_empty(self, temp_library):
        """Boş kütüphane listeleme testi"""
        result = temp_library.list_books()
        assert result == ["Kütüphanede hiç kitap yok."]
    
    def test_list_books_with_books(self, temp_library, sample_books):
        """Kitapları listeleme testi"""
        for book in sample_books:
            temp_library.add_book(book)
        
        result = temp_library.list_books()
        assert len(result) == 3
        for i, book in enumerate(sample_books):
            assert str(book) == result[i]
    
    def test_find_book_by_isbn_found(self, temp_library, sample_books):
        """ISBN ile kitap bulma başarı testi"""
        book = sample_books[0]
        temp_library.add_book(book)
        
        found_book = temp_library.find_book_by_isbn(book.isbn)
        assert found_book == book
    
    def test_find_book_by_isbn_not_found(self, temp_library):
        """ISBN ile kitap bulamama testi"""
        result = temp_library.find_book_by_isbn("9999999999999")
        assert result is None
    
    def test_find_book_by_title_found(self, temp_library, sample_books):
        """Başlık ile kitap bulma testi"""
        for book in sample_books:
            temp_library.add_book(book)
        
        # Tam eşleşme
        result = temp_library.find_book_by_title("1984")
        assert len(result) == 1
        assert result[0].title == "1984"
        
        # Kısmi eşleşme
        result = temp_library.find_book_by_title("Çiftliği")
        assert len(result) == 1
        assert result[0].title == "Hayvan Çiftliği"
        
        # Büyük/küçük harf duyarsız
        result = temp_library.find_book_by_title("HAYVAN")
        assert len(result) == 1
    
    def test_find_book_by_title_not_found(self, temp_library):
        """Başlık ile kitap bulamama testi"""
        result = temp_library.find_book_by_title("Olmayan Kitap")
        assert result == []
    
    def test_find_book_by_author_found(self, temp_library, sample_books):
        """Yazar ile kitap bulma testi"""
        for book in sample_books:
            temp_library.add_book(book)
        
        # George Orwell'ın 2 kitabı olmalı
        result = temp_library.find_book_by_author("George Orwell")
        assert len(result) == 2
        
        # Kısmi eşleşme
        result = temp_library.find_book_by_author("Orwell")
        assert len(result) == 2
        
        # Büyük/küçük harf duyarsız
        result = temp_library.find_book_by_author("dostoyevski")
        assert len(result) == 1
    
    def test_find_book_by_author_not_found(self, temp_library):
        """Yazar ile kitap bulamama testi"""
        result = temp_library.find_book_by_author("Olmayan Yazar")
        assert result == []
    
    def test_update_book_by_isbn_success(self, temp_library):
        """Kitap güncelleme başarı testi"""
        book = Book("Eski Başlık", "Eski Yazar", 2000, "1234567890123")
        temp_library.add_book(book)
        
        result = temp_library.update_book_by_isbn(
            "1234567890123", 
            title="Yeni Başlık", 
            author="Yeni Yazar", 
            year=2023
        )
        
        assert "güncellendi" in result
        assert book.title == "Yeni Başlık"
        assert book.author == "Yeni Yazar"
        assert book.year == 2023
    
    def test_update_book_by_isbn_partial(self, temp_library):
        """Kitap kısmi güncelleme testi"""
        book = Book("Eski Başlık", "Eski Yazar", 2000, "1234567890123")
        temp_library.add_book(book)
        
        result = temp_library.update_book_by_isbn("1234567890123", title="Yeni Başlık")
        
        assert "güncellendi" in result
        assert book.title == "Yeni Başlık"
        assert book.author == "Eski Yazar"  # Değişmemeli
        assert book.year == 2000  # Değişmemeli
    
    def test_update_book_by_isbn_not_found(self, temp_library):
        """Olmayan kitap güncelleme testi"""
        result = temp_library.update_book_by_isbn("9999999999999", title="Test")
        assert result == "Kitap bulunamadı!"
    
    def test_clear_all_books(self, temp_library, sample_books):
        """Tüm kitapları silme testi"""
        for book in sample_books:
            temp_library.add_book(book)
        
        assert temp_library.get_book_count() == 3
        
        result = temp_library.clear_all_books()
        
        assert result == "Tüm kitaplar silindi."
        assert temp_library.get_book_count() == 0
        assert temp_library.books == []
    
    def test_save_to_file(self, temp_library):
        """Dosyaya kaydetme testi"""
        book = Book("Test Kitap", "Test Yazar", 2023, "1234567890123")
        temp_library.add_book(book)
        
        # Dosya oluşturulmuş olmalı
        assert os.path.exists(temp_library.filename)
        
        # Dosya içeriğini kontrol et
        with open(temp_library.filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        assert len(data) == 1
        assert data[0]['title'] == "Test Kitap"
        assert data[0]['isbn'] == "1234567890123"
    
    def test_load_from_file(self):
        """Dosyadan yükleme testi"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json', encoding='utf-8') as f:
            temp_filename = f.name
            test_data = [
                {
                    'isbn': '1234567890123',
                    'title': 'Test Kitap',
                    'author': 'Test Yazar',
                    'year': 2023
                }
            ]
            json.dump(test_data, f, ensure_ascii=False)
        
        try:
            library = Library(temp_filename)
            assert library.get_book_count() == 1
            assert library.books[0].title == "Test Kitap"
            assert library.books[0].isbn == "1234567890123"
        finally:
            if os.path.exists(temp_filename):
                os.unlink(temp_filename)
    
    def test_load_from_nonexistent_file(self):
        """Olmayan dosyadan yükleme testi"""
        library = Library("nonexistent_file.json")
        assert library.get_book_count() == 0
    
    @patch('builtins.open', mock_open(read_data='invalid json'))
    @patch('builtins.print')
    def test_load_invalid_json(self, mock_print):
        """Geçersiz JSON dosyası yükleme testi"""
        with patch('os.path.exists', return_value=True):
            library = Library("invalid.json")
            mock_print.assert_called_with("Dosya formatı geçersiz, yeni bir dosya oluşturulacak.")
    
    @patch('os.path.exists', return_value=True)
    @patch('builtins.open', side_effect=Exception("Test error"))
    @patch('builtins.print')
    def test_load_file_error(self, mock_print, mock_open, mock_exists):
        """Dosya yükleme hatası testi"""
        library = Library("error.json")
        mock_print.assert_called_with("Dosya yükleme hatası: Test error")
    
    @patch('builtins.print')
    def test_save_file_error(self, mock_print):
        """Dosya kaydetme hatası testi"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_filename = f.name
        
        try:
            library = Library(temp_filename)
            book = Book("Test", "Test", 2023)
            library.books.append(book)
            
            os.chmod(temp_filename, 0o444)
            library.save_to_file()
            
            mock_print.assert_called()
            call_args = mock_print.call_args[0][0]
            assert "kaydetme hatası" in call_args
        finally:
            try:
                os.chmod(temp_filename, 0o666)
                os.unlink(temp_filename)
            except:
                pass


class TestIntegration:
    """Entegrasyon testleri"""
    
    def test_complete_workflow(self):
        """Tam bir iş akışı testi"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_filename = f.name
        
        try:
            library = Library(temp_filename)
            
            # Kitaplar ekle
            book1 = Book("1984", "George Orwell", 1949)
            book2 = Book("Animal Farm", "George Orwell", 1945)
            
            library.add_book(book1)
            library.add_book(book2)
            
            assert library.get_book_count() == 2
            
            # Arama yap
            orwell_books = library.find_book_by_author("Orwell")
            assert len(orwell_books) == 2
            
            # Güncelle
            library.update_book_by_isbn(book1.isbn, year=1950)
            assert book1.year == 1950
            
            # Sil
            library.remove_book(book2)
            assert library.get_book_count() == 1
            
            new_library = Library(temp_filename)
            assert new_library.get_book_count() == 1
            assert new_library.books[0].title == "1984"
            assert new_library.books[0].year == 1950
            
        finally:
            if os.path.exists(temp_filename):
                os.unlink(temp_filename)


if __name__ == "__main__":
    pytest.main(["-v", __file__])