# -*- coding: utf-8 -*-
{
    'name': 'Contoh My Library',
    'version': '1.0',
    'summary': 'Module for managing library books',
    'description': 'A simple module for managing library books with tags, authors, and validations.',
    'category': 'Services/Library',
    'author': 'edo ferdian',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/library_book_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
