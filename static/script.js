/**
 * Professional Hash Cracker - Frontend JavaScript
 * Handles all user interactions and API communications for the hash cracking tool
 */

document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements - Hash Generator
    const generateBtn = document.getElementById('generateBtn');
    const plaintextInput = document.getElementById('plaintext');
    const hashResults = document.getElementById('hashResults');
    
    // DOM Elements - Dictionary Attack
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const targetHashInput = document.getElementById('targetHash');
    const hashTypeSelect = document.getElementById('hashType');
    const threadSlider = document.getElementById('numThreads');
    const threadCountDisplay = document.getElementById('threadCount');
    const wordlistFileInput = document.getElementById('wordlistFile');
    
    // DOM Elements - Progress Monitor
    const hashesTestedDisplay = document.getElementById('hashesTested');
    const hashesPerSecondDisplay = document.getElementById('hashesPerSecond');
    const progressPercentDisplay = document.getElementById('progressPercent');
    const elapsedTimeDisplay = document.getElementById('elapsedTime');
    const currentPasswordDisplay = document.getElementById('currentPassword');
    const remainingTimeDisplay = document.getElementById('remainingTime');
    const chunkCountDisplay = document.getElementById('chunkCount');
    const progressBar = document.getElementById('progressBar');
    
    // DOM Elements - Result
    const resultSection = document.getElementById('resultSection');
    const resultContent = document.getElementById('resultContent');
    
    // Global state
    let statusInterval = null;
    let isCracking = false;
    
    /**
     * Hash Generator Functions
     */
    
    /**
     * Generate hashes for the input plaintext
     */
    async function generateHashes() {
        const plaintext = plaintextInput.value.trim();
        
        if (!plaintext) {
            showError('Please enter some text to hash');
            return;
        }
        
        try {
            generateBtn.disabled = true;
            generateBtn.innerHTML = '<span class="spinner"></span>Generating...';
            
            const response = await fetch('/api/test-hash', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ plaintext }),
            });
            
            const data = await response.json();
            
            if (data.error) {
                showError(data.error);
                return;
            }
            
            displayHashResults(data.hashes);
            
        } catch (error) {
            showError('Failed to generate hashes: ' + error.message);
        } finally {
            generateBtn.disabled = false;
            generateBtn.textContent = 'Generate Hashes';
        }
    }
    
    /**
     * Display generated hash results
     * @param {Object} hashes - Object containing hash type to value mappings
     */
    function displayHashResults(hashes) {
        // Update hash values
        document.getElementById('md5Hash').textContent = hashes.md5;
        document.getElementById('sha1Hash').textContent = hashes.sha1;
        document.getElementById('sha256Hash').textContent = hashes.sha256;
        document.getElementById('sha512Hash').textContent = hashes.sha512;
        document.getElementById('ntlmHash').textContent = hashes.ntlm;
        document.getElementById('md4Hash').textContent = hashes.md4;
        
        // Show results section
        hashResults.classList.remove('hidden');
        hashResults.classList.add('fade-in');
        
        // Add copy functionality
        addCopyButtons();
    }
    
    /**
     * Add copy buttons to hash results
     */
    function addCopyButtons() {
        const hashItems = document.querySelectorAll('.hash-item');
        hashItems.forEach(item => {
            // Remove existing copy buttons
            const existingBtn = item.querySelector('.copy-btn');
            if (existingBtn) existingBtn.remove();
            
            const hashValue = item.querySelector('.hash-value');
            const copyBtn = document.createElement('button');
            copyBtn.className = 'copy-btn';
            copyBtn.textContent = 'Copy';
            copyBtn.addEventListener('click', () => {
                navigator.clipboard.writeText(hashValue.textContent)
                    .then(() => {
                        copyBtn.textContent = 'Copied!';
                        setTimeout(() => {
                            copyBtn.textContent = 'Copy';
                        }, 2000);
                    })
                    .catch(err => {
                        console.error('Failed to copy: ', err);
                    });
            });
            item.appendChild(copyBtn);
        });
    }
    
    /**
     * Dictionary Attack Functions
     */
    
    /**
     * Start the dictionary attack
     */
    async function startAttack() {
        const targetHash = targetHashInput.value.trim();
        const hashType = hashTypeSelect.value;
        const numThreads = threadSlider.value;
        const wordlistFile = wordlistFileInput.files[0];
        
        // Validate inputs
        if (!targetHash) {
            showError('Please enter a target hash');
            return;
        }
        
        if (!wordlistFile) {
            showError('Please select a wordlist file');
            return;
        }
        
        // Create form data for file upload
        const formData = new FormData();
        formData.append('target_hash', targetHash);
        formData.append('hash_type', hashType);
        formData.append('num_threads', numThreads);
        formData.append('wordlist', wordlistFile);
        
        try {
            startBtn.disabled = true;
            stopBtn.disabled = false;
            startBtn.innerHTML = '<span class="spinner"></span>Starting...';
            
            const response = await fetch('/api/start-cracking', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.error) {
                showError(data.error);
                resetAttackButtons();
                return;
            }
            
            isCracking = true;
            startBtn.innerHTML = 'Running...';
            startProgressMonitoring();
            
        } catch (error) {
            showError('Failed to start attack: ' + error.message);
            resetAttackButtons();
        }
    }
    
    /**
     * Stop the dictionary attack
     */
    async function stopAttack() {
        try {
            stopBtn.disabled = true;
            stopBtn.innerHTML = '<span class="spinner"></span>Stopping...';
            
            const response = await fetch('/api/stop', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const data = await response.json();
            
            if (data.error) {
                showError(data.error);
                return;
            }
            
            isCracking = false;
            stopProgressMonitoring();
            resetAttackButtons();
            
        } catch (error) {
            showError('Failed to stop attack: ' + error.message);
        }
    }
    
    /**
     * Reset attack buttons to initial state
     */
    function resetAttackButtons() {
        startBtn.disabled = false;
        stopBtn.disabled = true;
        startBtn.textContent = 'Start Attack';
        stopBtn.textContent = 'Stop Attack';
    }
    
    /**
     * Progress Monitoring Functions
     */
    
    /**
     * Start monitoring attack progress
     */
    function startProgressMonitoring() {
        // Clear any existing interval
        if (statusInterval) {
            clearInterval(statusInterval);
        }
        
        // Update progress every 0.5 seconds for real-time updates
        statusInterval = setInterval(updateProgress, 500);
    }
    
    /**
     * Stop monitoring attack progress
     */
    function stopProgressMonitoring() {
        if (statusInterval) {
            clearInterval(statusInterval);
            statusInterval = null;
        }
    }
    
    /**
     * Update progress display from API
     */
    async function updateProgress() {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();
            
            // Update progress display
            hashesTestedDisplay.textContent = formatNumber(data.progress.hashes_tested);
            hashesPerSecondDisplay.textContent = formatNumber(data.progress.hashes_per_second) + '/s';
            progressPercentDisplay.textContent = data.progress.progress_percent + '%';
            elapsedTimeDisplay.textContent = data.progress.elapsed_time + 's';
            
            // Update enhanced real-time metrics
            if (data.progress.current_password) {
                document.getElementById('currentPassword').textContent = data.progress.current_password;
            }
            
            if (data.progress.remaining_time) {
                document.getElementById('remainingTime').textContent = formatTime(data.progress.remaining_time);
            }
            
            if (data.progress.chunks_processed !== undefined) {
                document.getElementById('chunkCount').textContent = data.progress.chunks_processed;
            }
            
            // Update progress bar
            progressBar.style.width = data.progress.progress_percent + '%';
            
            // Check if attack is complete
            if (!data.running && isCracking) {
                isCracking = false;
                stopProgressMonitoring();
                resetAttackButtons();
                
                // Display result
                if (data.result) {
                    displayResult('success', `Password found: <strong>${data.result}</strong>`);
                } else {
                    displayResult('error', 'Password not found in wordlist');
                }
            }
            
        } catch (error) {
            console.error('Failed to update progress:', error);
        }
    }
    
    /**
     * Display result of the attack
     * @param {string} type - 'success' or 'error'
     * @param {string} message - Result message
     */
    function displayResult(type, message) {
        resultContent.innerHTML = message;
        resultContent.className = `result-content ${type}`;
        resultSection.classList.remove('hidden');
        resultSection.classList.add('fade-in');
        
        if (type === 'success') {
            resultContent.classList.add('success-animation');
        }
    }
    
    /**
     * Utility Functions
     */
    
    /**
     * Format numbers with commas for readability
     * @param {number} num - Number to format
     * @returns {string} Formatted number string
     */
    function formatNumber(num) {
        return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    }
    
    /**
     * Show error message to user
     * @param {string} message - Error message to display
     */
    /**
     * Format time in human-readable format
     * @param {number} seconds - Time in seconds
     * @returns {string} Formatted time string
     */
    function formatTime(seconds) {
        if (seconds < 60) {
            return seconds.toFixed(1) + 's';
        } else if (seconds < 3600) {
            const mins = Math.floor(seconds / 60);
            const secs = Math.floor(seconds % 60);
            return mins + 'm ' + secs + 's';
        } else {
            const hours = Math.floor(seconds / 3600);
            const mins = Math.floor((seconds % 3600) / 60);
            return hours + 'h ' + mins + 'm';
        }
    }

function showError(message) {
        // Create error element
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.textContent = message;
        
        // Insert after the main content
        const mainContent = document.querySelector('.main-content');
        mainContent.parentNode.insertBefore(errorDiv, mainContent.nextSibling);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (errorDiv.parentNode) {
                errorDiv.parentNode.removeChild(errorDiv);
            }
        }, 5000);
    }
    
    /**
     * Event Listeners
     */
    
    // Hash generator
    generateBtn.addEventListener('click', generateHashes);
    plaintextInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            generateHashes();
        }
    });
    
    // Dictionary attack
    startBtn.addEventListener('click', startAttack);
    stopBtn.addEventListener('click', stopAttack);
    
    // Thread count slider
    threadSlider.addEventListener('input', () => {
        threadCountDisplay.textContent = threadSlider.value;
    });
    
    // File input validation
    wordlistFileInput.addEventListener('change', () => {
        const file = wordlistFileInput.files[0];
        if (file) {
            // Check file size (500MB limit)
            if (file.size > 500 * 1024 * 1024) {
                showError('File size exceeds 500MB limit');
                wordlistFileInput.value = '';
            }
        }
    });
    
    // Cleanup on page unload
    window.addEventListener('beforeunload', () => {
        if (isCracking) {
            stopAttack();
        }
    });
});