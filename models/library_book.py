# -*- coding: utf-8 -*-
import re
from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError

class LibraryBookTag(models.Model):
    _name = 'library.book.tag'
    _description = 'Library Book Tag'

    name = fields.Char(string='Tag Name', required=True)
    color = fields.Integer(string='Color Index')

class LibraryBook(models.Model):
    _name = 'library.book'
    _description = 'Library Book'

    name = fields.Char(string='Title', required=True)
    isbn = fields.Char(string='ISBN')
    publication_date = fields.Date(string='Publication Date')
    is_available = fields.Boolean(
        string='Is Available',
        compute='_compute_is_available',
        store=True
    )
    age_days = fields.Integer(string='Age (Days)', compute='_compute_age_days', store=False)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('available', 'Available'),
        ('borrowed', 'Borrowed'),
        ('lost', 'Lost')
    ], string='Status', default='draft', required=True)
    author_id = fields.Many2one('res.partner', string='Author')
    tag_ids = fields.Many2many('library.book.tag', string='Tags')

    @api.depends('state')
    def _compute_is_available(self):
        for record in self:
            record.is_available = (record.state == 'available')

    @api.depends('publication_date')
    def _compute_age_days(self):
        today = fields.Date.today()
        for record in self:
            if record.publication_date:
                record.age_days = (today - record.publication_date).days
            else:
                record.age_days = 0

    @api.constrains('isbn')
    def _check_isbn(self):
        for record in self:
            if record.isbn:
                if not re.match(r'^\d{13}$', record.isbn):
                    raise ValidationError("ISBN must be exactly 13 digits (numbers only).")

    def unlink(self):
        for record in self:
            if record.state != 'draft':
                raise UserError("You cannot delete a book that is not in Draft state.")
        return super(LibraryBook, self).unlink()
