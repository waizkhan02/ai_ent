from odoo import models, fields


class AISaleAssistantMessage(models.Model):
    _name = 'ai.sale.assistant.message'
    _description = 'AI Sale Assistant Chat Message'
    _order = 'create_date asc, id asc'

    thread_id = fields.Many2one(
        'ai.sale.assistant.thread',
        string='Chat Thread',
        required=True,
        ondelete='cascade',
    )
    role = fields.Selection([
        ('user', 'User'),
        ('assistant', 'Assistant'),
    ], string='Role', required=True)
    content = fields.Text(string='Content', required=True)
