// Popup logic for Cookie Security Console

document.addEventListener('DOMContentLoaded', async () => {
    // UI Elements
    const scanBtn = document.getElementById('scan-btn');
    const exportBtn = document.getElementById('export-btn');
    const savePoliciesBtn = document.getElementById('save-policies');
    const cookieList = document.getElementById('cookie-list');
    const currentDomainSpan = document.getElementById('current-domain');

    const totalCount = document.getElementById('total-cookies');
    const secureCount = document.getElementById('secure-cookies');
    const insecureCount = document.getElementById('insecure-cookies');

    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    let currentCookies = [];
    let currentPolicies = {};

    // Tab Switching
    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            tabButtons.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById(btn.dataset.tab).classList.add('active');
        });
    });

    // Load Policies
    const data = await chrome.storage.local.get("policies");
    if (data.policies) {
        currentPolicies = data.policies;
        document.getElementById('policy-secure').checked = data.policies.enforceSecure;
        document.getElementById('policy-httponly').checked = data.policies.enforceHttpOnly;
        document.getElementById('policy-samesite').checked = data.policies.enforceSameSite;
        document.getElementById('policy-samesite-value').value = data.policies.preferredSameSite;
    }

    // Save Policies
    savePoliciesBtn.addEventListener('click', async () => {
        const policies = {
            enforceSecure: document.getElementById('policy-secure').checked,
            enforceHttpOnly: document.getElementById('policy-httponly').checked,
            enforceSameSite: document.getElementById('policy-samesite').checked,
            preferredSameSite: document.getElementById('policy-samesite-value').value
        };
        currentPolicies = policies;
        await chrome.storage.local.set({ policies });
        alert("Policies saved successfully!");
        scanAndRender(); // Re-scan with new policies
    });

    // Scan Function
    async function scanAndRender() {
        scanBtn.disabled = true;
        scanBtn.textContent = "Scanning...";

        try {
            const response = await chrome.runtime.sendMessage({ action: "scanCurrentTab" });

            if (response.error) {
                currentDomainSpan.textContent = "Error: " + response.error;
                return;
            }

            currentDomainSpan.textContent = response.domain;
            currentCookies = response.cookies;
            renderCookies(currentCookies);
        } catch (err) {
            console.error(err);
        } finally {
            scanBtn.disabled = false;
            scanBtn.textContent = "🔍 Rescan Current Site";
        }
    }

    function renderCookies(cookies) {
        cookieList.innerHTML = '';
        if (cookies.length === 0) {
            cookieList.innerHTML = '<div class="empty-state">No cookies found for this domain.</div>';
            totalCount.textContent = '0';
            secureCount.textContent = '0';
            insecureCount.textContent = '0';
            return;
        }

        let secureVal = 0;
        let insecureVal = 0;

        cookies.forEach(cookie => {
            const issues = getIssues(cookie, currentPolicies);
            const severity = getSeverity(issues);

            const isSecure = cookie.secure;
            const isHttpOnly = cookie.httpOnly;
            const sameSiteTag = (cookie.sameSite || 'None').charAt(0).toUpperCase() + (cookie.sameSite || 'None').slice(1);

            if (severity === 'LOW') secureVal++;
            else insecureVal++;

            const item = document.createElement('div');
            item.className = 'cookie-item';
            item.innerHTML = `
                <div class="cookie-header">
                    <span class="cookie-name">${cookie.name}</span>
                    <span class="badge ${severity.toLowerCase()}">${severity}</span>
                </div>
                <div class="flag-pills">
                    <span class="pill ${isSecure ? 'active' : ''}">Secure</span>
                    <span class="pill ${isHttpOnly ? 'active' : ''}">HttpOnly</span>
                    <span class="pill ${(cookie.sameSite && cookie.sameSite.toLowerCase() !== 'no_restriction') ? 'active' : ''}">SameSite: ${sameSiteTag}</span>
                </div>
                ${issues.length > 0 ? `<div style="color: #ef4444; font-size: 0.75rem; margin-top: 8px; font-weight: 600;">• ${issues.join('<br>• ')}</div>` : ''}
            `;
            cookieList.appendChild(item);
        });

        totalCount.textContent = cookies.length;
        secureCount.textContent = secureVal;
        insecureCount.textContent = insecureVal;
    }

    function getIssues(cookie, policies) {
        let issues = [];
        const enforceSecure = policies.enforceSecure !== false;
        const enforceHttpOnly = policies.enforceHttpOnly !== false;
        const enforceSameSite = policies.enforceSameSite !== false;
        const preferredSS = policies.preferredSameSite || "Strict";

        if (enforceSecure && !cookie.secure) issues.push("Missing Secure flag (Risk: MITM)");
        if (enforceHttpOnly && !cookie.httpOnly) issues.push("Missing HttpOnly flag (Risk: XSS)");

        if (enforceSameSite) {
            const current = (cookie.sameSite || "no_restriction").toLowerCase();
            if (current === "no_restriction") {
                issues.push("Weak SameSite policy (Risk: CSRF)");
            } else if (preferredSS === "Strict" && current !== "strict") {
                issues.push(`SameSite is ${current} but policy requires Strict`);
            }
        }
        return issues;
    }

    function getSeverity(issues) {
        if (issues.some(i => i.includes("Secure"))) return "HIGH";
        if (issues.length > 0) return "MEDIUM";
        return "LOW";
    }

    // Export Function
    exportBtn.addEventListener('click', () => {
        if (currentCookies.length === 0) return alert("No data to export");

        const report = {
            domain: currentDomainSpan.textContent,
            scanTime: new Date().toISOString(),
            cookies: currentCookies.map(c => ({
                name: c.name,
                secure: c.secure,
                httpOnly: c.httpOnly,
                sameSite: c.sameSite,
                issues: getIssues(c)
            }))
        };

        const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `cookie-report-${report.domain}-${Date.now()}.json`;
        a.click();
    });

    scanBtn.addEventListener('click', scanAndRender);

    // Initial Scan
    scanAndRender();
});
