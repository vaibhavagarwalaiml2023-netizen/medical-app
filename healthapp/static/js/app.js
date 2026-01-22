/**
 * Free Trial Timer & Subscription Logic
 * Handles the first-day free access countdown
 */

class TrialTimer {
    constructor() {
        this.timerElement = document.getElementById('trial-timer');
        this.updateInterval = null;
    }

    /**
     * Initialize the timer from server data
     */
    async init() {
        try {
            const response = await fetch('/api/check-free-trial/');
            const data = await response.json();
            
            if (data.is_trial_available) {
                this.startTimer(data.time_remaining);
            } else {
                this.showPaywallMessage();
            }
        } catch (error) {
            console.error('Error initializing trial timer:', error);
        }
    }

    /**
     * Start countdown timer
     * @param {number} secondsRemaining - Seconds left in free trial
     */
    startTimer(secondsRemaining) {
        if (this.updateInterval) {
            clearInterval(this.updateInterval);
        }

        this.updateDisplay(secondsRemaining);

        this.updateInterval = setInterval(() => {
            secondsRemaining--;
            
            if (secondsRemaining <= 0) {
                clearInterval(this.updateInterval);
                this.handleTrialExpired();
            } else {
                this.updateDisplay(secondsRemaining);
            }
        }, 1000);
    }

    /**
     * Update the timer display
     */
    updateDisplay(seconds) {
        if (!this.timerElement) return;

        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor((seconds % 3600) / 60);
        const secs = seconds % 60;

        const formattedTime = `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
        
        this.timerElement.textContent = formattedTime;
        
        // Add warning class when time is running out (less than 1 hour)
        if (seconds < 3600) {
            this.timerElement.classList.add('text-danger', 'font-weight-bold');
        }
    }

    /**
     * Handle when trial expires
     */
    handleTrialExpired() {
        if (this.timerElement) {
            this.timerElement.textContent = 'Expired';
            this.timerElement.classList.add('text-danger');
        }
        this.showPaywallMessage();
    }

    /**
     * Show paywall message
     */
    showPaywallMessage() {
        const paywallDiv = document.getElementById('trial-expired-paywall');
        if (paywallDiv) {
            paywallDiv.style.display = 'block';
        }
    }
}

/**
 * Subscription Status Manager
 */
class SubscriptionManager {
    async checkStatus() {
        try {
            const response = await fetch('/api/subscription-status/');
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Error checking subscription status:', error);
            return null;
        }
    }

    /**
     * Display subscription banner
     */
    async displaySubscriptionBanner() {
        const status = await this.checkStatus();
        if (!status) return;

        const bannerElement = document.getElementById('subscription-banner');
        if (!bannerElement) return;

        let bannerHTML = '';
        
        if (status.is_free_trial_available) {
            bannerHTML = `
                <div class="alert alert-info alert-dismissible fade show" role="alert">
                    <strong>🎉 Free Trial Active!</strong> Your free trial expires in <span id="trial-countdown"></span>
                    <a href="/payment/" class="btn btn-sm btn-primary ml-2">Upgrade Now</a>
                    <button type="button" class="close" data-dismiss="alert" aria-label="Close">
                        <span aria-hidden="true">&times;</span>
                    </button>
                </div>
            `;
        } else if (status.tier !== 'free') {
            bannerHTML = `
                <div class="alert alert-success alert-dismissible fade show" role="alert">
                    <strong>✓ Subscription Active</strong> - ${status.tier.charAt(0).toUpperCase() + status.tier.slice(1)}
                    ${status.days_remaining ? `(${status.days_remaining} days remaining)` : ''}
                    <button type="button" class="close" data-dismiss="alert" aria-label="Close">
                        <span aria-hidden="true">&times;</span>
                    </button>
                </div>
            `;
        } else {
            bannerHTML = `
                <div class="alert alert-warning alert-dismissible fade show" role="alert">
                    <strong>⏰ Free Trial Expired</strong> - Please upgrade to continue
                    <a href="/payment/" class="btn btn-sm btn-primary ml-2">Choose a Plan</a>
                    <button type="button" class="close" data-dismiss="alert" aria-label="Close">
                        <span aria-hidden="true">&times;</span>
                    </button>
                </div>
            `;
        }

        bannerElement.innerHTML = bannerHTML;
    }
}

/**
 * Questionnaire Form Handler - Multi-step form with validation
 */
class QuestionnaireHandler {
    constructor() {
        this.currentStep = 1;
        this.totalSteps = 3;
        this.formData = new FormData();
    }

    /**
     * Initialize questionnaire form
     */
    init() {
        this.attachEventListeners();
        this.displayStep(this.currentStep);
    }

    /**
     * Attach event listeners to form
     */
    attachEventListeners() {
        const nextButtons = document.querySelectorAll('[data-next-step]');
        const prevButtons = document.querySelectorAll('[data-prev-step]');
        const submitButton = document.getElementById('submit-questionnaire');

        nextButtons.forEach(btn => {
            btn.addEventListener('click', () => this.nextStep());
        });

        prevButtons.forEach(btn => {
            btn.addEventListener('click', () => this.prevStep());
        });

        if (submitButton) {
            submitButton.addEventListener('click', () => this.submitForm());
        }
    }

    /**
     * Display specific step
     */
    displayStep(stepNumber) {
        // Hide all steps
        document.querySelectorAll('[data-step]').forEach(step => {
            step.style.display = 'none';
        });

        // Show current step
        const currentStepElement = document.querySelector(`[data-step="${stepNumber}"]`);
        if (currentStepElement) {
            currentStepElement.style.display = 'block';
        }

        // Update progress bar
        this.updateProgressBar(stepNumber);

        // Update button visibility
        this.updateButtons(stepNumber);
    }

    /**
     * Move to next step
     */
    nextStep() {
        if (this.validateCurrentStep()) {
            this.currentStep++;
            if (this.currentStep > this.totalSteps) {
                this.currentStep = this.totalSteps;
            }
            this.displayStep(this.currentStep);
        }
    }

    /**
     * Move to previous step
     */
    prevStep() {
        this.currentStep--;
        if (this.currentStep < 1) {
            this.currentStep = 1;
        }
        this.displayStep(this.currentStep);
    }

    /**
     * Validate current step
     */
    validateCurrentStep() {
        const currentStepElement = document.querySelector(`[data-step="${this.currentStep}"]`);
        if (!currentStepElement) return false;

        const requiredFields = currentStepElement.querySelectorAll('[required]');
        
        for (let field of requiredFields) {
            if (!field.value || (field.type === 'checkbox' && !field.checked)) {
                field.classList.add('is-invalid');
                this.showError(`Please fill in all required fields`);
                return false;
            }
            field.classList.remove('is-invalid');
        }

        return true;
    }

    /**
     * Update progress bar
     */
    updateProgressBar(stepNumber) {
        const progressBar = document.getElementById('form-progress-bar');
        if (progressBar) {
            const progress = (stepNumber / this.totalSteps) * 100;
            progressBar.style.width = `${progress}%`;
            progressBar.setAttribute('aria-valuenow', progress);
        }
    }

    /**
     * Update button visibility
     */
    updateButtons(stepNumber) {
        const prevButton = document.querySelector('[data-prev-step]');
        const nextButton = document.querySelector('[data-next-step]');
        const submitButton = document.getElementById('submit-questionnaire');

        if (prevButton) {
            prevButton.style.display = stepNumber > 1 ? 'inline-block' : 'none';
        }

        if (nextButton) {
            nextButton.style.display = stepNumber < this.totalSteps ? 'inline-block' : 'none';
        }

        if (submitButton) {
            submitButton.style.display = stepNumber === this.totalSteps ? 'inline-block' : 'none';
        }
    }

    /**
     * Submit questionnaire form
     */
    async submitForm() {
        if (!this.validateCurrentStep()) return;

        const form = document.getElementById('questionnaire-form');
        if (!form) return;

        try {
            const submitButton = document.getElementById('submit-questionnaire');
            submitButton.disabled = true;
            submitButton.innerHTML = '<span class="spinner-border spinner-border-sm mr-2"></span>Submitting...';

            const formData = new FormData(form);
            
            const response = await fetch(form.action, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': this.getCSRFToken()
                }
            });

            if (response.ok) {
                this.showSuccess('Questionnaire submitted! Generating your personalized report...');
                setTimeout(() => {
                    window.location.reload();
                }, 2000);
            } else {
                this.showError('Failed to submit questionnaire. Please try again.');
                submitButton.disabled = false;
                submitButton.innerHTML = 'Submit Questionnaire';
            }
        } catch (error) {
            console.error('Error submitting questionnaire:', error);
            this.showError('An error occurred. Please try again.');
        }
    }

    /**
     * Get CSRF token from cookies
     */
    getCSRFToken() {
        const name = 'csrftoken';
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    /**
     * Show error message
     */
    showError(message) {
        const alertDiv = document.createElement('div');
        alertDiv.className = 'alert alert-danger alert-dismissible fade show';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="close" data-dismiss="alert">
                <span>&times;</span>
            </button>
        `;
        document.querySelector('.form-container').insertBefore(alertDiv, document.querySelector('[data-step="1"]'));
    }

    /**
     * Show success message
     */
    showSuccess(message) {
        const alertDiv = document.createElement('div');
        alertDiv.className = 'alert alert-success alert-dismissible fade show';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="close" data-dismiss="alert">
                <span>&times;</span>
            </button>
        `;
        document.querySelector('.form-container').insertBefore(alertDiv, document.querySelector('[data-step="1"]'));
    }
}

/**
 * AI Report Generator - Handles real-time report generation
 */
class ReportGenerator {
    constructor(questionnaireId) {
        this.questionnaireId = questionnaireId;
        this.pollInterval = 3000; // Poll every 3 seconds
        this.maxAttempts = 60; // Max 3 minutes
        this.attempts = 0;
    }

    /**
     * Start generating report
     */
    async startGeneration() {
        try {
            const response = await fetch('/api/generate-report/', {
                method: 'POST',
                body: new URLSearchParams({
                    'questionnaire_id': this.questionnaireId,
                    'csrfmiddlewaretoken': this.getCSRFToken()
                }),
                headers: {
                    'X-CSRFToken': this.getCSRFToken()
                }
            });

            const data = await response.json();

            if (data.success) {
                this.pollReportStatus(data.report_id);
            } else {
                this.showError('Failed to generate report: ' + data.error);
            }
        } catch (error) {
            console.error('Error starting report generation:', error);
            this.showError('An error occurred while generating your report');
        }
    }

    /**
     * Poll for report completion
     */
    pollReportStatus(reportId) {
        const checkInterval = setInterval(() => {
            this.attempts++;

            if (this.attempts >= this.maxAttempts) {
                clearInterval(checkInterval);
                this.showError('Report generation took too long. Please try again.');
                return;
            }

            // Update loading message
            const progressElement = document.getElementById('generation-progress');
            if (progressElement) {
                const progress = (this.attempts / this.maxAttempts) * 100;
                progressElement.style.width = `${progress}%`;
            }

            // Check if report is ready (in real implementation, poll an API)
            // For now, redirect after a delay
            if (this.attempts > 5) {
                clearInterval(checkInterval);
                window.location.href = `/report/${reportId}/`;
            }
        }, this.pollInterval);
    }

    /**
     * Show error message
     */
    showError(message) {
        const errorDiv = document.getElementById('generation-error');
        if (errorDiv) {
            errorDiv.innerHTML = `<div class="alert alert-danger">${message}</div>`;
        }
    }

    /**
     * Get CSRF token
     */
    getCSRFToken() {
        const name = 'csrftoken';
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
}

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', function() {
    // Initialize trial timer if element exists
    const timerElement = document.getElementById('trial-timer');
    if (timerElement) {
        const timer = new TrialTimer();
        timer.init();
    }

    // Initialize subscription manager
    const subManager = new SubscriptionManager();
    if (document.getElementById('subscription-banner')) {
        subManager.displaySubscriptionBanner();
    }

    // Initialize questionnaire form
    const questionnaireForm = document.getElementById('questionnaire-form');
    if (questionnaireForm) {
        const handler = new QuestionnaireHandler();
        handler.init();
    }

    // Initialize report generator
    const reportGenerator = document.getElementById('report-generator');
    if (reportGenerator) {
        const questionnaireId = reportGenerator.dataset.questionnaireId;
        const generator = new ReportGenerator(questionnaireId);
        generator.startGeneration();
    }
});
