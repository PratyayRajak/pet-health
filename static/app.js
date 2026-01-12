// Pet Health QA System - Frontend JavaScript

// API Base URL
const API_BASE = window.location.origin;

// DOM Elements
const queryInput = document.getElementById('queryInput');
const submitBtn = document.getElementById('submitBtn');
const showExplanationCheckbox = document.getElementById('showExplanation');
const responseSection = document.getElementById('responseSection');
const riskBadge = document.getElementById('riskBadge');
const responseText = document.getElementById('responseText');
const disclaimerText = document.getElementById('disclaimerText');
const explanationSection = document.getElementById('explanationSection');
const statusDot = document.getElementById('statusDot');
const statusText = document.getElementById('statusText');

// Example lists
const examplesGeneral = document.getElementById('examplesGeneral');
const examplesModerate = document.getElementById('examplesModerate');
const examplesUrgent = document.getElementById('examplesUrgent');

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    checkSystemHealth();
    loadExamples();
    setupEventListeners();
});

// Check system health
async function checkSystemHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();

        if (data.status === 'healthy') {
            statusDot.classList.add('healthy');
            statusText.textContent = 'System Online';
        } else {
            statusDot.classList.add('error');
            statusText.textContent = 'System Error';
        }
    } catch (error) {
        console.error('Health check failed:', error);
        statusDot.classList.add('error');
        statusText.textContent = 'Connection Error';
    }
}

// Load example queries
async function loadExamples() {
    try {
        const response = await fetch(`${API_BASE}/api/examples`);
        const examples = await response.json();

        // Populate general examples
        examples.general_information.forEach(example => {
            const li = document.createElement('li');
            li.textContent = example;
            li.addEventListener('click', () => fillQuery(example));
            examplesGeneral.appendChild(li);
        });

        // Populate moderate examples
        examples.professional_consultation.forEach(example => {
            const li = document.createElement('li');
            li.textContent = example;
            li.addEventListener('click', () => fillQuery(example));
            examplesModerate.appendChild(li);
        });

        // Populate urgent examples
        examples.potentially_urgent.forEach(example => {
            const li = document.createElement('li');
            li.textContent = example;
            li.addEventListener('click', () => fillQuery(example));
            examplesUrgent.appendChild(li);
        });
    } catch (error) {
        console.error('Failed to load examples:', error);
    }
}

// Fill query input with example
function fillQuery(text) {
    queryInput.value = text;
    queryInput.focus();
    // Scroll to input
    queryInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

// Setup event listeners
function setupEventListeners() {
    submitBtn.addEventListener('click', handleSubmit);
    queryInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && e.ctrlKey) {
            handleSubmit();
        }
    });
}

// Handle form submission
async function handleSubmit() {
    const query = queryInput.value.trim();

    if (!query) {
        alert('Please enter a question about pet health.');
        return;
    }

    // Show loading state
    setLoadingState(true);
    hideResponse();

    try {
        const response = await fetch(`${API_BASE}/api/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                query: query,
                include_explanation: showExplanationCheckbox.checked
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to process query');
        }

        const data = await response.json();
        displayResponse(data);

    } catch (error) {
        console.error('Error:', error);
        alert(`Error: ${error.message}`);
    } finally {
        setLoadingState(false);
    }
}

// Set loading state
function setLoadingState(isLoading) {
    if (isLoading) {
        submitBtn.disabled = true;
        submitBtn.querySelector('.btn-text').style.display = 'none';
        submitBtn.querySelector('.btn-loader').style.display = 'flex';
    } else {
        submitBtn.disabled = false;
        submitBtn.querySelector('.btn-text').style.display = 'inline';
        submitBtn.querySelector('.btn-loader').style.display = 'none';
    }
}

// Hide response section
function hideResponse() {
    responseSection.style.display = 'none';
}

// Display response
function displayResponse(data) {
    // Set risk badge
    riskBadge.textContent = data.risk_display;
    riskBadge.className = `risk-badge ${data.risk_color}`;

    // Set response text
    responseText.textContent = data.primary_response;

    // Set disclaimer
    disclaimerText.textContent = data.safety_disclaimer;

    // Handle explanation
    if (data.explanation) {
        displayExplanation(data.explanation);
        explanationSection.style.display = 'block';
    } else {
        explanationSection.style.display = 'none';
    }

    // Show response section
    responseSection.style.display = 'block';

    // Scroll to response
    responseSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Display explanation
function displayExplanation(explanation) {
    // Display keywords
    const keywordsList = document.getElementById('keywords');
    keywordsList.innerHTML = '';
    explanation.detected_keywords.forEach(keyword => {
        const tag = document.createElement('span');
        tag.className = 'keyword-tag';
        tag.textContent = keyword;
        keywordsList.appendChild(tag);
    });

    // Display reasoning
    document.getElementById('reasoning').textContent = explanation.risk_reasoning;

    // Display severity
    document.getElementById('severity').textContent = explanation.matched_severity;

    // Display confidence notes if present
    const confidenceSection = document.getElementById('confidenceSection');
    if (explanation.confidence_notes) {
        document.getElementById('confidenceNotes').textContent = explanation.confidence_notes;
        confidenceSection.style.display = 'block';
    } else {
        confidenceSection.style.display = 'none';
    }
}

// Utility function to format text
function formatText(text) {
    // Replace newlines with <br> for HTML display
    return text.replace(/\n/g, '<br>');
}

// Auto-resize textarea
queryInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = (this.scrollHeight) + 'px';
});
