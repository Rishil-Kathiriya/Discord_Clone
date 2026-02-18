// Enhanced Discord Clone JavaScript - Modern UI/UX

document.addEventListener('DOMContentLoaded', function() {
    console.log('Modern Discord UI loaded');
    
    // ===================================
    // MOBILE MENU TOGGLE
    // ===================================
    
    const createMobileMenuToggle = () => {
        // Only add on mobile
        if (window.innerWidth <= 768) {
            const nav = document.querySelector('.main-nav');
            const channelsSidebar = document.querySelector('.channels-sidebar');
            
            if (nav && channelsSidebar && !document.querySelector('.mobile-menu-toggle')) {
                // Create toggle button
                const toggleBtn = document.createElement('button');
                toggleBtn.className = 'mobile-menu-toggle btn-icon';
                toggleBtn.innerHTML = '<i class="fas fa-bars"></i>';
                toggleBtn.setAttribute('aria-label', 'Toggle menu');
                
                // Insert after nav brand
                const navBrand = nav.querySelector('.nav-brand');
                navBrand.after(toggleBtn);
                
                // Toggle sidebar
                toggleBtn.addEventListener('click', () => {
                    channelsSidebar.classList.toggle('mobile-open');
                    toggleBtn.innerHTML = channelsSidebar.classList.contains('mobile-open') 
                        ? '<i class="fas fa-times"></i>' 
                        : '<i class="fas fa-bars"></i>';
                });
                
                // Close on outside click
                document.addEventListener('click', (e) => {
                    if (!channelsSidebar.contains(e.target) && !toggleBtn.contains(e.target)) {
                        channelsSidebar.classList.remove('mobile-open');
                        toggleBtn.innerHTML = '<i class="fas fa-bars"></i>';
                    }
                });
            }
        }
    };
    
    createMobileMenuToggle();
    window.addEventListener('resize', createMobileMenuToggle);
    
    // ===================================
    // USER DROPDOWN MENU
    // ===================================
    
    const userMenuButton = document.querySelector('.user-menu-button');
    const userDropdown = document.querySelector('.user-dropdown');
    
    if (userMenuButton && userDropdown) {
        userMenuButton.addEventListener('click', function(e) {
            e.stopPropagation();
            userDropdown.classList.toggle('show');
        });
        
        // Close dropdown when clicking outside
        document.addEventListener('click', function(e) {
            if (!userMenuButton.contains(e.target) && !userDropdown.contains(e.target)) {
                userDropdown.classList.remove('show');
            }
        });
    }
    
    // ===================================
    // CHANNEL SELECTION
    // ===================================
    
    const channelItems = document.querySelectorAll('.channel-item');
    channelItems.forEach(item => {
        item.addEventListener('click', function() {
            channelItems.forEach(ch => ch.classList.remove('active'));
            this.classList.add('active');
        });
    });
    
    // ===================================
    // AUTO-HIDE MESSAGES
    // ===================================
    
    const messages = document.querySelectorAll('.alert');
    messages.forEach(message => {
        setTimeout(() => {
            message.style.opacity = '0';
            message.style.transform = 'translateX(100%)';
            setTimeout(() => {
                message.remove();
            }, 300);
        }, 5000);
    });
    
    // ===================================
    // SMOOTH SCROLL TO BOTTOM (Messages)
    // ===================================
    
    const messagesContainer = document.querySelector('.messages-container');
    if (messagesContainer) {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    // ===================================
    // TEXTAREA AUTO-RESIZE
    // ===================================
    
    const textareas = document.querySelectorAll('.message-textarea');
    textareas.forEach(textarea => {
        textarea.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 200) + 'px';
        });
    });
    
    // ===================================
    // TYPING INDICATOR (Optional Enhancement)
    // ===================================
    
    const messageInput = document.querySelector('.message-textarea, .message-input input');
    let typingTimer;
    const typingDelay = 1000;
    
    if (messageInput) {
        messageInput.addEventListener('input', function() {
            clearTimeout(typingTimer);
            // Add typing indicator logic here if implementing real-time typing status
            typingTimer = setTimeout(() => {
                // User stopped typing
            }, typingDelay);
        });
    }
    
    // ===================================
    // TOOLTIPS INITIALIZATION
    // ===================================
    
    const addTooltips = () => {
        // Add tooltips to icon buttons
        document.querySelectorAll('.btn-icon i').forEach(icon => {
            const button = icon.closest('.btn-icon');
            if (button && !button.hasAttribute('data-tooltip')) {
                const className = icon.className;
                if (className.includes('fa-plus')) button.setAttribute('data-tooltip', 'Create');
                if (className.includes('fa-cog')) button.setAttribute('data-tooltip', 'Settings');
                if (className.includes('fa-ellipsis')) button.setAttribute('data-tooltip', 'More');
            }
        });
    };
    
    addTooltips();
    
    // ===================================
    // LOADING STATE HELPERS
    // ===================================
    
    window.showLoading = function(element) {
        if (element) {
            const loader = document.createElement('span');
            loader.className = 'loading';
            element.appendChild(loader);
        }
    };
    
    window.hideLoading = function(element) {
        if (element) {
            const loader = element.querySelector('.loading');
            if (loader) loader.remove();
        }
    };
    
    // ===================================
    // ONLINE STATUS INDICATORS
    // ===================================
    
    const updateOnlineStatus = () => {
        // This would integrate with your backend for real-time status updates
        const members = document.querySelectorAll('.member-item');
        members.forEach(member => {
            const status = member.querySelector('.member-status');
            if (status) {
                // Add pulse animation to online users
                if (status.classList.contains('online')) {
                    status.style.animation = 'pulse 2s infinite';
                }
            }
        });
    };
    
    updateOnlineStatus();
    
    // ===================================
    // KEYBOARD SHORTCUTS
    // ===================================
    
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + K for quick search (future feature)
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            // Implement search functionality
            console.log('Quick search triggered');
        }
        
        // ESC to close dropdowns
        if (e.key === 'Escape') {
            document.querySelectorAll('.dropdown-menu.show').forEach(menu => {
                menu.classList.remove('show');
            });
            document.querySelectorAll('.user-dropdown.show').forEach(dropdown => {
                dropdown.classList.remove('show');
            });
        }
    });
    
    // ===================================
    // IMPROVED FORM HANDLING
    // ===================================
    
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const submitBtn = this.querySelector('[type="submit"]');
            if (submitBtn && !submitBtn.classList.contains('loading')) {
                // Add visual feedback
                submitBtn.disabled = true;
                submitBtn.style.opacity = '0.7';
                
                // Re-enable after a delay (or on response)
                setTimeout(() => {
                    submitBtn.disabled = false;
                    submitBtn.style.opacity = '1';
                }, 1000);
            }
        });
    });
    
    // ===================================
    // INTERSECTION OBSERVER FOR LAZY LOADING
    // ===================================
    
    const observeElements = () => {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }
            });
        }, {
            threshold: 0.1
        });
        
        // Observe message items for smooth loading
        document.querySelectorAll('.message-item').forEach(item => {
            item.style.opacity = '0';
            item.style.transform = 'translateY(10px)';
            item.style.transition = 'all 0.3s ease';
            observer.observe(item);
        });
    };
    
    // Only apply on initial load, not for new messages
    if (document.querySelectorAll('.message-item').length > 10) {
        observeElements();
    }
    
    // ===================================
    // ENHANCED DROPDOWNS
    // ===================================
    
    document.querySelectorAll('.dropdown-toggle').forEach(toggle => {
        toggle.addEventListener('click', function(e) {
            e.stopPropagation();
            
            // Close other dropdowns
            document.querySelectorAll('.dropdown-menu').forEach(menu => {
                if (menu !== this.nextElementSibling) {
                    menu.classList.remove('show');
                }
            });
            
            // Toggle this dropdown
            const menu = this.nextElementSibling;
            if (menu && menu.classList.contains('dropdown-menu')) {
                menu.classList.toggle('show');
            }
        });
    });
    
    // Close dropdowns on outside click
    document.addEventListener('click', function() {
        document.querySelectorAll('.dropdown-menu').forEach(menu => {
            menu.classList.remove('show');
        });
    });
    
    // ===================================
    // COPY TO CLIPBOARD HELPER
    // ===================================
    
    window.copyToClipboard = function(text) {
        navigator.clipboard.writeText(text).then(() => {
            // Show toast notification
            const toast = document.createElement('div');
            toast.className = 'alert alert-success';
            toast.textContent = 'Copied to clipboard!';
            toast.style.position = 'fixed';
            toast.style.top = '20px';
            toast.style.right = '20px';
            toast.style.zIndex = '10000';
            document.body.appendChild(toast);
            
            setTimeout(() => {
                toast.remove();
            }, 2000);
        });
    };
    
    console.log('All modern UI enhancements loaded successfully');
});

// ===================================
// CSRF TOKEN HELPER
// ===================================

function getCookie(name) {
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

const csrftoken = getCookie('csrftoken');

// ===================================
// GLOBAL NOTIFICATION SYSTEM
// ===================================

window.showNotification = function(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    notification.style.position = 'fixed';
    notification.style.top = '80px';
    notification.style.right = '20px';
    notification.style.zIndex = '10000';
    notification.style.minWidth = '300px';
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transform = 'translateX(100%)';
        setTimeout(() => {
            notification.remove();
        }, 300);
    }, 4000);
};