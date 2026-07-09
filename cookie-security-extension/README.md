# Insecure Cookie Flag Enforcer
## Cybersecurity Cookie Security Console

The **Insecure Cookie Flag Enforcer** is a professional-grade browser extension designed to audit and enforce security best practices for HTTP cookies. It helps developers and security researchers identify cookies missing critical flags like `Secure`, `HttpOnly`, and `SameSite`.

### 🎯 Key Features
- **Real-time Cookie Scanning:** Automatically analyzes cookies on websites you visit.
- **Security Flag Detection:** Identifies missing flags that lead to XSS, CSRF, and MITM attacks.
- **Severity Assessment:** Categorizes risks into HIGH, MEDIUM, and LOW.
- **Customizable Policies:** Set your own security requirements.
- **Report Export:** Generate JSON security reports for forensics and documentation.
- **Premium UI:** Modern, clean dashboard with actionable insights.

### 🛡️ Vulnerabilities Mitigated
- **Session Hijacking:** Detected when `Secure` flag is missing on sensitive cookies.
- **Cross-Site Scripting (XSS):** Detected when `HttpOnly` flag is missing.
- **Cross-Site Request Forgery (CSRF):** Detected when `SameSite` attribute is weak or missing.

### 🚀 Quick Start
1. **Extract** the extension folder.
2. Open your browser's **Extensions** page (e.g., `chrome://extensions`).
3. Enable **Developer Mode**.
4. Click **Load unpacked** and select the extension folder.
5. Click the 🍪 icon to start scanning!

### 📂 File Structure
- `manifest.json`: Configuration and permissions.
- `background.js`: Service worker for core logic.
- `popup.html/js/css`: The main dashboard interface.
- `content.js`: Page-level security observer.
- `icons/`: Extension branding assets.

### 📄 License
This tool is for educational and security testing purposes only. Use responsibly.
