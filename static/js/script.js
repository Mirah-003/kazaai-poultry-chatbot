document.addEventListener('DOMContentLoaded', function() {
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const chatMessages = document.getElementById('chat-messages');
    const topicBtns = document.querySelectorAll('.topic-btn');
    const langSelect = document.getElementById('lang-select');

    chatForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        const message = userInput.value.trim();
        if (!message) return;

        appendMessage('user', message);
        userInput.value = '';
        userInput.disabled = true;

        try {
            const formData = new FormData();
            formData.append('message', message);
            
            const selectedLang = langSelect ? langSelect.value : 'auto';
            if (selectedLang !== 'auto') {
                formData.append('language', selectedLang);
            }

            const response = await fetch('/chat', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            if (data.response) {
                appendMessage('bot', data.response, data.language);
            } else {
                appendMessage('bot', 'An error occurred. Please try again.');
            }
        } catch (error) {
            console.error('Error:', error);
            appendMessage('bot', '⚠️ Could not connect to server. Please check your network connection.');
        } finally {
            userInput.disabled = false;
            userInput.focus();
        }
    });

    topicBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const query = btn.getAttribute('data-query') || btn.textContent.trim();
            userInput.value = query;
            chatForm.dispatchEvent(new Event('submit'));
        });
    });

    function appendMessage(sender, text, detectedLang) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        
        let formattedText = text;
        if (sender === 'bot') {
            // Convert double newlines into clean paragraph breaks for readability
            formattedText = text
                .replace(/⚠️ ALERT:/g, '<strong style="color: #ef4444;">⚠️ ALERT:</strong>')
                .replace(/⚠️ GARGADI:/g, '<strong style="color: #ef4444;">⚠️ GARGADI:</strong>')
                .replace(/DIAGNOSIS:/g, '<strong style="color: #10b981;">DIAGNOSIS:</strong>')
                .replace(/GANO CUTAR:/g, '<strong style="color: #10b981;">GANO CUTAR:</strong>')
                .replace(/SYMPTOMS:/g, '<br><strong style="color: #3b82f6;">SYMPTOMS:</strong>')
                .replace(/ALAMOMI:/g, '<br><strong style="color: #3b82f6;">ALAMOMI:</strong>')
                .replace(/ADVICE:/g, '<br><strong style="color: #f59e0b;">ADVICE:</strong>')
                .replace(/SHAWARA:/g, '<br><strong style="color: #f59e0b;">SHAWARA:</strong>')
                .replace(/\n/g, '<br>');
                
            if (detectedLang && detectedLang !== 'auto') {
                const badge = detectedLang === 'ha' ? '🇳🇬 Hausa' : '🇬🇧 English';
                formattedText += `<div style="font-size: 0.75rem; color: #6b7280; margin-top: 8px; text-align: right;">${badge}</div>`;
            }
        }

        messageDiv.innerHTML = `
            <div class="message-content">
                <div>${formattedText}</div>
            </div>
        `;
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});
