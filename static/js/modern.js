// Modern Dark Neo UI
document.addEventListener('DOMContentLoaded', () => {
    initGlowingEffects();
    initFormValidation();
    initTableHighlight();
    initAlertSystem();
});

// Glowing Effects
function initGlowingEffects() {
    const glowElements = document.querySelectorAll('.card, .btn, .status-badge');
    
    glowElements.forEach(element => {
        element.addEventListener('mousemove', (e) => {
            const rect = element.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            element.style.setProperty('--x', `${x}px`);
            element.style.setProperty('--y', `${y}px`);
        });
    });
}

// Table Highlight Effect
function initTableHighlight() {
    const tableRows = document.querySelectorAll('tbody tr');
    
    tableRows.forEach(row => {
        row.addEventListener('mouseenter', () => {
            const cells = row.querySelectorAll('td');
            cells.forEach(cell => {
                cell.style.background = 'rgba(74, 31, 184, 0.2)';
                cell.style.boxShadow = 'inset 0 0 20px rgba(133, 87, 255, 0.1)';
            });
        });
        
        row.addEventListener('mouseleave', () => {
            const cells = row.querySelectorAll('td');
            cells.forEach(cell => {
                cell.style.background = 'transparent';
                cell.style.boxShadow = 'none';
            });
        });
    });
}

// Form Validation
function initFormValidation() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        const inputs = form.querySelectorAll('input[required], textarea[required]');
        
        inputs.forEach(input => {
            input.addEventListener('blur', () => {
                validateInput(input);
            });
        });
        
        form.addEventListener('submit', (e) => {
            let isValid = true;
            
            inputs.forEach(input => {
                if (!validateInput(input)) {
                    isValid = false;
                }
            });
            
            if (!isValid) {
                e.preventDefault();
            }
        });
    });
}

function validateInput(input) {
    const value = input.value.trim();
    if (!value) {
        showInputError(input, 'Field ini wajib diisi');
        return false;
    }

    if (input.type === 'email' && !isValidEmail(value)) {
        showInputError(input, 'Format email tidak valid');
        return false;
    }

    if (input.type === 'tel' && !isValidPhone(value)) {
        showInputError(input, 'Format nomor HP tidak valid');
        return false;
    }

    removeInputError(input);
    return true;
}

function showInputError(input, message) {
    const formGroup = input.closest('.form-group');
    formGroup?.classList.add('error');
    
    let errorDiv = formGroup?.querySelector('.error-message');
    if (!errorDiv) {
        errorDiv = document.createElement('div');
        errorDiv.className = 'error-message text-red-500 text-sm mt-1';
        formGroup?.appendChild(errorDiv);
    }
    errorDiv.textContent = message;
    input.classList.add('border-red-500');
}

function removeInputError(input) {
    const formGroup = input.closest('.form-group');
    formGroup?.classList.remove('error');
    formGroup?.querySelector('.error-message')?.remove();
}


// Alert System
function initAlertSystem() {
    const alerts = document.querySelectorAll('.alert');
    
    alerts.forEach(alert => {
        const closeBtn = document.createElement('button');
        closeBtn.innerHTML = '×';
        closeBtn.className = 'float-right text-lg font-semibold leading-none';
        alert.insertBefore(closeBtn, alert.firstChild);
        
        closeBtn.addEventListener('click', () => {
            alert.remove();
        });
        
        // Auto hide after 5s
        setTimeout(() => {
            alert.remove();
        }, 5000);
    });
}

// Utility Functions
function isValidEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function isValidPhone(phone) {
    return /^(\+62|62|0)[0-9]{9,12}$/.test(phone.replace(/\s/g, ''));
}

// Add loading states to buttons
document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', e => {
        const btn = form.querySelector('[type="submit"]');
        if (btn) {
            btn.disabled = true;
            btn.classList.add('opacity-75');
            btn.textContent = 'Memproses...';
        }
    });
});

// --- React UMD widget (no build required) ---
// This will render a compact orders list if React & ReactDOM are loaded and window.__ORDERS__ exists.
(function(){
    function renderOrdersWithReact(orders) {
        if (!orders) return;
        const rootEl = document.getElementById('orders-react-root');
        if (!rootEl) return;

        // Wait for React & ReactDOM from CDN if not already present
        function ensureReact(cb) {
            if (window.React && window.ReactDOM) return cb();

            const reactScript = document.createElement('script');
            reactScript.src = 'https://unpkg.com/react@18/umd/react.production.min.js';
            reactScript.crossOrigin = '';
            document.head.appendChild(reactScript);

            const domScript = document.createElement('script');
            domScript.src = 'https://unpkg.com/react-dom@18/umd/react-dom.production.min.js';
            domScript.crossOrigin = '';
            document.head.appendChild(domScript);

            domScript.onload = () => cb();
        }

        ensureReact(() => {
            try {
                const e = window.React.createElement;

                function OrderItem({order, index}){
                    return e('div', {className: 'p-3 border-b border-red-800/20 flex justify-between items-start'},
                        e('div', null, e('div', {className: 'text-sm font-semibold'}, `${index + 1}. ${order.nama_lengkap}`), e('div', {className: 'text-xs text-muted mt-1'}, order.tanggal_pesan)),
                        e('div', {className: 'text-right'}, e('div', {className: 'text-sm text-red-200'}, order.nama_tanah), e('div', {className: 'text-xs text-muted mt-1'}, order.nomor_hp))
                    );
                }

                function OrdersList({orders}){
                    return e('div', null,
                        e('div', {className: 'mb-3 flex items-center justify-between'},
                            e('h3', {className: 'text-lg font-bold text-red-100'}, `Total: ${orders.length}`),
                            e('button', {className: 'btn btn-ghost', onClick: () => { const t = document.querySelector('.table-container'); t && t.scrollIntoView({behavior: 'auto'}); }}, 'Lihat tabel')
                        ),
                        e('div', {className: 'bg-transparent divide-y divide-red-800/10 rounded-md overflow-hidden'}, orders.map((o, i) => e(OrderItem, {key: i, order: o, index: i})))
                    );
                }

                // Mount
                const root = window.ReactDOM.createRoot(rootEl);
                root.render(e(OrdersList, {orders: orders}));
            } catch (err) {
                console.error('React render failed', err);
            }
        });
    }

    // Helper: parse orders JSON from script tag if not present on window
    function getOrdersFromPage() {
        if (window.__ORDERS__) return window.__ORDERS__;
        const node = document.getElementById('orders-data');
        if (!node) return null;
        try {
            return JSON.parse(node.textContent || node.innerText || 'null');
        } catch (e) {
            console.warn('Failed to parse orders JSON', e);
            return null;
        }
    }

    // Attempt to render when DOM ready
    if (document.readyState === 'complete' || document.readyState === 'interactive') {
        renderOrdersWithReact(getOrdersFromPage());
    } else {
        document.addEventListener('DOMContentLoaded', () => renderOrdersWithReact(getOrdersFromPage()));
    }
})();