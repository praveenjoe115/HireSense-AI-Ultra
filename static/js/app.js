/* ============================================================
   HIRESENSE AI ULTRA — FRONTEND LOGIC
   Handles: Typing effects, animations, interactions, voice, evaluations
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {

    /* ---------- 1. TYPING EFFECT (Hero) ---------- */
    const typer = document.getElementById('typer');
    if (typer) {
        const phrases = [
            "Ace your next interview.",
            "Build a resume that gets noticed.",
            "Master system design.",
            "Land your dream FAANG role.",
            "Train with AI that actually coaches."
        ];
        let pi = 0, ci = 0, deleting = false;
        const cursor = typer.querySelector('.typing-cursor');
        
        function tick() {
            const phrase = phrases[pi];
            if (!deleting) {
                typer.firstChild.textContent = phrase.slice(0, ++ci);
                if (ci === phrase.length) { 
                    deleting = true; 
                    setTimeout(tick, 1800); 
                    return; 
                }
            } else {
                typer.firstChild.textContent = phrase.slice(0, --ci);
                if (ci === 0) { 
                    deleting = false; 
                    pi = (pi + 1) % phrases.length; 
                }
            }
            setTimeout(tick, deleting ? 30 : 60);
        }
        
        // Reset text node structure
        typer.innerHTML = '<span></span><span class="typing-cursor"></span>';
        tick();
    }

    /* ---------- 2. REVEAL ON SCROLL ---------- */
    const io = new IntersectionObserver((entries) => {
        entries.forEach(e => { 
            if (e.isIntersecting) {
                e.target.classList.add('visible');
            }
        });
    }, { threshold: 0.1 });
    
    document.querySelectorAll('.reveal').forEach(el => io.observe(el));

    /* ---------- 3. FAQ ACCORDION ---------- */
    document.querySelectorAll('.faq-item').forEach(item => {
        const question = item.querySelector('.faq-q');
        if (question) {
            question.addEventListener('click', () => {
                item.classList.toggle('open');
            });
        }
    });

    /* ---------- 4. ANIMATED COUNTERS ---------- */
    const counters = document.querySelectorAll('[data-count]');
    const counterIO = new IntersectionObserver((entries) => {
        entries.forEach(e => {
            if (!e.isIntersecting) return;
            const el = e.target;
            const target = +el.dataset.count;
            const suffix = el.dataset.suffix || '';
            let cur = 0;
            const step = Math.max(1, Math.ceil(target / 60));
            
            const t = setInterval(() => {
                cur += step;
                if (cur >= target) { 
                    cur = target; 
                    clearInterval(t); 
                }
                el.textContent = cur.toLocaleString() + suffix;
            }, 20);
            
            counterIO.unobserve(el);
        });
    }, { threshold: 0.3 });
    
    counters.forEach(c => counterIO.observe(c));

    /* ---------- 5. SCORE METER ANIMATION ---------- */
    document.querySelectorAll('.score-meter').forEach(m => {
        const val = +m.dataset.score || 0;
        const circ = 2 * Math.PI * 70; // radius = 70
        const fg = m.querySelector('.score-meter-fg');
        
        if (fg) {
            fg.style.strokeDasharray = circ;
            fg.style.strokeDashoffset = circ;
            
            setTimeout(() => {
                fg.style.strokeDashoffset = circ - (circ * val / 100);
            }, 200);
        }
    });

    /* ---------- 6. FILE DROP ZONE ---------- */
    const drop = document.querySelector('.file-drop');
    if (drop) {
        const input = drop.querySelector('input[type=file]');
        
        // Drag events
        ['dragenter', 'dragover'].forEach(ev =>
            drop.addEventListener(ev, e => { 
                e.preventDefault(); 
                drop.classList.add('dragover'); 
            })
        );
        
        ['dragleave', 'drop'].forEach(ev =>
            drop.addEventListener(ev, e => { 
                e.preventDefault(); 
                drop.classList.remove('dragover'); 
            })
        );
        
        // Drop handler
        drop.addEventListener('drop', e => {
            if (e.dataTransfer.files.length) {
                input.files = e.dataTransfer.files;
                const textEl = drop.querySelector('.file-drop-text');
                if (textEl) {
                    textEl.textContent = e.dataTransfer.files[0].name;
                }
            }
        });
        
        // Click to browse
        drop.addEventListener('click', () => input.click());
        
        // File selected
        input.addEventListener('change', () => {
            if (input.files.length) {
                const textEl = drop.querySelector('.file-drop-text');
                if (textEl) {
                    textEl.textContent = input.files[0].name;
                }
            }
        });
    }

    /* ---------- 7. INTERVIEW ANSWER EVALUATION ---------- */
    const evalForm = document.getElementById('answerForm');
    if (evalForm) {
        evalForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const q = evalForm.dataset.question || '';
            const a = evalForm.querySelector('textarea').value;
            const out = document.getElementById('evalOutput');
            
            if (!out) return;
            
            // Show loading skeleton
            out.innerHTML = '<div class="skeleton" style="height:80px"></div>';
            
            try {
                const res = await fetch('/api/evaluate-answer', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ question: q, answer: a })
                });
                
                const data = await res.json();
                
                // Render evaluation results
                out.innerHTML = `
                    <div class="grid-3" style="margin-bottom:16px">
                        <div class="card-glass" style="padding:16px;text-align:center">
                            <div style="font-size:11px;color:var(--text-muted);text-transform:uppercase">Technical</div>
                            <div style="font-size:28px;font-weight:800" class="gradient-text">${data.technical_score}</div>
                        </div>
                        <div class="card-glass" style="padding:16px;text-align:center">
                            <div style="font-size:11px;color:var(--text-muted);text-transform:uppercase">Communication</div>
                            <div style="font-size:28px;font-weight:800" class="gradient-text">${data.communication_score}</div>
                        </div>
                        <div class="card-glass" style="padding:16px;text-align:center">
                            <div style="font-size:11px;color:var(--text-muted);text-transform:uppercase">Confidence</div>
                            <div style="font-size:28px;font-weight:800" class="gradient-text">${data.confidence_score}</div>
                        </div>
                    </div>
                    <div class="card-glass" style="padding:16px">
                        <div style="font-size:12px;color:var(--text-muted);margin-bottom:6px">AI FEEDBACK</div>
                        <div style="font-size:14px;line-height:1.6">${data.feedback}</div>
                    </div>
                `;
                
                // Update live metrics
                const metrics = document.querySelectorAll('.progress-fill');
                if (metrics.length >= 3) {
                    metrics[0].style.width = data.communication_score + '%';
                    metrics[1].style.width = data.confidence_score + '%';
                    metrics[2].style.width = data.technical_score + '%';
                    
                    // Update labels
                    const labels = document.querySelectorAll('.progress-head .val');
                    if (labels.length >= 3) {
                        labels[0].textContent = data.communication_score;
                        labels[1].textContent = data.confidence_score;
                        labels[2].textContent = data.technical_score;
                    }
                }
                
            } catch (err) {
                console.error('Evaluation error:', err);
                out.innerHTML = '<div class="alert alert-danger">Evaluation failed. Please try again.</div>';
            }
        });
    }

    /* ---------- 8. VOICE RECOGNITION (Web Speech API) ---------- */
    const micBtn = document.getElementById('micBtn');
    
    if (micBtn && ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();
        
        recognition.lang = 'en-US';
        recognition.interimResults = false;
        recognition.continuous = false;
        
        micBtn.addEventListener('click', () => {
            const textarea = document.querySelector('#answerForm textarea');
            if (!textarea) return;
            
            // Visual feedback
            micBtn.classList.add('listening');
            micBtn.innerHTML = '<span class="voice-wave"><span></span><span></span><span></span><span></span><span></span></span>';
            
            recognition.start();
            
            recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                textarea.value = transcript;
            };
            
            recognition.onerror = (event) => {
                console.error('Speech recognition error:', event.error);
                micBtn.classList.remove('listening');
                micBtn.innerHTML = '🎤 Speak';
            };
            
            recognition.onend = () => {
                micBtn.classList.remove('listening');
                micBtn.innerHTML = '🎤 Speak';
            };
        });
    } else if (micBtn) {
        // Browser doesn't support speech recognition
        micBtn.style.display = 'none';
    }

    /* ---------- 9. NAVBAR SCROLL EFFECT ---------- */
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 20) {
                navbar.style.background = 'rgba(3,3,3,0.85)';
                navbar.style.backdropFilter = 'blur(20px) saturate(180%)';
            } else {
                navbar.style.background = 'rgba(3,3,3,0.7)';
                navbar.style.backdropFilter = 'blur(20px) saturate(180%)';
            }
        });
    }

    /* ---------- 10. SMOOTH SCROLL FOR ANCHOR LINKS ---------- */
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href === '#') return;
            
            const target = document.querySelector(href);
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ 
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    /* ---------- 11. FORM VALIDATION FEEDBACK ---------- */
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', (e) => {
            const required = form.querySelectorAll('[required]');
            let valid = true;
            
            required.forEach(input => {
                if (!input.value.trim()) {
                    valid = false;
                    input.style.borderColor = 'var(--danger)';
                    setTimeout(() => {
                        input.style.borderColor = '';
                    }, 2000);
                }
            });
            
            if (!valid) {
                e.preventDefault();
            }
        });
    });

    /* ---------- 12. RADIO BUTTON CARD SELECTION ---------- */
    const radioCards = document.querySelectorAll('input[type="radio"]');
    radioCards.forEach(radio => {
        radio.addEventListener('change', () => {
            // Remove active state from all cards
            document.querySelectorAll('input[type="radio"]').forEach(r => {
                const card = r.closest('.card-glass');
                if (card) {
                    card.style.borderColor = '';
                    card.style.background = '';
                }
            });
            
            // Add active state to selected card
            const selectedCard = radio.closest('.card-glass');
            if (selectedCard) {
                selectedCard.style.borderColor = 'var(--purple)';
                selectedCard.style.background = 'linear-gradient(135deg, rgba(139,92,246,0.08), rgba(56,189,248,0.04))';
            }
        });
        
        // Initialize first selection
        if (radio.checked) {
            const card = radio.closest('.card-glass');
            if (card) {
                card.style.borderColor = 'var(--purple)';
                card.style.background = 'linear-gradient(135deg, rgba(139,92,246,0.08), rgba(56,189,248,0.04))';
            }
        }
    });

    /* ---------- 13. TOOLTIP INITIALIZATION ---------- */
    const tooltips = document.querySelectorAll('[data-tooltip]');
    tooltips.forEach(el => {
        el.style.position = 'relative';
        el.style.cursor = 'help';
        
        el.addEventListener('mouseenter', () => {
            const tip = document.createElement('div');
            tip.className = 'tooltip-custom';
            tip.textContent = el.dataset.tooltip;
            tip.style.cssText = `
                position: absolute;
                bottom: 100%;
                left: 50%;
                transform: translateX(-50%);
                background: var(--card);
                border: 1px solid var(--border-strong);
                padding: 8px 12px;
                border-radius: 8px;
                font-size: 12px;
                white-space: nowrap;
                z-index: 1000;
                margin-bottom: 8px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            `;
            el.appendChild(tip);
        });
        
        el.addEventListener('mouseleave', () => {
            const tip = el.querySelector('.tooltip-custom');
            if (tip) tip.remove();
        });
    });

    /* ---------- 14. LOADING STATES ---------- */
    const buttons = document.querySelectorAll('button[type="submit"]');
    buttons.forEach(btn => {
        const form = btn.closest('form');
        if (form) {
            form.addEventListener('submit', () => {
                const originalText = btn.innerHTML;
                btn.innerHTML = '<span class="skeleton" style="width:80px;height:20px;display:inline-block"></span>';
                btn.disabled = true;
                
                setTimeout(() => {
                    btn.innerHTML = originalText;
                    btn.disabled = false;
                }, 3000);
            });
        }
    });

    /* ---------- 15. KEYBOARD SHORTCUTS ---------- */
    document.addEventListener('keydown', (e) => {
        // Ctrl/Cmd + K for search (future feature)
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            console.log('Search shortcut triggered');
        }
        
        // Escape to close modals (future feature)
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal.active').forEach(m => {
                m.classList.remove('active');
            });
        }
    });

    /* ---------- 16. PERFORMANCE: LAZY LOAD IMAGES ---------- */
    if ('IntersectionObserver' in window) {
        const imgObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                        img.removeAttribute('data-src');
                    }
                    imgObserver.unobserve(img);
                }
            });
        });
        
        document.querySelectorAll('img[data-src]').forEach(img => {
            imgObserver.observe(img);
        });
    }

    /* ---------- 17. ANALYTICS TRACKING (Placeholder) ---------- */
    window.trackEvent = (category, action, label) => {
        console.log(`[Analytics] ${category} | ${action} | ${label}`);
        // Integrate with Google Analytics, Mixpanel, etc.
    };
    
    // Track page views
    trackEvent('Page', 'View', window.location.pathname);
    
    // Track button clicks
    document.querySelectorAll('a, button').forEach(el => {
        el.addEventListener('click', () => {
            trackEvent('Interaction', 'Click', el.textContent.trim().slice(0, 50));
        });
    });

    /* ---------- 18. ERROR BOUNDARY ---------- */
    window.addEventListener('error', (e) => {
        console.error('Global error:', e.error);
        // Send to error tracking service (Sentry, LogRocket, etc.)
    });
    
    window.addEventListener('unhandledrejection', (e) => {
        console.error('Unhandled promise rejection:', e.reason);
    });

    /* ---------- 19. ACCESSIBILITY: FOCUS MANAGEMENT ---------- */
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Tab') {
            document.body.classList.add('keyboard-nav');
        }
    });
    
    document.addEventListener('mousedown', () => {
        document.body.classList.remove('keyboard-nav');
    });

    /* ---------- 20. INITIALIZATION COMPLETE ---------- */
    console.log('%c⚡ HireSense AI Ultra', 'font-size:20px;font-weight:bold;color:#8B5CF6');
    console.log('%cFrontend initialized successfully', 'color:#22C55E');

});