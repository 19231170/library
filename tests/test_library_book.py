# -*- coding: utf-8 -*-
from odoo.tests import common
from odoo.exceptions import ValidationError, UserError

class TestLibraryBook(common.TransactionCase):

    @classmethod
    def setUpClass(cls):
        super(TestLibraryBook, cls).setUpClass()
        cls.author = cls.env['res.partner'].create({
            'name': 'Robert C. Martin'
        })
        cls.tag = cls.env['library.book.tag'].create({
            'name': 'Programming',
            'color': 2
        })

    def test_01_create_book_valid(self):
        """Test creating a book with valid ISBN and check computed fields"""
        book = self.env['library.book'].create({
            'name': 'Clean Code',
            'isbn': '1234567890123',
            'author_id': self.author.id,
            'tag_ids': [(6, 0, [self.tag.id])],
            'state': 'draft'
        })
        self.assertEqual(book.name, 'Clean Code')
        self.assertEqual(book.isbn, '1234567890123')
        self.assertFalse(book.is_available)

        # Change state to available
        book.state = 'available'
        self.assertTrue(book.is_available)

    def test_02_isbn_invalid_letters(self):
        """Test that ISBN with letters raises validation error"""
        with self.assertRaises(ValidationError):
            self.env['library.book'].create({
                'name': 'Invalid ISBN Book',
                'isbn': '123456789012A'
            })

    def test_03_isbn_invalid_length(self):
        """Test that ISBN with wrong length raises validation error"""
        with self.assertRaises(ValidationError):
            self.env['library.book'].create({
                'name': 'Short ISBN Book',
                'isbn': '1234567890'
            })

    def test_04_unlink_restriction(self):
        """Test that deleting a book not in draft state raises UserError"""
        book = self.env['library.book'].create({
            'name': 'Clean Architecture',
            'state': 'available'
        })
        with self.assertRaises(UserError):
            book.unlink()

        # Set back to draft and delete
        book.state = 'draft'
        book.unlink()
