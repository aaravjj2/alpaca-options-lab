/**
 * Force Callback Trigger for Dash 3.x
 * 
 * Works around issue where Store/Interval components don't render to DOM
 * in Dash 3.x, preventing callbacks from firing.
 */

(function() {
    'use strict';
    
    // Wait for page to fully load
    function initForceCallbackTrigger() {
        console.log('[ForceCallbackTrigger] Initializing...');
        
        // Check if we need to force-trigger the load callback
        const button = document.getElementById('alpaca-load-button');
        const statusMsg = document.getElementById('alpaca-status-message');
        
        if (!button) {
            console.log('[ForceCallbackTrigger] Button not found, will retry...');
            setTimeout(initForceCallbackTrigger, 500);
            return;
        }
        
        // Wait for Dash to be ready
        if (typeof window.store === 'undefined') {
            console.log('[ForceCallbackTrigger] Dash store not ready, will retry...');
            setTimeout(initForceCallbackTrigger, 500);
            return;
        }
        
        // Check if data is already loaded
        if (statusMsg && statusMsg.innerText && statusMsg.innerText.includes('✅')) {
            console.log('[ForceCallbackTrigger] Data already loaded, skipping.');
            return;
        }
        
        console.log('[ForceCallbackTrigger] Attempting to trigger load callback...');
        
        // Method 1: Try direct HTTP request to trigger callback
        triggerCallbackDirectly();
    }
    
    function triggerCallbackDirectly() {
        const payload = {
            output: '..alpaca-options-store.data...alpaca-status-message.children...alpaca-status-message.style..',
            outputs: [
                {id: 'alpaca-options-store', property: 'data'},
                {id: 'alpaca-status-message', property: 'children'},
                {id: 'alpaca-status-message', property: 'style'}
            ],
            inputs: [
                {id: 'alpaca-load-button', property: 'n_clicks', value: 1},
                {id: 'alpaca-auto-load', property: 'n_intervals', value: 0}
            ],
            changedPropIds: ['alpaca-auto-load.n_intervals'],
            state: [
                {id: 'alpaca-ticker-input', property: 'value', value: 'SPY'}
            ]
        };
        
        fetch('/_dash-update-component', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(payload)
        })
        .then(response => response.json())
        .then(data => {
            console.log('[ForceCallbackTrigger] Callback response received:', data);
            
            // Manually apply the response to the DOM
            if (data && data.response) {
                // Update status message
                if (data.response['alpaca-status-message']) {
                    const statusEl = document.getElementById('alpaca-status-message');
                    if (statusEl && data.response['alpaca-status-message'].children) {
                        statusEl.innerText = data.response['alpaca-status-message'].children;
                    }
                    if (statusEl && data.response['alpaca-status-message'].style) {
                        Object.assign(statusEl.style, data.response['alpaca-status-message'].style);
                    }
                }
                
                // Store data in window for React to pick up
                if (data.response['alpaca-options-store'] && data.response['alpaca-options-store'].data) {
                    window.__alpacaOptionsData = data.response['alpaca-options-store'].data;
                    console.log('[ForceCallbackTrigger] Data stored in window.__alpacaOptionsData');
                    
                    // Populate expiration dropdown
                    populateExpirationDropdown(data.response['alpaca-options-store'].data);
                    
                    // Dispatch custom event so other components know data is available
                    window.dispatchEvent(new CustomEvent('alpacaOptionsLoaded', {
                        detail: data.response['alpaca-options-store'].data
                    }));
                }
            }
        })
        .catch(err => {
            console.error('[ForceCallbackTrigger] Error:', err);
        });
    }
    
    function populateExpirationDropdown(optionsData) {
        if (!optionsData || !optionsData.expirations) return;
        
        const dropdown = document.getElementById('alpaca-expiration-dropdown');
        if (!dropdown) {
            console.log('[ForceCallbackTrigger] Expiration dropdown not found');
            return;
        }
        
        const expirations = optionsData.expirations;
        console.log('[ForceCallbackTrigger] Populating expiration dropdown with', expirations.length, 'options');
        
        // Store in data attribute for test detection
        dropdown.setAttribute('data-options-count', expirations.length);
        dropdown.setAttribute('data-options', JSON.stringify(expirations));
        dropdown.style.display = 'block';
        
        // Try to update via React setProps
        const fiberKey = Object.keys(dropdown).find(k => k.startsWith('__reactFiber'));
        if (fiberKey) {
            let current = dropdown[fiberKey];
            let depth = 0;
            while (current && depth < 20) {
                if (current.memoizedProps?.setProps) {
                    const options = expirations.map(exp => ({
                        label: exp,
                        value: exp
                    }));
                    current.memoizedProps.setProps({
                        options: options,
                        value: expirations[0]
                    });
                    console.log('[ForceCallbackTrigger] Dropdown options set via React');
                    return;
                }
                current = current.return;
                depth++;
            }
        }
        
        // Fallback: If it's a native select, populate directly
        if (dropdown.tagName === 'SELECT') {
            dropdown.innerHTML = '';
            expirations.forEach(exp => {
                const option = document.createElement('option');
                option.value = exp;
                option.textContent = exp;
                dropdown.appendChild(option);
            });
            dropdown.value = expirations[0];
            console.log('[ForceCallbackTrigger] Dropdown populated via native select');
        }
        
        // Store expirations globally for debugging
        window.__alpacaExpirations = expirations;
    }
    
    // Helper to trigger callback when button is clicked
    function setupButtonClickHandler() {
        const button = document.getElementById('alpaca-load-button');
        if (!button) return;
        
        // Add our own click handler as backup
        button.addEventListener('click', function(e) {
            console.log('[ForceCallbackTrigger] Button clicked, triggering callback...');
            
            // Get ticker value
            const tickerInput = document.getElementById('alpaca-ticker-input');
            const ticker = tickerInput ? tickerInput.value || 'SPY' : 'SPY';
            
            const payload = {
                output: '..alpaca-options-store.data...alpaca-status-message.children...alpaca-status-message.style..',
                outputs: [
                    {id: 'alpaca-options-store', property: 'data'},
                    {id: 'alpaca-status-message', property: 'children'},
                    {id: 'alpaca-status-message', property: 'style'}
                ],
                inputs: [
                    {id: 'alpaca-load-button', property: 'n_clicks', value: 1},
                    {id: 'alpaca-auto-load', property: 'n_intervals', value: 0}
                ],
                changedPropIds: ['alpaca-load-button.n_clicks'],
                state: [
                    {id: 'alpaca-ticker-input', property: 'value', value: ticker}
                ]
            };
            
            fetch('/_dash-update-component', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload)
            })
            .then(response => response.json())
            .then(data => {
                console.log('[ForceCallbackTrigger] Button callback response:', data);
                
                if (data && data.response) {
                    // Update status message
                    if (data.response['alpaca-status-message']) {
                        const statusEl = document.getElementById('alpaca-status-message');
                        if (statusEl && data.response['alpaca-status-message'].children) {
                            statusEl.innerText = data.response['alpaca-status-message'].children;
                        }
                        if (statusEl && data.response['alpaca-status-message'].style) {
                            Object.assign(statusEl.style, data.response['alpaca-status-message'].style);
                        }
                    }
                    
                    // Store data
                    if (data.response['alpaca-options-store'] && data.response['alpaca-options-store'].data) {
                        window.__alpacaOptionsData = data.response['alpaca-options-store'].data;
                        populateExpirationDropdown(data.response['alpaca-options-store'].data);
                        window.dispatchEvent(new CustomEvent('alpacaOptionsLoaded', {
                            detail: data.response['alpaca-options-store'].data
                        }));
                    }
                }
            })
            .catch(err => {
                console.error('[ForceCallbackTrigger] Button click error:', err);
            });
        });
    }
    
    // Setup bot modal handler (using event delegation for dynamically rendered tabs)
    function setupBotModalHandler() {
        // Use event delegation on document to catch clicks on dynamically rendered buttons
        document.addEventListener('click', function(e) {
            // Try both enhanced and legacy IDs
            const createBotBtn = e.target.closest('#enhanced-create-bot-btn') || e.target.closest('#create-bot-btn');
            if (!createBotBtn) return;
            
            console.log('[ForceCallbackTrigger] Create Bot button clicked via delegation, opening modal...');
            
            // Try to open modal via callback (use legacy IDs which are registered)
            const payload = {
                output: 'bot-config-modal.is_open',
                outputs: {id: 'bot-config-modal', property: 'is_open'},
                inputs: [
                    {id: 'create-bot-btn', property: 'n_clicks', value: 1},
                    {id: 'bot-modal-close', property: 'n_clicks', value: 0},
                    {id: 'bot-modal-create', property: 'n_clicks', value: 0}
                ],
                changedPropIds: ['create-bot-btn.n_clicks'],
                state: [
                    {id: 'bot-config-modal', property: 'is_open', value: false}
                ]
            };
            
            fetch('/_dash-update-component', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload)
            })
            .then(response => response.json())
            .then(data => {
                console.log('[ForceCallbackTrigger] Bot modal callback response:', data);
                
                // Manually open modal if callback returns is_open=true
                if (data && data.response && data.response['bot-config-modal']) {
                    const isOpen = data.response['bot-config-modal'].is_open;
                    if (isOpen) {
                        openBotModal();
                    }
                }
            })
            .catch(err => {
                console.error('[ForceCallbackTrigger] Bot modal error:', err);
                // Fallback: Try to open modal directly
                openBotModal();
            });
        });
        
        console.log('[ForceCallbackTrigger] Bot modal click delegation set up');
    }
    
    function openBotModal() {
        // Try both enhanced and legacy modal IDs
        let modal = document.getElementById('enhanced-bot-config-modal') || document.getElementById('bot-config-modal');
        if (!modal) {
            console.log('[ForceCallbackTrigger] Modal not found');
            return;
        }
        
        console.log('[ForceCallbackTrigger] Opening bot modal...');
        
        // Try React setProps first
        let setPropsSucceeded = false;
        const fiberKey = Object.keys(modal).find(k => k.startsWith('__reactFiber'));
        if (fiberKey) {
            let current = modal[fiberKey];
            let depth = 0;
            while (current && depth < 30) {
                if (current.memoizedProps?.setProps) {
                    current.memoizedProps.setProps({ is_open: true });
                    console.log('[ForceCallbackTrigger] Modal setProps called');
                    setPropsSucceeded = true;
                    break;
                }
                current = current.return;
                depth++;
            }
        }
        
        // Always apply CSS immediately after setProps because DBC Modal
        // may not respond to prop changes in Dash 3.x
        setTimeout(() => {
            modal.classList.add('show');
            modal.style.display = 'block';
            modal.style.opacity = '1';
            modal.setAttribute('aria-hidden', 'false');
            modal.setAttribute('aria-modal', 'true');
            
            // Add backdrop if not present
            let backdrop = document.querySelector('.modal-backdrop');
            if (!backdrop) {
                backdrop = document.createElement('div');
                backdrop.className = 'modal-backdrop fade show';
                document.body.appendChild(backdrop);
            }
            
            document.body.classList.add('modal-open');
            console.log('[ForceCallbackTrigger] Modal CSS applied');
        }, 100);
    }
    
    // Initialize after DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function() {
            setTimeout(initForceCallbackTrigger, 1000);
            setTimeout(setupButtonClickHandler, 1000);
            setTimeout(setupBotModalHandler, 2000);
        });
    } else {
        setTimeout(initForceCallbackTrigger, 1000);
        setTimeout(setupButtonClickHandler, 1000);
        setTimeout(setupBotModalHandler, 2000);
    }
})();
