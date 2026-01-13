// Greeter Web App

const API_BASE = '';

const flags = {
    en: '🇬🇧',
    es: '🇪🇸',
    fr: '🇫🇷',
    de: '🇩🇪',
    ja: '🇯🇵'
};

// DOM Elements
const greetForm = document.getElementById('greetForm');
const greetingCard = document.getElementById('greetingCard');
const greetingText = document.getElementById('greetingText');
const historyList = document.getElementById('historyList');
const totalGreetings = document.getElementById('totalGreetings');
const uniqueNames = document.getElementById('uniqueNames');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadHistory();
});

// Form submission
greetForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const name = document.getElementById('name').value || 'World';
    const language = document.getElementById('language').value;
    const timeBased = document.getElementById('timeBased').checked;
    
    try {
        const params = new URLSearchParams({
            name,
            language,
            time_based: timeBased
        });
        
        const response = await fetch(`${API_BASE}/greet?${params}`);
        const data = await response.json();
        
        // Update greeting display
        greetingText.textContent = data.greeting;
        
        // Animate
        greetingCard.classList.remove('animate');
        void greetingCard.offsetWidth; // Trigger reflow
        greetingCard.classList.add('animate');
        
        // Refresh history and stats
        loadHistory();
        loadStats();
        
    } catch (error) {
        console.error('Error:', error);
        greetingText.textContent = 'Oops! Something went wrong.';
    }
});

// Load greeting history
async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/history?limit=5`);
        const data = await response.json();
        
        if (data.history && data.history.length > 0) {
            historyList.innerHTML = data.history.map(item => `
                <div class="history-item">
                    <span class="flag">${flags[item.language] || '🌍'}</span>
                    <span class="greeting">${escapeHtml(item.greeting)}</span>
                    <span class="time">${formatTime(item.created_at)}</span>
                </div>
            `).join('');
        } else {
            historyList.innerHTML = '<p class="empty-state">No greetings yet. Say hello!</p>';
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// Load statistics
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/stats`);
        const data = await response.json();
        
        totalGreetings.textContent = data.total_greetings || 0;
        uniqueNames.textContent = data.unique_names || 0;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Helper: Format time
function formatTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

// Helper: Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
