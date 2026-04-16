{
    'name': 'AI Sale Assistant',
    'version': '19.0.1.0.0',
    'summary': 'AI-powered assistant for Sales using Gemini API.',
    'description': 'This module integrates Google Gemini AI with Odoo Sales to provide insights and answer questions about sale orders.',
    'category': 'Sales',
    'author': 'Gemini CLI',
    'depends': ['sale', 'base_setup', 'web'],
    'data': [
        'security/ir.model.access.csv',
        'views/res_config_settings_views.xml',
        'views/ai_sale_assistant_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'ai_sale_assistant/static/src/components/ai_chat/ai_chat.js',
            'ai_sale_assistant/static/src/components/ai_chat/ai_chat.xml',
            'ai_sale_assistant/static/src/components/ai_chat/ai_chat.scss',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
