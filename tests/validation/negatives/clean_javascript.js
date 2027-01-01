/**
 * Test file with clean JavaScript code (no security issues).
 * Expected: Should NOT detect any security vulnerabilities.
 */

// Secure DOM manipulation
function secureDOMManipulation() {
    const userInput = document.getElementById('userInput').value;
    
    // Safe text content assignment (no XSS)
    document.getElementById('output').textContent = userInput;
    
    // Safe attribute assignment
    const img = document.createElement('img');
    img.alt = userInput; // Safe for alt attribute
    img.title = userInput; // Safe for title attribute
    
    // Safe HTML construction with sanitization
    const sanitizedInput = sanitizeHTML(userInput);
    const container = document.querySelector('.container');
    container.innerHTML = `<div class="user-message">${sanitizedInput}</div>`;
}

// HTML sanitization function
function sanitizeHTML(input) {
    const div = document.createElement('div');
    div.textContent = input;
    return div.innerHTML;
}

// Secure event handling
function secureEventHandler() {
    const userInput = document.getElementById('userInput').value;
    const button = document.getElementById('button');
    
    // Safe event handler assignment
    button.addEventListener('click', function() {
        processUserInput(userInput);
    });
    
    // Another safe pattern
    button.onclick = function() {
        processUserInput(userInput);
    };
}

// Secure URL handling
function secureURLHandling() {
    const userInput = document.getElementById('urlInput').value;
    
    // Validate URL before using
    if (isValidURL(userInput)) {
        // Safe redirect
        window.location.href = userInput;
    } else {
        console.error('Invalid URL provided');
    }
}

// URL validation
function isValidURL(url) {
    try {
        new URL(url);
        return true;
    } catch {
        return false;
    }
}

// Secure JSON handling
function secureJSONHandling() {
    const userData = document.getElementById('dataInput').value;
    
    try {
        // Validate JSON before parsing
        const parsed = JSON.parse(userData);
        
        // Validate parsed data structure
        if (isValidUserData(parsed)) {
            processUserData(parsed);
        } else {
            console.error('Invalid user data structure');
        }
    } catch (error) {
        console.error('Invalid JSON data');
    }
}

// Data validation
function isValidUserData(data) {
    return data && 
           typeof data === 'object' && 
           typeof data.name === 'string' && 
           typeof data.email === 'string';
}

// Secure API calls
function secureAPICall(endpoint, data) {
    // Validate endpoint
    if (!endpoint || typeof endpoint !== 'string') {
        throw new Error('Invalid endpoint');
    }
    
    // Validate data
    if (!data || typeof data !== 'object') {
        throw new Error('Invalid data');
    }
    
    // Make secure API call
    return fetch(endpoint, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${getAuthToken()}`
        },
        body: JSON.stringify(data)
    });
}

// Secure authentication
function getAuthToken() {
    // Get token from secure storage
    return localStorage.getItem('auth_token') || sessionStorage.getItem('auth_token');
}

// Secure file handling
function secureFileUpload(file) {
    // Validate file
    if (!file || !(file instanceof File)) {
        throw new Error('Invalid file');
    }
    
    // Check file size
    const maxSize = 10 * 1024 * 1024; // 10MB
    if (file.size > maxSize) {
        throw new Error('File too large');
    }
    
    // Check file type
    const allowedTypes = ['image/jpeg', 'image/png', 'image/gif'];
    if (!allowedTypes.includes(file.type)) {
        throw new Error('Invalid file type');
    }
    
    // Process file securely
    const formData = new FormData();
    formData.append('file', file);
    
    return fetch('/upload', {
        method: 'POST',
        body: formData
    });
}

// Secure error handling
function secureErrorHandling(operation) {
    try {
        // Some operation
        return operation();
    } catch (error) {
        // Log error without sensitive information
        console.error(`Operation failed: ${error.message}`);
        
        // Return generic error
        return {
            error: 'Operation failed',
            operation: operation.name || 'unknown'
        };
    }
}

// Secure configuration
function secureConfig() {
    // Load configuration from environment or secure source
    const config = {
        apiEndpoint: process.env.API_ENDPOINT || 'https://api.example.com',
        maxRetries: parseInt(process.env.MAX_RETRIES) || 3,
        timeout: parseInt(process.env.TIMEOUT) || 5000
    };
    
    // Validate configuration
    if (!config.apiEndpoint || !config.apiEndpoint.startsWith('https://')) {
        throw new Error('Invalid API endpoint configuration');
    }
    
    return config;
}

// Secure session management
function secureSessionManagement() {
    // Generate secure session ID
    const sessionId = generateSecureId();
    
    // Store session securely
    sessionStorage.setItem('session_id', sessionId);
    
    // Set session expiration
    setTimeout(() => {
        sessionStorage.removeItem('session_id');
    }, 3600000); // 1 hour
    
    return sessionId;
}

// Secure ID generation
function generateSecureId() {
    const array = new Uint8Array(16);
    crypto.getRandomValues(array);
    return Array.from(array, byte => byte.toString(16).padStart(2, '0')).join('');
}

// Secure data processing
function secureDataProcessing(userInput) {
    // Validate input
    if (typeof userInput !== 'string') {
        throw new Error('Invalid input type');
    }
    
    // Sanitize input
    const sanitized = userInput
        .replace(/[<>]/g, '')
        .trim()
        .substring(0, 1000); // Limit length
    
    // Process sanitized data
    return processData(sanitized);
}

// Helper function
function processData(data) {
    // Process the sanitized data
    return data.toUpperCase();
}

// Secure logging
function secureLogging(message, level = 'info') {
    // Sanitize message
    const sanitizedMessage = message.replace(/[<>]/g, '');
    
    // Log based on level
    switch (level) {
        case 'error':
            console.error(sanitizedMessage);
            break;
        case 'warn':
            console.warn(sanitizedMessage);
            break;
        default:
            console.log(sanitizedMessage);
    }
}

// Example usage
document.addEventListener('DOMContentLoaded', function() {
    // Initialize secure components
    try {
        const config = secureConfig();
        const sessionId = secureSessionManagement();
        
        secureLogging('Application initialized successfully');
        console.log('Configuration loaded:', config);
        console.log('Session ID:', sessionId);
        
    } catch (error) {
        secureErrorHandling(() => {
            throw error;
        });
    }
});
