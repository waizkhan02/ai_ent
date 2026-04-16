/** @odoo-module **/

import { Component, useState, onWillStart, useRef, useEffect } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardWidgetProps } from "@web/views/widgets/standard_widget_props";

export class AiChatWidget extends Component {
    setup() {
        this.orm = useService("orm");
        this.state = useState({
            threadId: null,
            messages: [],
            inputValue: "",
            isTyping: false,
        });
        
        this.messagesContainerRef = useRef("messagesContainer");

        onWillStart(async () => {
            await this.loadThread();
        });

        // Auto-scroll to bottom whenever messages change
        useEffect(
            () => {
                if (this.messagesContainerRef.el) {
                    this.messagesContainerRef.el.scrollTop = this.messagesContainerRef.el.scrollHeight;
                }
            },
            () => [this.state.messages.length, this.state.isTyping]
        );
    }

    async loadThread() {
        const result = await this.orm.call(
            "ai.sale.assistant.thread",
            "get_or_create_thread",
            [] // empty arguments
        );
        this.state.threadId = result.thread_id;
        this.state.messages = result.messages;
    }

    onInputKeydown(ev) {
        if (ev.key === "Enter" && !ev.shiftKey) {
            ev.preventDefault();
            this.sendMessage();
        }
    }

    async sendMessage() {
        const question = this.state.inputValue.trim();
        if (!question) {
            return;
        }

        // Optimistically add user message
        this.state.messages.push({
            id: 'temp-' + Date.now(),
            role: 'user',
            content: question,
            create_date: new Date().toISOString(),
        });
        this.state.inputValue = "";
        this.state.isTyping = true;

        try {
            await this.orm.call(
                "ai.sale.assistant.thread",
                "send_message",
                [[this.state.threadId], question]
            );
            
            // Reload all messages to ensure consistency
            const result = await this.orm.call(
                "ai.sale.assistant.thread",
                "get_or_create_thread",
                []
            );
            this.state.messages = result.messages;
        } catch (error) {
            console.error("Error sending message:", error);
            this.state.messages.push({
                id: 'error-' + Date.now(),
                role: 'assistant',
                content: "Error: " + (error.message || "An error occurred."),
            });
        } finally {
            this.state.isTyping = false;
        }
    }

    async clearChat() {
        if (this.state.threadId) {
            await this.orm.call(
                "ai.sale.assistant.thread",
                "clear_chat",
                [[this.state.threadId]]
            );
            this.state.messages = [];
        }
    }
}

AiChatWidget.template = "ai_sale_assistant.AiChatWidget";
AiChatWidget.props = {
    ...standardWidgetProps,
};

registry.category("view_widgets").add("ai_chat_widget", {
    component: AiChatWidget,
});
