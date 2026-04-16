from odoo import fields, models

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    gemini_api_key = fields.Char(
        string='Gemini API Key',
        config_parameter='ai_sale_assistant.gemini_api_key',
        help="Get your free API key from https://aistudio.google.com/"
    )
