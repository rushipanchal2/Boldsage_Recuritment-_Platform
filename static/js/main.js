// Global state
let uploadedResumes = [];
let currentJobRole = "Not Set";

// DOM Elements
const uploadZone = document.getElementById('uploadZone');
const fileInput = document.getElementById('fileInput');
const uploadedFiles = document.getElementById('uploadedFiles');
const jobRoleInput = document.getElementById('jobRoleInput');
const jobRequirements = document.getElementById('jobRequirements');
const setJobRoleBtn = document.getElementById('setJobRoleBtn');
const analyzeBtn = document.getElementById('analyzeBtn');
const scoreBtn = document.getElementById('scoreBtn');
const rankBtn = document.getElementById('rankBtn');
const clearBtn = document.getElementById('clearBtn');
const chatMessages = document.getElementById('chatMessages');
const chatInput = document.getElementById('chatInput');
const sendBtn = document.getElementById('sendBtn');
const loadingOverlay = document.getElementById('loadingOverlay');
const loadingText = document.getElementById('loadingText');
const driveFolderUrl = document.getElementById('driveFolderUrl');
const loadDriveBtn = document.getElementById('loadDriveBtn');
const formFileInput = document.getElementById('formFileInput');
const loadFormBtn = document.getElementById('loadFormBtn');
// Stats elements
const resumeCount = document.getElementById('resumeCount');
const analyzedCount = document.getElementById('analyzedCount');
const currentRole = document.getElementById('currentRole');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    updateStats();
    setupEventListeners();
});

// Event Listeners
function setupEventListeners() {
    // Upload zone
    uploadZone.addEventListener('click', () => fileInput.click());
    uploadZone.addEventListener('dragover', handleDragOver);
    uploadZone.addEventListener('dragleave', handleDragLeave);
    uploadZone.addEventListener('drop', handleDrop);
    fileInput.addEventListener('change', handleFileSelect);

    // Job role
    setJobRoleBtn.addEventListener('click', handleSetJobRole);

    // Actions
    analyzeBtn.addEventListener('click', handleAnalyze);
    scoreBtn.addEventListener('click', handleScore);
    rankBtn.addEventListener('click', handleRank);
    clearBtn.addEventListener('click', handleClear);

    // Chat
    sendBtn.addEventListener('click', handleSendMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleSendMessage();

        // Google Drive Folder
        if (loadDriveBtn) {
            loadDriveBtn.addEventListener('click', async () => {
                const url = driveFolderUrl.value.trim();
                if (!url) return addSystemMessage('Please enter a Google Drive folder link', 'error');
                showLoading('Loading resumes from Google Drive...');
                try {
                    const res = await fetch('/api/load-drive-folder', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ folder_url: url })
                    });
                    const data = await res.json();
                    hideLoading();
                    if (res.ok) {
                        uploadedResumes.push(...data.resumes);
                        renderUploadedFiles();
                        updateStats();
                        enableButtons();
                        addSystemMessage(`Loaded ${data.count} resumes from Google Drive!`);
                    } else {
                        addSystemMessage(`Drive Error: ${data.error}`, 'error');
                    }
                } catch (err) {
                    hideLoading();
                    addSystemMessage('Failed to load from Drive', 'error');
                }
            });
        }
    
        // Google Forms Upload
        if (loadFormBtn) {
            loadFormBtn.addEventListener('click', async () => {
                const file = formFileInput.files[0];
                if (!file) return addSystemMessage('Please select an Excel/CSV file', 'error');
                const formData = new FormData();
                formData.append('files', file);
                showLoading('Extracting resumes from form responses...');
                const res = await fetch('/api/upload', { method: 'POST', body: formData });
                const data = await res.json();
                hideLoading();
                if (res.ok && data.resumes) {
                    uploadedResumes.push(...data.resumes);
                    renderUploadedFiles();
                    updateStats();
                    enableButtons();
                    addSystemMessage(`Success: ${data.resumes.length} candidates loaded from form`);
                } else {
                    addSystemMessage(`Error: ${data.error || 'Upload failed'}`, 'error');
                }
            });
        }
    });
}

// File Upload Handlers
function handleDragOver(e) {
    e.preventDefault();
    uploadZone.classList.add('drag-over');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadZone.classList.remove('drag-over');
}

function handleDrop(e) {
    e.preventDefault();
    uploadZone.classList.remove('drag-over');
    const files = e.dataTransfer.files;
    uploadFiles(files);
}

function handleFileSelect(e) {
    const files = e.target.files;
    uploadFiles(files);
}

async function uploadFiles(files) {
    if (files.length === 0) return;

    const formData = new FormData();
    for (let file of files) {
        formData.append('files', file);
    }

    showLoading('Uploading and parsing resumes...');

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            uploadedResumes.push(...data.resumes);
            renderUploadedFiles();
            updateStats();
            enableButtons();
            addSystemMessage(`✅ Successfully uploaded ${data.resumes.length} resume(s)`);
        } else {
            addSystemMessage(`❌ Error: ${data.error}`, 'error');
        }
    } catch (error) {
        addSystemMessage(`❌ Upload failed: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

function renderUploadedFiles() {
    uploadedFiles.innerHTML = '';
    
    uploadedResumes.forEach(resume => {
        const fileDiv = document.createElement('div');
        fileDiv.className = 'file-item';
        fileDiv.innerHTML = `
            <div class="file-info">
                <div class="file-icon">📄</div>
                <div class="file-details">
                    <div class="file-name">${resume.name}</div>
                    <div class="file-meta">${resume.email || 'No email'}</div>
                </div>
            </div>
        `;
        uploadedFiles.appendChild(fileDiv);
    });
}

// Job Role Handler
async function handleSetJobRole() {
    const role = jobRoleInput.value.trim();
    const requirements = jobRequirements.value.trim();

    if (!role) {
        addSystemMessage('❌ Please enter a job role', 'error');
        return;
    }

    showLoading('Setting job role...');

    try {
        const response = await fetch('/api/set-job-role', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ job_role: role, requirements })
        });

        const data = await response.json();

        if (response.ok) {
            currentJobRole = role;
            currentRole.textContent = role;
            addSystemMessage(`✅ Job role set to: ${role}`);
        } else {
            addSystemMessage(`❌ Error: ${data.error}`, 'error');
        }
    } catch (error) {
        addSystemMessage(`❌ Failed: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

// Action Handlers
async function handleAnalyze() {
    if (uploadedResumes.length === 0) {
        addSystemMessage('❌ Please upload resumes first', 'error');
        return;
    }

    showLoading('Analyzing resumes...');

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST'
        });

        const data = await response.json();

        if (response.ok && data.status === 'success') {
            analyzedCount.textContent = data.analyses.length;
            addAssistantMessage(`✅ Analyzed ${data.analyses.length} resumes successfully!\n\nYou can now:\n• Score candidates\n• Rank candidates\n• Generate interview questions\n• Ask me specific questions about candidates`);
        } else {
            addSystemMessage(`❌ Error: ${data.message || data.error}`, 'error');
        }
    } catch (error) {
        addSystemMessage(`❌ Analysis failed: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

async function handleScore() {
    if (uploadedResumes.length === 0) {
        addSystemMessage('❌ Please upload and analyze resumes first', 'error');
        return;
    }

    showLoading('Scoring candidates...');

    try {
        const response = await fetch('/api/score', {
            method: 'POST'
        });

        const data = await response.json();

        if (response.ok && data.status === 'success') {
            const scores = data.scores
                .sort((a, b) => b.score - a.score)
                .slice(0, 5)
                .map((c, i) => `${i + 1}. ${c.resume_name}: ${c.score}/100`)
                .join('\n');

            addAssistantMessage(`✅ Scored ${data.scores.length} candidates!\n\n**Top 5 Candidates:**\n${scores}\n\nUse "rank candidates" to get detailed ranking analysis.`);
        } else {
            addSystemMessage(`❌ Error: ${data.message || data.error}`, 'error');
        }
    } catch (error) {
        addSystemMessage(`❌ Scoring failed: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

async function handleRank() {
    if (uploadedResumes.length === 0) {
        addSystemMessage('❌ Please upload and analyze resumes first', 'error');
        return;
    }

    showLoading('Ranking candidates...');

    try {
        const response = await fetch('/api/rank', {
            method: 'POST'
        });

        const data = await response.json();

        if (response.ok && data.status === 'success') {
            const rankings = data.ranked_candidates
                .slice(0, 5)
                .map((c, i) => `${i + 1}. ${c.resume_name} - ${c.score}/100 (${c.ranking_tier})`)
                .join('\n');

            addAssistantMessage(`✅ Ranked ${data.total_candidates} candidates!\n\n**Rankings:**\n${rankings}\n\n${data.ranking_analysis.slice(0, 500)}...`);
        } else {
            addSystemMessage(`❌ Error: ${data.error || 'Ranking failed'}`, 'error');
        }
    } catch (error) {
        addSystemMessage(`❌ Ranking failed: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

async function handleClear() {
    if (!confirm('Clear all resumes and reset? This cannot be undone.')) {
        return;
    }

    showLoading('Clearing data...');

    try {
        const response = await fetch('/api/clear', {
            method: 'POST'
        });

        const data = await response.json();

        if (response.ok) {
            uploadedResumes = [];
            renderUploadedFiles();
            updateStats();
            disableButtons();
            clearMessages();
            addSystemMessage('✅ All data cleared');
        } else {
            addSystemMessage(`❌ Error: ${data.error}`, 'error');
        }
    } catch (error) {
        addSystemMessage(`❌ Clear failed: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

// Chat Handler
async function handleSendMessage() {
    const message = chatInput.value.trim();
    if (!message) return;

    // Add user message
    addUserMessage(message);
    chatInput.value = '';

    showLoading('Thinking...');

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message })
        });

        const data = await response.json();

        if (response.ok && data.status === 'success') {
            addAssistantMessage(data.response);
        } else {
            addSystemMessage(`❌ Error: ${data.error}`, 'error');
        }
    } catch (error) {
        addSystemMessage(`❌ Chat failed: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

// Message Functions
function addUserMessage(text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user-message';
    messageDiv.innerHTML = `
        <div class="message-content">
            <div class="message-bubble">${escapeHtml(text)}</div>
            <div class="message-time">${getCurrentTime()}</div>
        </div>
        <div class="message-avatar">👤</div>
    `;
    
    // Remove welcome message if exists
    const welcomeMsg = chatMessages.querySelector('.welcome-message');
    if (welcomeMsg) welcomeMsg.remove();
    
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

function addAssistantMessage(text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant-message';
    messageDiv.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="message-content">
            <div class="message-bubble">${formatMessage(text)}</div>
            <div class="message-time">${getCurrentTime()}</div>
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

function addSystemMessage(text, type = 'info') {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant-message';
    const icon = type === 'error' ? '⚠️' : 'ℹ️';
    messageDiv.innerHTML = `
        <div class="message-avatar">${icon}</div>
        <div class="message-content">
            <div class="message-bubble">${escapeHtml(text)}</div>
            <div class="message-time">${getCurrentTime()}</div>
        </div>
    `;
    
    // Remove welcome message if exists
    const welcomeMsg = chatMessages.querySelector('.welcome-message');
    if (welcomeMsg) welcomeMsg.remove();
    
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

function clearMessages() {
    chatMessages.innerHTML = `
        <div class="welcome-message">
            <div class="welcome-icon">👋</div>
            <h2>Welcome to Boldsage Recruitment Platform!!</h2>
            <p>Upload resumes, set a job role, and I'll help you:</p>
            <ul>
                <li>Analyze candidate profiles</li>
                <li>Score and rank candidates</li>
                <li>Generate interview questions</li>
                <li>Answer your HR queries</li>
            </ul>
            <p class="welcome-hint">Start by uploading resumes on the left →</p>
        </div>
    `;
}

// Utility Functions
function formatMessage(text) {
    // Convert markdown-style formatting
    text = escapeHtml(text);
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    text = text.replace(/\n/g, '<br>');
    return text;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function getCurrentTime() {
    const now = new Date();
    return now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
}

function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function updateStats() {
    resumeCount.textContent = uploadedResumes.length;
}

function enableButtons() {
    analyzeBtn.disabled = false;
    scoreBtn.disabled = false;
    rankBtn.disabled = false;
}

function disableButtons() {
    analyzeBtn.disabled = true;
    scoreBtn.disabled = true;
    rankBtn.disabled = true;
}

function showLoading(text = 'Processing...') {
    loadingText.textContent = text;
    loadingOverlay.classList.add('active');
}

function hideLoading() {
    loadingOverlay.classList.remove('active');
}

// Auto-update stats periodically
setInterval(async () => {
    try {
        const response = await fetch('/api/summary');
        const data = await response.json();
        if (response.ok) {
            resumeCount.textContent = data.total_resumes;
            analyzedCount.textContent = data.analyzed;
            if (data.job_role && data.job_role !== 'Not specified') {
                currentRole.textContent = data.job_role;
                currentJobRole = data.job_role;
            }
        }
    } catch (error) {
        console.error('Failed to update stats:', error);
    }
}, 5000); // Update every 5 seconds