// Configuration - Use mock endpoint for demo
const API_ENDPOINT = 'mock';

class PhishGuardAI {
    constructor() {
        this.urlInput = document.getElementById('urlInput');
        this.scanBtn = document.getElementById('scanBtn');
        this.loadingSection = document.getElementById('loadingSection');
        this.resultsSection = document.getElementById('resultsSection');
        
        this.init();
    }
    
    init() {
        this.initEventListeners();
        this.initAnimations();
        this.initCounters();
    }
    
    initEventListeners() {
        this.scanBtn.addEventListener('click', () => this.scanURL());
        this.urlInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.scanURL();
        });
        
        // Smooth scrolling for navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const target = document.querySelector(link.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({ behavior: 'smooth' });
                }
            });
        });
        
        // Active navigation highlighting
        window.addEventListener('scroll', this.updateActiveNav);
    }
    
    initAnimations() {
        // Intersection Observer for animations
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };
        
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.animationPlayState = 'running';
                }
            });
        }, observerOptions);
        
        // Observe animated elements
        document.querySelectorAll('.feature-card, .stat-card').forEach(el => {
            observer.observe(el);
        });
    }
    
    initCounters() {
        const counters = document.querySelectorAll('.stat-number');
        const observerOptions = {
            threshold: 0.5
        };
        
        const counterObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    this.animateCounter(entry.target);
                    counterObserver.unobserve(entry.target);
                }
            });
        }, observerOptions);
        
        counters.forEach(counter => {
            counterObserver.observe(counter);
        });
    }
    
    animateCounter(element) {
        const target = parseFloat(element.getAttribute('data-target'));
        const duration = 2000;
        const step = target / (duration / 16);
        let current = 0;
        
        const timer = setInterval(() => {
            current += step;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            
            if (target >= 1000000) {
                element.textContent = (current / 1000000).toFixed(1) + 'M';
            } else if (target >= 1000) {
                element.textContent = (current / 1000).toFixed(0) + 'K';
            } else if (target < 1) {
                element.textContent = current.toFixed(1);
            } else {
                element.textContent = Math.floor(current);
            }
        }, 16);
    }
    
    updateActiveNav() {
        const sections = document.querySelectorAll('section[id]');
        const navLinks = document.querySelectorAll('.nav-link');
        
        let current = '';
        sections.forEach(section => {
            const sectionTop = section.offsetTop;
            const sectionHeight = section.clientHeight;
            if (scrollY >= sectionTop - 200) {
                current = section.getAttribute('id');
            }
        });
        
        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === `#${current}`) {
                link.classList.add('active');
            }
        });
    }
    
    async scanURL() {
        const url = this.urlInput.value.trim();
        
        if (!this.validateURL(url)) {
            this.showError('Please enter a valid URL (e.g., https://example.com)');
            return;
        }
        
        this.showLoading();
        
        try {
            const result = await this.callAPI(url);
            this.showResult(result);
        } catch (error) {
            console.error('Scan error:', error);
            this.showError('Failed to analyze URL. Please try again.');
        }
    }
    
    validateURL(url) {
        try {
            new URL(url);
            return true;
        } catch {
            return false;
        }
    }
    
    async callAPI(url) {
        // Mock API response for demo
        await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate API delay
        
        // Simple phishing detection logic
        const isPhishing = url.includes('suspicious') || url.includes('phishing') || 
                          url.includes('.tk') || url.includes('@') || 
                          /\d+\.\d+\.\d+\.\d+/.test(url) || !url.startsWith('https');
        
        const reasons = [];
        const details = [];
        
        if (isPhishing) {
            if (url.includes('@')) {
                reasons.push('Contains @ symbol in URL');
                details.push('@ symbol often used in phishing URLs to deceive users');
            }
            if (/\d+\.\d+\.\d+\.\d+/.test(url)) {
                reasons.push('Uses IP address instead of domain');
                details.push('Legitimate sites use domain names, not IP addresses');
            }
            if (url.includes('.tk') || url.includes('.ml')) {
                reasons.push('Uses suspicious TLD');
                details.push('Free domains (.tk, .ml) commonly used by scammers');
            }
            if (!url.startsWith('https')) {
                reasons.push('Not using HTTPS protocol');
                details.push('Legitimate sites use HTTPS for security');
            }
            if (url.includes('suspicious') || url.includes('phishing')) {
                reasons.push('Contains suspicious keywords');
                details.push('URL contains words commonly used in phishing attacks');
            }
            if (url.length > 100) {
                reasons.push('URL is unusually long');
                details.push('Long URLs often hide malicious intent');
            }
        } else {
            reasons.push('URL appears legitimate');
            details.push('No suspicious patterns detected in URL structure');
            if (url.startsWith('https')) {
                reasons.push('Uses secure HTTPS protocol');
                details.push('HTTPS ensures encrypted communication');
            }
            if (url.includes('google.com') || url.includes('amazon.com')) {
                reasons.push('Known legitimate domain');
                details.push('Domain belongs to a trusted organization');
            }
        }
        
        return {
            prediction: isPhishing ? 'Phishing' : 'Legitimate',
            confidence: isPhishing ? 0.85 : 0.75,
            analysis_score: isPhishing ? 0.85 : 0.25,
            reasons: reasons.slice(0, 4),
            details: details.slice(0, 4),
            features_extracted: 10,
            engine_type: 'AI Security Engine'
        };
    }
    
    showLoading() {
        this.resultsSection.classList.add('hidden');
        this.loadingSection.classList.remove('hidden');
        this.scanBtn.disabled = true;
        
        // Animate loading steps for AI analysis
        const steps = document.querySelectorAll('.loading-step');
        steps.forEach((step, index) => {
            setTimeout(() => {
                steps.forEach(s => s.classList.remove('active'));
                step.classList.add('active');
                
                // Add special effect for AI step
                if (index === 1) { // AI engine step
                    step.style.color = '#3b82f6';
                    step.style.fontWeight = '600';
                }
            }, index * 600); // Faster animation
        });
    }
    
    showResult(result) {
        this.loadingSection.classList.add('hidden');
        this.scanBtn.disabled = false;
        
        const isPhishing = result.prediction === 'Phishing';
        const confidence = result.confidence || 0.85;
        const score = result.analysis_score || 0;
        const reasons = result.reasons || [];
        
        // Update result elements
        const resultIcon = document.querySelector('.result-icon');
        const resultIconSymbol = document.querySelector('.result-icon-symbol');
        const resultTitle = document.querySelector('.result-title');
        const resultSubtitle = document.querySelector('.result-subtitle');
        const confidenceText = document.querySelector('.confidence-text');
        const confidenceFill = document.querySelector('.confidence-fill');
        const scoreValue = document.querySelector('.score-value');
        const reasonsList = document.querySelector('.reasons-list');
        
        // Set result data
        if (isPhishing) {
            resultIcon.className = 'result-icon phishing';
            resultIconSymbol.className = 'result-icon-symbol fas fa-exclamation-triangle';
            resultTitle.textContent = 'PHISHING DETECTED';
            resultSubtitle.textContent = 'This URL appears to be malicious. Do not visit or enter personal information.';
        } else {
            resultIcon.className = 'result-icon safe';
            resultIconSymbol.className = 'result-icon-symbol fas fa-shield-check';
            resultTitle.textContent = 'SAFE URL';
            resultSubtitle.textContent = 'This URL appears to be legitimate and safe to visit.';
        }
        
        // Animate confidence circle
        const confidencePercent = Math.round(confidence * 100);
        confidenceText.textContent = `${confidencePercent}%`;
        
        setTimeout(() => {
            const circumference = 100;
            const offset = circumference - (confidencePercent / 100) * circumference;
            confidenceFill.style.strokeDashoffset = offset;
            
            if (isPhishing) {
                confidenceFill.style.stroke = '#ef4444';
            } else {
                confidenceFill.style.stroke = '#10b981';
            }
        }, 100);
        
        // Update score
        scoreValue.textContent = score;
        if (score > 0) {
            scoreValue.style.color = '#ef4444';
        } else {
            scoreValue.style.color = '#10b981';
        }
        
        // Update reasons with details
        reasonsList.innerHTML = '';
        const details = result.details || [];
        reasons.forEach((reason, index) => {
            const li = document.createElement('li');
            li.innerHTML = `
                <strong>${reason}</strong>
                ${details[index] ? `<br><small style="color: var(--text-muted); margin-left: 1rem;">${details[index]}</small>` : ''}
            `;
            reasonsList.appendChild(li);
        });
        
        // Update AI metrics
        const engineType = result.engine_type || 'AI Security Engine';
        const featuresCount = result.features_extracted || 30;
        
        document.querySelector('.ai-badge').textContent = engineType;
        document.querySelector('.feature-count').textContent = featuresCount;
        
        // Simulate analysis time (in real app, measure actual time)
        const analysisTime = Math.floor(Math.random() * 300 + 200); // 200-500ms
        document.querySelector('.analysis-time').textContent = `${analysisTime}ms`;
        
        // Add real-time status indicator
        const statusIndicator = document.createElement('div');
        statusIndicator.className = 'status-indicator';
        statusIndicator.innerHTML = 'AI Engine Active';
        
        const resultCard = document.querySelector('.result-card');
        if (!resultCard.querySelector('.status-indicator')) {
            resultCard.appendChild(statusIndicator);
        }
        
        // Show results with animation
        this.resultsSection.classList.remove('hidden');
        this.resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
    
    showError(message) {
        this.loadingSection.classList.add('hidden');
        this.scanBtn.disabled = false;
        
        // Show error in results section
        const resultIcon = document.querySelector('.result-icon');
        const resultIconSymbol = document.querySelector('.result-icon-symbol');
        const resultTitle = document.querySelector('.result-title');
        const resultSubtitle = document.querySelector('.result-subtitle');
        const confidenceText = document.querySelector('.confidence-text');
        const confidenceFill = document.querySelector('.confidence-fill');
        const scoreValue = document.querySelector('.score-value');
        const reasonsList = document.querySelector('.reasons-list');
        
        resultIcon.className = 'result-icon phishing';
        resultIconSymbol.className = 'result-icon-symbol fas fa-times-circle';
        resultTitle.textContent = 'ERROR';
        resultSubtitle.textContent = message;
        
        confidenceText.textContent = '0%';
        confidenceFill.style.strokeDashoffset = 100;
        confidenceFill.style.stroke = '#ef4444';
        
        scoreValue.textContent = 'N/A';
        scoreValue.style.color = '#ef4444';
        
        reasonsList.innerHTML = '<li>Unable to analyze URL</li>';
        
        this.resultsSection.classList.remove('hidden');
    }
}

// Global functions
function resetScanner() {
    document.getElementById('urlInput').value = '';
    document.getElementById('resultsSection').classList.add('hidden');
    document.getElementById('urlInput').focus();
}

function shareResult() {
    const resultTitle = document.querySelector('.result-title').textContent;
    const url = document.getElementById('urlInput').value;
    const confidence = document.querySelector('.confidence-text').textContent;
    
    const shareText = `PhishGuard AI Analysis:\n${resultTitle}\nURL: ${url}\nConfidence: ${confidence}\n\nAnalyzed with PhishGuard AI - Advanced Phishing Detection`;
    
    if (navigator.share) {
        navigator.share({
            title: 'PhishGuard AI Analysis',
            text: shareText,
            url: window.location.href
        });
    } else {
        // Fallback: copy to clipboard
        navigator.clipboard.writeText(shareText).then(() => {
            // Show temporary notification
            const notification = document.createElement('div');
            notification.textContent = 'Result copied to clipboard!';
            notification.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                background: var(--success-color);
                color: white;
                padding: 1rem 2rem;
                border-radius: 8px;
                z-index: 10000;
                animation: fadeInUp 0.3s ease;
            `;
            document.body.appendChild(notification);
            
            setTimeout(() => {
                notification.remove();
            }, 3000);
        });
    }
}

// Particle animation enhancement
function createParticle() {
    const particle = document.createElement('div');
    particle.className = 'particle';
    particle.style.left = Math.random() * 100 + '%';
    particle.style.top = Math.random() * 100 + '%';
    particle.style.animationDelay = Math.random() * 6 + 's';
    document.querySelector('.bg-animation').appendChild(particle);
    
    setTimeout(() => {
        particle.remove();
    }, 6000);
}

// Enhanced typing effect
function typeWriter(element, text, speed = 100) {
    let i = 0;
    element.textContent = '';
    
    function type() {
        if (i < text.length) {
            element.textContent += text.charAt(i);
            i++;
            setTimeout(type, speed);
        }
    }
    
    type();
}

// Initialize application
document.addEventListener('DOMContentLoaded', () => {
    new PhishGuardAI();
    
    // Add extra particles periodically
    setInterval(createParticle, 3000);
    
    // Enhanced typing effect for hero title
    const typingElement = document.querySelector('.typing-text');
    if (typingElement) {
        setTimeout(() => {
            typeWriter(typingElement, 'Detection System');
        }, 1000);
    }
});

// Smooth scroll behavior for all internal links
document.addEventListener('click', (e) => {
    if (e.target.matches('a[href^="#"]')) {
        e.preventDefault();
        const target = document.querySelector(e.target.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    }
});

// Add scroll-based animations
window.addEventListener('scroll', () => {
    const scrolled = window.pageYOffset;
    const parallax = document.querySelector('.bg-animation');
    const speed = scrolled * 0.5;
    
    if (parallax) {
        parallax.style.transform = `translateY(${speed}px)`;
    }
});

// Performance optimization: Debounce scroll events
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Apply debouncing to scroll events
window.addEventListener('scroll', debounce(() => {
    PhishGuardAI.prototype.updateActiveNav();
}, 10));