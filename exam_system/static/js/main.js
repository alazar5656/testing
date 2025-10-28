// Main JavaScript file for Online Examination System

// Global variables
let examTimer = null;
let examTimeLeft = 0;
let currentQuestion = 0;
let answers = {};
let autoSaveInterval = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeComponents();
    initializeExamInterface();
    initializeFormValidation();
    initializeTooltips();
    initializeModals();
});

// Initialize common components
function initializeComponents() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Initialize alerts auto-dismiss
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            if (alert.classList.contains('alert-dismissible')) {
                const bsAlert = new bootstrap.Alert(alert);
                setTimeout(() => bsAlert.close(), 5000);
            }
        });
    }, 100);
}

// Exam Interface Functions
function initializeExamInterface() {
    const examContainer = document.getElementById('exam-container');
    if (!examContainer) return;

    // Initialize exam timer
    const timerElement = document.getElementById('exam-timer');
    if (timerElement) {
        examTimeLeft = parseInt(timerElement.dataset.timeLeft) * 60; // Convert to seconds
        startExamTimer();
    }

    // Initialize question navigation
    initializeQuestionNavigation();

    // Initialize auto-save
    startAutoSave();

    // Initialize choice selection
    initializeChoiceSelection();

    // Prevent form submission on page refresh
    window.addEventListener('beforeunload', function(e) {
        if (examContainer && examTimeLeft > 0) {
            const message = 'You have an ongoing exam. Are you sure you want to leave?';
            e.returnValue = message;
            return message;
        }
    });
}

function startExamTimer() {
    const timerElement = document.getElementById('exam-timer');
    if (!timerElement) return;

    examTimer = setInterval(function() {
        examTimeLeft--;
        
        const hours = Math.floor(examTimeLeft / 3600);
        const minutes = Math.floor((examTimeLeft % 3600) / 60);
        const seconds = examTimeLeft % 60;
        
        const timeString = `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        timerElement.innerHTML = `<i class="fas fa-clock"></i> Time Left: ${timeString}`;
        
        // Change color when time is running low
        if (examTimeLeft <= 300) { // 5 minutes
            timerElement.classList.add('bg-danger');
            timerElement.classList.remove('bg-warning');
        } else if (examTimeLeft <= 900) { // 15 minutes
            timerElement.classList.add('bg-warning');
            timerElement.classList.remove('bg-danger');
        }
        
        if (examTimeLeft <= 0) {
            clearInterval(examTimer);
            autoSubmitExam();
        }
    }, 1000);
}

function autoSubmitExam() {
    showAlert('Time is up! Your exam is being submitted automatically.', 'warning');
    setTimeout(function() {
        document.getElementById('exam-form').submit();
    }, 2000);
}

function initializeQuestionNavigation() {
    const questionPills = document.querySelectorAll('.question-pill');
    questionPills.forEach(function(pill, index) {
        pill.addEventListener('click', function(e) {
            e.preventDefault();
            navigateToQuestion(index);
        });
    });

    // Initialize next/previous buttons
    const nextBtn = document.getElementById('next-question');
    const prevBtn = document.getElementById('prev-question');
    
    if (nextBtn) {
        nextBtn.addEventListener('click', function() {
            navigateToQuestion(currentQuestion + 1);
        });
    }
    
    if (prevBtn) {
        prevBtn.addEventListener('click', function() {
            navigateToQuestion(currentQuestion - 1);
        });
    }
}

function navigateToQuestion(questionIndex) {
    const questions = document.querySelectorAll('.question-card');
    const pills = document.querySelectorAll('.question-pill');
    
    if (questionIndex < 0 || questionIndex >= questions.length) return;
    
    // Hide current question
    questions[currentQuestion].style.display = 'none';
    pills[currentQuestion].classList.remove('current');
    
    // Show new question
    currentQuestion = questionIndex;
    questions[currentQuestion].style.display = 'block';
    pills[currentQuestion].classList.add('current');
    
    // Update navigation buttons
    const nextBtn = document.getElementById('next-question');
    const prevBtn = document.getElementById('prev-question');
    
    if (prevBtn) {
        prevBtn.disabled = currentQuestion === 0;
    }
    
    if (nextBtn) {
        nextBtn.disabled = currentQuestion === questions.length - 1;
        if (currentQuestion === questions.length - 1) {
            nextBtn.textContent = 'Submit Exam';
            nextBtn.classList.add('btn-danger');
            nextBtn.classList.remove('btn-primary');
        } else {
            nextBtn.textContent = 'Next Question';
            nextBtn.classList.add('btn-primary');
            nextBtn.classList.remove('btn-danger');
        }
    }
    
    // Scroll to top
    window.scrollTo(0, 0);
}

function initializeChoiceSelection() {
    const choices = document.querySelectorAll('.choice-option');
    choices.forEach(function(choice) {
        choice.addEventListener('click', function() {
            const questionId = this.dataset.questionId;
            const choiceId = this.dataset.choiceId;
            
            // Remove selection from other choices in the same question
            const questionChoices = document.querySelectorAll(`[data-question-id="${questionId}"]`);
            questionChoices.forEach(function(qChoice) {
                qChoice.classList.remove('selected');
            });
            
            // Select this choice
            this.classList.add('selected');
            
            // Update the radio button
            const radioButton = this.querySelector('input[type="radio"]');
            if (radioButton) {
                radioButton.checked = true;
            }
            
            // Mark question as answered
            markQuestionAnswered(questionId);
            
            // Save answer
            saveAnswer(questionId, choiceId);
        });
    });
}

function markQuestionAnswered(questionId) {
    const pill = document.querySelector(`.question-pill[data-question-id="${questionId}"]`);
    if (pill) {
        pill.classList.add('answered');
    }
}

function saveAnswer(questionId, choiceId) {
    answers[questionId] = choiceId;
    
    // You can add AJAX call here to save answer to server
    // saveAnswerToServer(questionId, choiceId);
}

function startAutoSave() {
    autoSaveInterval = setInterval(function() {
        if (Object.keys(answers).length > 0) {
            // Auto-save answers to server
            console.log('Auto-saving answers...', answers);
        }
    }, 30000); // Save every 30 seconds
}

// Form Validation
function initializeFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
                
                // Focus on first invalid field
                const firstInvalidField = form.querySelector(':invalid');
                if (firstInvalidField) {
                    firstInvalidField.focus();
                    showAlert('Please fill in all required fields correctly.', 'danger');
                }
            }
            form.classList.add('was-validated');
        });
    });
}

function initializeTooltips() {
    // Custom tooltip initialization for specific elements
    const examCards = document.querySelectorAll('.exam-card');
    examCards.forEach(function(card) {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
}

function initializeModals() {
    // Confirm delete modals
    const deleteButtons = document.querySelectorAll('.btn-delete');
    deleteButtons.forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const itemName = this.dataset.itemName || 'this item';
            const deleteUrl = this.href;
            
            showConfirmModal(
                'Confirm Delete',
                `Are you sure you want to delete ${itemName}? This action cannot be undone.`,
                function() {
                    window.location.href = deleteUrl;
                }
            );
        });
    });
}

// Utility Functions
function showAlert(message, type = 'info', duration = 5000) {
    const alertContainer = document.getElementById('alert-container') || document.body;
    const alertId = 'alert-' + Date.now();
    
    const alertHTML = `
        <div id="${alertId}" class="alert alert-${type} alert-dismissible fade show" role="alert">
            <i class="fas fa-${getAlertIcon(type)}"></i> ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    alertContainer.insertAdjacentHTML('afterbegin', alertHTML);
    
    // Auto-dismiss after duration
    setTimeout(function() {
        const alert = document.getElementById(alertId);
        if (alert) {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }
    }, duration);
}

function getAlertIcon(type) {
    const icons = {
        'success': 'check-circle',
        'danger': 'exclamation-triangle',
        'warning': 'exclamation-circle',
        'info': 'info-circle'
    };
    return icons[type] || 'info-circle';
}

function showConfirmModal(title, message, onConfirm, onCancel = null) {
    const modalId = 'confirm-modal-' + Date.now();
    const modalHTML = `
        <div class="modal fade" id="${modalId}" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">${title}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <p>${message}</p>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                        <button type="button" class="btn btn-danger" id="confirm-btn">Confirm</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    const modal = new bootstrap.Modal(document.getElementById(modalId));
    const confirmBtn = document.getElementById('confirm-btn');
    
    confirmBtn.addEventListener('click', function() {
        modal.hide();
        if (onConfirm) onConfirm();
    });
    
    modal.show();
    
    // Remove modal from DOM after hiding
    document.getElementById(modalId).addEventListener('hidden.bs.modal', function() {
        this.remove();
    });
}

function showLoadingSpinner(element) {
    const originalContent = element.innerHTML;
    element.innerHTML = '<span class="loading-spinner"></span> Loading...';
    element.disabled = true;
    
    return function() {
        element.innerHTML = originalContent;
        element.disabled = false;
    };
}

function formatTime(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
        return `${hours}h ${minutes}m ${secs}s`;
    } else if (minutes > 0) {
        return `${minutes}m ${secs}s`;
    } else {
        return `${secs}s`;
    }
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showAlert('Copied to clipboard!', 'success', 2000);
    }).catch(function() {
        showAlert('Failed to copy to clipboard', 'danger', 2000);
    });
}

// Chart.js integration for statistics
function createChart(canvasId, type, data, options = {}) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    
    return new Chart(ctx, {
        type: type,
        data: data,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            ...options
        }
    });
}

// Export functions for use in templates
window.ExamSystem = {
    showAlert,
    showConfirmModal,
    showLoadingSpinner,
    formatTime,
    copyToClipboard,
    createChart,
    navigateToQuestion,
    saveAnswer
};