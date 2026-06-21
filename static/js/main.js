// ─── Mobile Menu Toggle ───────────────────────────────────────
function toggleMobileMenu() {
    const menu = document.getElementById('mobile-menu');
    menu.classList.toggle('hidden');
}

// ─── Toast Notification ───────────────────────────────────────
function showToast(message, type = 'success') {
    const container = document.getElementById('flash-container') || createFlashContainer();
    const toast = document.createElement('div');
    const colors = {
        success: 'bg-green-500',
        error: 'bg-red-500',
        warning: 'bg-amber-500',
        info: 'bg-blue-500'
    };
    toast.className = `flex items-center gap-3 px-5 py-3 rounded-xl shadow-lg text-sm font-medium animate-slide-in max-w-sm ${colors[type] || colors.info} text-white`;
    toast.innerHTML = `<span>${message}</span><button onclick="this.parentElement.remove()" class="ml-auto text-white/80 hover:text-white">&times;</button>`;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

function createFlashContainer() {
    const container = document.createElement('div');
    container.id = 'flash-container';
    container.className = 'fixed top-4 right-4 z-[100] space-y-2';
    document.body.appendChild(container);
    return container;
}

// ─── AJAX Form Handlers ───────────────────────────────────────
document.addEventListener('DOMContentLoaded', function() {
    // Add to cart forms - AJAX submission
    document.querySelectorAll('.add-to-cart-form').forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            e.stopPropagation();
            const formData = new FormData(this);
            const btn = this.querySelector('button[type="submit"]');
            const originalHTML = btn.innerHTML;

            // Show loading state
            btn.innerHTML = '<div class="spinner mx-auto"></div>';
            btn.disabled = true;

            fetch(this.action, {
                method: 'POST',
                body: formData
            })
            .then(r => {
                // Check if redirected to login (302 or 401)
                if (r.redirected || r.status === 401) {
                    window.location.href = r.url || '/login';
                    return null;
                }
                return r.json();
            })
            .then(data => {
                if (!data) return; // Was redirected
                
                if (data.success) {
                    // Show success state
                    btn.innerHTML = '<svg class="w-5 h-5 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg>';
                    btn.classList.add('bg-green-100');
                    
                    showToast(data.message || 'Added to cart!', 'success');
                    
                    // Update cart badge with animation
                    const badge = document.getElementById('cart-badge');
                    if (badge) {
                        badge.textContent = data.cart_count;
                        badge.classList.remove('hidden');
                        badge.classList.add('animate-bounce');
                        setTimeout(() => badge.classList.remove('animate-bounce'), 500);
                    }
                    
                    // Reset button after delay
                    setTimeout(() => {
                        btn.innerHTML = originalHTML;
                        btn.classList.remove('bg-green-100');
                        btn.disabled = false;
                    }, 1500);
                } else {
                    showToast(data.error || 'Error adding to cart.', 'error');
                    btn.innerHTML = originalHTML;
                    btn.disabled = false;
                }
            })
            .catch(() => {
                showToast('Network error. Please try again.', 'error');
                btn.innerHTML = originalHTML;
                btn.disabled = false;
            });
        });
    });

    // Wishlist forms - AJAX submission
    document.querySelectorAll('.wishlist-form').forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const formData = new FormData(this);
            fetch(this.action, {
                method: 'POST',
                body: formData
            })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    showToast(data.message || 'Added to wishlist!', 'success');
                }
            });
        });
    });

    // Wishlist remove forms
    document.querySelectorAll('.wishlist-remove-form').forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            fetch(this.action, { method: 'POST' })
            .then(r => r.json())
            .then(data => {
                if (data.success) location.reload();
            });
        });
    });

    // Auto-dismiss flash messages
    const flashes = document.querySelectorAll('#flash-container > div');
    flashes.forEach((flash, i) => {
        setTimeout(() => {
            if (flash.parentElement) flash.remove();
        }, 5000 + (i * 500));
    });
});

// ─── Search Autocomplete ──────────────────────────────────────
const searchInput = document.getElementById('nav-search');
if (searchInput) {
    let debounceTimer;
    searchInput.addEventListener('input', function() {
        clearTimeout(debounceTimer);
        const query = this.value.trim();
        if (query.length < 2) return;

        debounceTimer = setTimeout(() => {
            fetch(`/api/search?q=${encodeURIComponent(query)}`)
            .then(r => r.json())
            .then(results => {
                // Simple: just let the form submit on enter
            });
        }, 300);
    });
}
