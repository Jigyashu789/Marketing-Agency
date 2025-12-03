document.addEventListener('DOMContentLoaded', () => {
    const chatContainer = document.getElementById('chat-container');
    const queryInput = document.getElementById('queryInput');
    const sendBtn = document.getElementById('sendBtn');

    // Navigation
    const newChatBtn = document.getElementById('newChatBtn');
    const historyBtn = document.getElementById('historyBtn');
    const settingsBtn = document.getElementById('settingsBtn');
    const historyList = document.getElementById('historyList');

    // Settings Modal
    const settingsModal = document.getElementById('settingsModal');
    const closeSettings = document.querySelector('.close');
    const saveSettingsBtn = document.getElementById('saveSettingsBtn');
    const hfTokenInput = document.getElementById('hfToken');

    // State
    let currentChatId = Date.now().toString();
    let chatHistory = JSON.parse(localStorage.getItem('marketing_agent_history')) || {};

    // Auto-focus input
    queryInput.focus();

    // --- Event Listeners ---

    // Send Query
    queryInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !sendBtn.disabled) handleSearch();
    });
    sendBtn.addEventListener('click', handleSearch);

    // Navigation
    newChatBtn.addEventListener('click', startNewChat);

    historyBtn.addEventListener('click', () => {
        toggleHistory();
    });

    settingsBtn.addEventListener('click', () => {
        settingsModal.style.display = 'block';
    });

    closeSettings.addEventListener('click', () => {
        settingsModal.style.display = 'none';
    });

    window.addEventListener('click', (e) => {
        if (e.target == settingsModal) settingsModal.style.display = 'none';
    });

    saveSettingsBtn.addEventListener('click', async () => {
        const token = hfTokenInput.value.trim();
        if (!token) return alert('Please enter a token');

        try {
            const res = await fetch('/settings', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ hf_api_key: token })
            });
            if (res.ok) {
                alert('Settings saved!');
                settingsModal.style.display = 'none';
            } else {
                alert('Failed to save settings');
            }
        } catch (e) {
            alert('Error saving settings: ' + e.message);
        }
    });

    // --- Functions ---

    function startNewChat() {
        currentChatId = Date.now().toString();
        chatContainer.innerHTML = `
            <div class="message">
                <div class="avatar agent">🤖</div>
                <div class="content">
                    <h3>Hello! I'm your Marketing Research Assistant.</h3>
                    <p>I can help you with SEO strategies, content marketing ideas, and market analysis.</p>
                </div>
            </div>
        `;
        historyList.style.display = 'none';
        setActiveNav(newChatBtn);
    }

    function toggleHistory() {
        if (historyList.style.display === 'flex') {
            historyList.style.display = 'none';
            return;
        }

        renderHistoryList();
        historyList.style.display = 'flex';
        setActiveNav(historyBtn);
    }

    function renderHistoryList() {
        historyList.innerHTML = '';
        const sortedIds = Object.keys(chatHistory).sort((a, b) => b - a);

        if (sortedIds.length === 0) {
            historyList.innerHTML = '<div style="padding:1rem; color:#94a3b8; font-size:0.9rem;">No history yet.</div>';
            return;
        }

        sortedIds.forEach(id => {
            const chat = chatHistory[id];
            const div = document.createElement('div');
            div.className = 'history-item';
            div.textContent = chat.title || 'New Chat';
            div.onclick = () => loadChat(id);
            historyList.appendChild(div);
        });
    }

    function loadChat(id) {
        currentChatId = id;
        const chat = chatHistory[id];
        chatContainer.innerHTML = '';

        chat.messages.forEach(msg => {
            if (msg.role === 'user') addMessage('user', msg.text, false);
            else addAgentMessage(msg.data, false);
        });

        historyList.style.display = 'none'; // Close history on selection
    }

    function setActiveNav(el) {
        document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
        el.classList.add('active');
    }

    async function handleSearch() {
        const query = queryInput.value.trim();
        if (!query) return;

        queryInput.value = '';
        sendBtn.disabled = true;

        // Add User Message
        addMessage('user', query);

        // Add Loading
        const loadingId = addLoadingMessage();

        try {
            const response = await fetch('/run-agent', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: query })
            });

            const data = await response.json();

            removeMessage(loadingId);
            addAgentMessage(data);

            // Save to History
            saveToHistory(query, data);

        } catch (error) {
            removeMessage(loadingId);
            addMessage('agent', `**Error:** ${error.message}`);
        } finally {
            sendBtn.disabled = false;
            queryInput.focus();
        }
    }

    function saveToHistory(query, data) {
        if (!chatHistory[currentChatId]) {
            chatHistory[currentChatId] = {
                title: query,
                messages: []
            };
        }

        chatHistory[currentChatId].messages.push({ role: 'user', text: query });
        chatHistory[currentChatId].messages.push({ role: 'agent', data: data });

        localStorage.setItem('marketing_agent_history', JSON.stringify(chatHistory));
    }

    function addMessage(role, text, save = true) {
        const div = document.createElement('div');
        div.className = 'message';

        const avatar = document.createElement('div');
        avatar.className = `avatar ${role}`;
        avatar.innerHTML = role === 'user' ? '👤' : '🤖';

        const content = document.createElement('div');
        content.className = 'content';

        if (role === 'agent') content.innerHTML = marked.parse(text);
        else content.textContent = text;

        div.appendChild(avatar);
        div.appendChild(content);
        chatContainer.appendChild(div);
        scrollToBottom();
    }

    function addAgentMessage(data, save = true) {
        const div = document.createElement('div');
        div.className = 'message';

        const avatar = document.createElement('div');
        avatar.className = `avatar agent`;
        avatar.innerHTML = '🤖';

        const content = document.createElement('div');
        content.className = 'content';

        const answerDiv = document.createElement('div');
        answerDiv.innerHTML = marked.parse(data.answer);
        content.appendChild(answerDiv);

        if (data.related_concepts && data.related_concepts.length > 0) {
            const tagsContainer = document.createElement('div');
            tagsContainer.className = 'tags-container';
            const label = document.createElement('span');
            label.style.cssText = 'font-size:0.8rem; color:#94a3b8; margin-right:0.5rem;';
            label.textContent = 'EXPLORED:';
            tagsContainer.appendChild(label);

            data.related_concepts.forEach(concept => {
                const tag = document.createElement('span');
                tag.className = 'tag';
                tag.textContent = concept;
                tagsContainer.appendChild(tag);
            });
            content.appendChild(tagsContainer);
        }

        if (data.source_docs && data.source_docs.length > 0) {
            const sourcesContainer = document.createElement('div');
            sourcesContainer.className = 'sources-container';

            const header = document.createElement('div');
            header.className = 'sources-header';
            header.innerHTML = `<span>📚 ${data.source_docs.length} Sources Used</span> <span>▼</span>`;

            const list = document.createElement('div');
            list.className = 'sources-list';

            data.source_docs.forEach(doc => {
                const item = document.createElement('div');
                item.className = 'source-item';
                item.textContent = doc.substring(0, 200) + '...';
                list.appendChild(item);
            });

            header.addEventListener('click', () => {
                list.classList.toggle('open');
                header.querySelector('span:last-child').textContent = list.classList.contains('open') ? '▲' : '▼';
            });

            sourcesContainer.appendChild(header);
            sourcesContainer.appendChild(list);
            content.appendChild(sourcesContainer);
        }

        div.appendChild(avatar);
        div.appendChild(content);
        chatContainer.appendChild(div);
        scrollToBottom();
    }
    function addLoadingMessage() {
        const id = 'loading-' + Date.now();
        const div = document.createElement('div');
        div.className = 'message';
        div.id = id;

        const avatar = document.createElement('div');
        avatar.className = `avatar agent`;
        avatar.innerHTML = '🤖';

        const content = document.createElement('div');
        content.className = 'content';
        content.innerHTML = `
            <div class="typing-indicator">
                <div class="dot"></div>
                <div class="dot"></div>
                <div class="dot"></div>
            </div>
            <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 0.5rem;">Analyzing Knowledge Graph & Vector Store...</div>
        `;

        div.appendChild(avatar);
        div.appendChild(content);
        chatContainer.appendChild(div);
        scrollToBottom();
        return id;
    }

    function removeMessage(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    function scrollToBottom() {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }
});
