document.addEventListener('DOMContentLoaded', function() {
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const chatMessages = document.getElementById('chat-messages');
    const topicBtns = document.querySelectorAll('.topic-btn');

    // Chat handling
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
            // Language is now detected automatically on the backend

            const response = await fetch('/chat', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            if (data.response) {
                appendMessage('bot', data.response);
            } else {
                appendMessage('bot', 'An error occurred. Please try again.');
            }
        } catch (error) {
            console.error('Error:', error);
            appendMessage('bot', 'Could not connect to server.');
        } finally {
            userInput.disabled = false;
            userInput.focus();
        }
    });

    // Topic buttons
    topicBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            userInput.value = btn.textContent.trim();
            chatForm.dispatchEvent(new Event('submit'));
        });
    });

    function appendMessage(sender, text) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        messageDiv.innerHTML = `
            <div class="message-content">
                <p>${text}</p>
            </div>
        `;
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});
