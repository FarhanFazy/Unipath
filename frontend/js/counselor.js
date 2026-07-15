const chatWindow = document.getElementById('chat-window');
const chatInput = document.getElementById('chat-input');
const chatSend = document.getElementById('chat-send');

// Local conversation history sent with each request so the backend/Claude
// has context. Kept client-side for simplicity; could be persisted server-side
// via student_id if you add authentication.
let history = [];

function appendMessage(role, text) {
  const div = document.createElement('div');
  div.className = `chat-msg ${role}`;
  div.textContent = text;
  chatWindow.appendChild(div);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function sendMessage() {
  const message = chatInput.value.trim();
  if (!message) return;

  appendMessage('user', message);
  chatInput.value = '';
  chatSend.disabled = true;

  const thinkingEl = document.createElement('div');
  thinkingEl.className = 'chat-msg assistant';
  thinkingEl.textContent = 'Thinking...';
  chatWindow.appendChild(thinkingEl);
  chatWindow.scrollTop = chatWindow.scrollHeight;

  try {
    const data = await UniPathAPI.counselorChat({ message, history });
    thinkingEl.textContent = data.reply;
    history.push({ role: 'user', content: message });
    history.push({ role: 'assistant', content: data.reply });
  } catch (err) {
    thinkingEl.textContent = `Sorry, something went wrong: ${err.message}`;
  } finally {
    chatSend.disabled = false;
  }
}

chatSend.addEventListener('click', sendMessage);
chatInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') sendMessage();
});
