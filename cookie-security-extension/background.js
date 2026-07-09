const API_BASE = "http://localhost:5000/api";

chrome.runtime.onInstalled.addListener(() => {
    console.log("Insecure Cookie Flag Enforcer installed.");
    syncPolicies();
});

async function syncPolicies() {
    try {
        const response = await fetch(`${API_BASE}/get-policy`, { credentials: 'include' });
        const policy = await response.json();
        if (policy) {
            chrome.storage.local.set({
                policies: {
                    enforceSecure: !!policy.enforce_secure,
                    enforceHttpOnly: !!policy.enforce_httponly,
                    enforceSameSite: !!policy.enforce_samesite,
                    preferredSameSite: policy.preferred_samesite || "Strict"
                }
            });
            console.log("Policies synced from backend.");
        }
    } catch (error) {
        console.error("Failed to sync policies:", error);
    }
}

// Every 5 minutes sync policies
chrome.alarms.create("syncPolicy", { periodInMinutes: 5 });
chrome.alarms.onAlarm.addListener((alarm) => {
    if (alarm.name === "syncPolicy") syncPolicies();
});

// Listen for cookie changes
chrome.cookies.onChanged.addListener((changeInfo) => {
    if (changeInfo.removed) return;
    const cookie = changeInfo.cookie;
    checkAndReport(cookie);
});

// Interface for popup and content scripts
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "scanCurrentTab") {
        scanActiveTab().then(sendResponse);
        return true;
    }
    if (request.action === "setUserContext") {
        chrome.storage.local.set({
            userId: request.userId,
            username: request.username
        });
        console.log("User context synced:", request.username);
    }
});

async function checkAndReport(cookie) {
    const data = await chrome.storage.local.get(["policies", "userId"]);
    const policies = data.policies || {};
    const userId = data.userId;

    let issues = [];
    if (policies.enforceSecure && !cookie.secure) issues.push("Missing Secure flag");
    if (policies.enforceHttpOnly && !cookie.httpOnly) issues.push("Missing HttpOnly flag");
    if (policies.enforceSameSite) {
        const preferred = policies.preferredSameSite || "Strict";
        const current = (cookie.sameSite || "no_restriction").toLowerCase();

        if (current === "no_restriction" ||
            (preferred === "Strict" && current !== "strict") ||
            (preferred === "Lax" && current === "no_restriction")) {
            issues.push(`Weak SameSite attribute (Policy: ${preferred})`);
        }
    }

    if (issues.length > 0) {
        let severity = "MEDIUM";
        if (issues.some(i => i.includes("Secure"))) severity = "HIGH";

        // Report to backend
        try {
            await fetch(`${API_BASE}/report-vulnerability`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
                body: JSON.stringify({
                    userId: userId,
                    domain: cookie.domain,
                    cookies: [{
                        name: cookie.name,
                        issues: issues,
                        severity: severity
                    }]
                })
            });
        } catch (e) {
            console.warn("Could not report to backend:", e);
        }
    }
}

// Interface for popup and background tasks completed above

async function scanActiveTab() {
    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        if (!tab || !tab.url) return { error: "No active tab found" };

        const url = new URL(tab.url);
        const cookies = await chrome.cookies.getAll({ url: tab.url });

        // Report scan results to backend
        const results = [];
        const data = await chrome.storage.local.get("policies");
        const policies = data.policies || {};

        for (const cookie of cookies) {
            let issues = [];
            if (policies.enforceSecure && !cookie.secure) issues.push("Missing Secure flag");
            if (policies.enforceHttpOnly && !cookie.httpOnly) issues.push("Missing HttpOnly flag");

            if (policies.enforceSameSite) {
                const preferred = policies.preferredSameSite || "Strict";
                const current = (cookie.sameSite || "no_restriction").toLowerCase();
                if (current === "no_restriction" || (preferred === "Strict" && current !== "strict")) {
                    issues.push(`Weak SameSite attribute (Policy: ${preferred})`);
                }
            }

            if (issues.length > 0) {
                results.push({
                    name: cookie.name,
                    issues: issues,
                    severity: issues.some(i => i.includes("Secure")) ? "HIGH" : "MEDIUM"
                });
            }
        }

        if (results.length > 0) {
            const userData = await chrome.storage.local.get("userId");
            fetch(`${API_BASE}/report-vulnerability`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
                body: JSON.stringify({
                    userId: userData.userId,
                    domain: url.hostname,
                    cookies: results
                })
            }).catch(e => console.error(e));
        }

        return {
            domain: url.hostname,
            cookies: cookies,
            timestamp: new Date().toISOString()
        };
    } catch (error) {
        return { error: error.message };
    }
}
