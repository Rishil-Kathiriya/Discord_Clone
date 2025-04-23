// Main JavaScript file for Discord Clone

document.addEventListener('DOMContentLoaded', function() {
    console.log('Discord Clone JS loaded');
    
    // Handle channel selection
    const channelItems = document.querySelectorAll('.channel-item');
    if (channelItems.length > 0) {
        channelItems.forEach(item => {
            item.addEventListener('click', function() {
                channelItems.forEach(ch => ch.classList.remove('active'));
                this.classList.add('active');
            });
        });
    }

    // Auto-hide messages after 5 seconds
    const messages = document.querySelectorAll('.alert');
    messages.forEach(message => {
        setTimeout(() => {
            message.style.opacity = '0';
            setTimeout(() => {
                message.remove();
            }, 300);
        }, 5000);
    });
});

// Toggle user dropdown menu
const userMenu = document.querySelector('.user-menu');
if (userMenu) {
    userMenu.addEventListener('click', function(e) {
        e.stopPropagation();
        this.querySelector('.user-dropdown').classList.toggle('show');
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', function() {
        const dropdown = userMenu.querySelector('.user-dropdown');
        if (dropdown.classList.contains('show')) {
            dropdown.classList.remove('show');
        }
    });
}

// Handle server creation form
const serverForm = document.querySelector('#server-form');
if (serverForm) {
    serverForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const formData = new FormData(this);
        
        fetch(this.action, {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': getCookie('csrftoken')
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                window.location.href = data.redirect_url;
            } else {
                showMessage(data.error, 'error');
            }
        })
        .catch(error => {
            showMessage('An error occurred. Please try again.', 'error');
        });
    });
}

// Helper function to get CSRF token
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

// Helper function to show messages
function showMessage(message, type = 'success') {
    const messagesContainer = document.querySelector('.messages') || createMessagesContainer();
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;
    messagesContainer.appendChild(alert);
    
    setTimeout(() => {
        alert.style.opacity = '0';
        setTimeout(() => {
            alert.remove();
        }, 300);
    }, 5000);
}

// Helper function to create messages container
function createMessagesContainer() {
    const container = document.createElement('div');
    container.className = 'messages';
    document.body.appendChild(container);
    return container;
} 