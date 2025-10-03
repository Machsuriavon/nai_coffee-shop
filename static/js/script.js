// Nairobi Coffee Shop - Main JavaScript
document.addEventListener('DOMContentLoaded', function() {
    initializeMobileNavigation();
    initializeForms();
    initializeSocialFeatures();
    initializeBookingSystem();
    loadSocialFeed();
});

// Mobile Navigation
function initializeMobileNavigation() {
    const hamburger = document.querySelector('.hamburger');
    const navMenu = document.querySelector('.nav-menu');
    
    if (hamburger) {
        hamburger.addEventListener('click', function() {
            navMenu.classList.toggle('active');
            hamburger.classList.toggle('active');
        });
    }
}

// Form Handling
function initializeForms() {
    // Auto-hide flash messages
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(message => {
        setTimeout(() => {
            message.style.opacity = '0';
            setTimeout(() => message.remove(), 300);
        }, 5000);
    });

    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let valid = true;

            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    valid = false;
                    field.style.borderColor = '#dc3545';
                } else {
                    field.style.borderColor = '#ddd';
                }
            });

            if (!valid) {
                e.preventDefault();
                showNotification('Please fill in all required fields.', 'error');
            }
        });
    });
}

// Social Media Features
function initializeSocialFeatures() {
    initializeSocialTabs();
    initializeShareButtons();
}

function initializeSocialTabs() {
    const tabs = document.querySelectorAll('.feed-tab');
    const posts = document.querySelectorAll('.social-post');
    
    tabs.forEach(tab => {
        tab.addEventListener('click', function() {
            const platform = this.dataset.platform;
            
            // Update active tab
            tabs.forEach(t => t.classList.remove('active'));
            this.classList.add('active');
            
            // Filter posts
            posts.forEach(post => {
                if (platform === 'all' || post.dataset.platform === platform) {
                    post.style.display = 'block';
                } else {
                    post.style.display = 'none';
                }
            });
        });
    });
}

function initializeShareButtons() {
    // Add share buttons to menu items
    const menuItems = document.querySelectorAll('.menu-item-card');
    menuItems.forEach(item => {
        const shareBtn = item.querySelector('.share-toggle');
        if (shareBtn) {
            shareBtn.addEventListener('click', function(e) {
                e.preventDefault();
                const itemName = item.querySelector('h3').textContent;
                const itemId = itemName.toLowerCase().replace(/ /g, '-');
                window.location.href = `/share-menu/${itemId}`;
            });
        }
    });
}

// Social Feed
async function loadSocialFeed() {
    const feedContainer = document.getElementById('socialFeed');
    if (!feedContainer) return;

    try {
        const response = await fetch('/api/social-feed');
        const posts = await response.json();
        
        if (posts.length > 0) {
            displaySocialPosts(posts);
        } else {
            feedContainer.innerHTML = `
                <div class="no-posts">
                    <i class="fas fa-coffee"></i>
                    <h3>No posts available</h3>
                    <p>Follow us on social media to see our latest updates!</p>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading social feed:', error);
        feedContainer.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-triangle"></i>
                <p>Unable to load social posts. Please check your connection.</p>
            </div>
        `;
    }
}

function displaySocialPosts(posts) {
    const feedContainer = document.getElementById('socialFeed');
    const postsHTML = posts.map(post => `
        <div class="social-post" data-platform="${post.platform}">
            <div class="post-header">
                <div class="post-platform ${post.platform}">
                    <i class="fab fa-${post.platform}"></i>
                </div>
                <div class="post-meta">
                    <h4>${post.username}</h4>
                    <span>${post.timestamp}</span>
                </div>
            </div>
            <div class="post-content">
                <p>${post.content}</p>
                ${post.image ? `<img src="${post.image}" alt="${post.username} shares a post on ${post.platform}. The post reads: ${post.content}. The environment is a cozy coffee shop with a warm and welcoming atmosphere. The emotional tone is friendly and inviting." class="post-image" onerror="this.style.display='none'">` : ''}
            </div>
            <div class="post-stats">
                <span><i class="fas fa-heart"></i> ${post.likes} likes</span>
                <a href="${post.url}" target="_blank" class="view-post">View Post</a>
            </div>
        </div>
    `).join('');
    
    feedContainer.innerHTML = postsHTML;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Smooth scrolling
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    
    .no-posts, .error-message {
        text-align: center;
        padding: 3rem;
        color: var(--text-light);
    }
    
    .no-posts i, .error-message i {
        font-size: 3rem;
        margin-bottom: 1rem;
        display: block;
    }
    
    .view-post {
        color: var(--primary-color);
        text-decoration: none;
        font-weight: 600;
    }
    
    .view-post:hover {
        text-decoration: underline;
    }
    
    .hamburger {
        display: none;
        flex-direction: column;
        cursor: pointer;
    }
    
    .hamburger span {
        width: 25px;
        height: 3px;
        background: var(--text-dark);
        margin: 3px 0;
        transition: 0.3s;
    }
    
    @media (max-width: 768px) {
        .hamburger {
            display: flex;
        }
        
        .nav-menu {
            position: fixed;
            left: -100%;
            top: 80px;
            flex-direction: column;
            background-color: var(--white);
            width: 100%;
            text-align: center;
            transition: 0.3s;
            box-shadow: 0 10px 27px rgba(0, 0, 0, 0.05);
            padding: 2rem 0;
        }
        
        .nav-menu.active {
            left: 0;
        }
        
        .hamburger.active span:nth-child(2) {
            opacity: 0;
        }
        
        .hamburger.active span:nth-child(1) {
            transform: translateY(8px) rotate(45deg);
        }
        
        .hamburger.active span:nth-child(3) {
            transform: translateY(-8px) rotate(-45deg);
        }
    }
`;
document.head.appendChild(style);