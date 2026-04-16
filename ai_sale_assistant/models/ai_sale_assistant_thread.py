import requests
import json
from odoo import models, fields, api, _
from odoo.exceptions import UserError


class AISaleAssistantThread(models.Model):
    _name = 'ai.sale.assistant.thread'
    _description = 'AI Sale Assistant Chat Thread'
    _order = 'write_date desc'

    name = fields.Char(string='Chat Title', default='New Chat')
    user_id = fields.Many2one(
        'res.users',
        string='User',
        default=lambda self: self.env.user,
        required=True,
    )
    message_ids = fields.One2many(
        'ai.sale.assistant.message',
        'thread_id',
        string='Messages',
    )

    @api.model
    def get_or_create_thread(self):
        """Get the current user's active thread or create a new one."""
        thread = self.search([('user_id', '=', self.env.user.id)], limit=1)
        if not thread:
            thread = self.create({'name': 'AI Sales Chat'})
        return {
            'thread_id': thread.id,
            'messages': [{
                'id': msg.id,
                'role': msg.role,
                'content': msg.content,
                'create_date': msg.create_date.isoformat() if msg.create_date else '',
            } for msg in thread.message_ids],
        }

    def send_message(self, question):
        """Send a user message and get AI response."""
        self.ensure_one()
        if not question or not question.strip():
            raise UserError(_("Please enter a question."))

        # 1. Save user message
        self.env['ai.sale.assistant.message'].create({
            'thread_id': self.id,
            'role': 'user',
            'content': question.strip(),
        })

        # 2. Get API key
        api_key = self.env['ir.config_parameter'].sudo().get_param(
            'ai_sale_assistant.gemini_api_key'
        )
        if not api_key:
            error_msg = "Please configure the Gemini API Key in Settings first."
            self.env['ai.sale.assistant.message'].create({
                'thread_id': self.id,
                'role': 'assistant',
                'content': error_msg,
            })
            return self._get_last_messages(2)

        # 3. Fetch sale order context
        sale_orders = self.env['sale.order'].search(
            [], limit=50, order='amount_total desc'
        )
        data_summary = "Here are the top 50 sale orders by amount:\n"
        for order in sale_orders:
            data_summary += (
                f"- Order: {order.name}, "
                f"Customer: {order.partner_id.name}, "
                f"Amount: {order.amount_total}, "
                f"State: {order.state}\n"
            )

        # 4. Build multi-turn conversation context
        recent_messages = self.message_ids.sorted('create_date')[-10:]
        contents = []
        for msg in recent_messages:
            contents.append({
                "role": "user" if msg.role == "user" else "model",
                "parts": [{"text": msg.content}],
            })

        # Add system instruction via first message context
        system_prompt = f"""You are an Odoo Sales Expert Assistant.
Context data:
{data_summary}

Instructions:
- Analyze the context data and answer the user question.
- If the user asks for the largest order, look at the amounts.
- Be concise and professional.
- Use markdown formatting for better readability."""

        # 5. Call Gemini API
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/"
            f"models/gemini-2.5-flash:generateContent?key={api_key}"
        )
        headers = {'Content-Type': 'application/json'}
        payload = {
            "system_instruction": {
                "parts": [{"text": system_prompt}]
            },
            "contents": contents,
        }

        try:
            response = requests.post(
                url, headers=headers,
                data=json.dumps(payload),
                timeout=30,
            )
            response.raise_for_status()
            result = response.json()

            if 'candidates' in result and result['candidates']:
                ai_text = result['candidates'][0]['content']['parts'][0]['text']
            else:
                ai_text = "Sorry, I couldn't generate a response. Please try again."
        except Exception as e:
            ai_text = f"Error: {str(e)}"

        # 6. Save assistant message
        self.env['ai.sale.assistant.message'].create({
            'thread_id': self.id,
            'role': 'assistant',
            'content': ai_text,
        })

        return self._get_last_messages(2)

    def clear_chat(self):
        """Clear all messages in this thread."""
        self.ensure_one()
        self.message_ids.unlink()
        return True

    def _get_last_messages(self, count):
        """Get the last N messages as dicts."""
        messages = self.message_ids.sorted('create_date')[-count:]
        return [{
            'id': msg.id,
            'role': msg.role,
            'content': msg.content,
            'create_date': msg.create_date.isoformat() if msg.create_date else '',
        } for msg in messages]
