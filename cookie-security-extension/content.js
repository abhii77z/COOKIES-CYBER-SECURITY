// Content script for Cookie Security Console
console.log("Insecure Cookie Flag Enforcer content script active.");

// Detect potential security issues on the page level
if (window.location.protocol !== 'https:') {
    console.warn("DANGER: This site uses unencrypted HTTP. All cookies are vulnerable to interception!");
}

// Listen for sync messages from the main application
window.addEventListener('message', (event) => {
    if (event.data && event.data.type === 'COOKIE_ENFORCER_SYNC') {
        chrome.runtime.sendMessage({
            action: "setUserContext",
            userId: event.data.userId,
            username: event.data.username
        });
    }
});
