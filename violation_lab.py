from flask import Flask, make_response, render_template_string
import time

app = Flask(__name__)

# Premium Cyber-Lab UI
VULNERABLE_UI = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Policy Violation Lab | Insecure Cookie Test</title>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root { --danger: #ff4757; --warning: #ffa502; --dark: #2f3542; }
        body { font-family: 'JetBrains Mono', monospace; background: #000; color: #fff; margin: 0; padding: 40px; display: flex; flex-direction: column; justify-content: center; align-items: center; min-height: 100vh; }
        .lab-container { border: 2px solid var(--danger); background: rgba(255, 71, 87, 0.05); padding: 40px; border-radius: 20px; box-shadow: 0 0 30px rgba(255, 71, 87, 0.2); max-width: 600px; text-align: center; width: 100%; }
        .header { color: var(--danger); font-size: 1.5rem; font-weight: 700; margin-bottom: 20px; text-transform: uppercase; letter-spacing: 2px; }
        .status-box { background: rgba(0,0,0,0.5); padding: 20px; border-radius: 10px; border-left: 5px solid var(--danger); text-align: left; margin-bottom: 30px; position: relative; }
        .code { color: #747d8c; font-size: 0.85rem; background: #1e2124; padding: 10px; border-radius: 5px; margin-top: 10px; line-height: 1.4; }
        .badge { display: inline-block; padding: 4px 10px; border-radius: 4px; font-size: 0.7rem; font-weight: 700; margin-right: 5px; text-transform: uppercase; }
        .badge-danger { background: var(--danger); color: #fff; }
        .lab-nav { margin-bottom: 20px; text-align: center; }
        .nav-link { color: #a4b0be; text-decoration: none; font-size: 0.8rem; transition: 0.3s; }
        .nav-link:hover { color: var(--danger); }
        .btn-trigger { background: var(--danger); color: white; border: none; padding: 15px 30px; font-size: 1rem; font-weight: 700; border-radius: 50px; cursor: pointer; text-transform: uppercase; transition: 0.3s; box-shadow: 0 5px 15px rgba(255, 71, 87, 0.4); margin-top: 10px; }
        .btn-trigger:hover { transform: scale(1.05); box-shadow: 0 8px 25px rgba(255, 71, 87, 0.6); }
    </style>
</head>
<body>
    <div class="lab-nav">
        <a href="http://localhost:5000/dashboard" class="nav-link">← Back to Main Security Dashboard</a>
    </div>

    <div class="lab-container">
        <div class="header">⚠️ Security Violation Lab ⚠️</div>
        <p>This server is configured to set cookies that <strong>intentionally violate</strong> global security policies.</p>
        
        <div class="status-box">
            <span class="badge badge-danger">Insecure</span>
            <span class="badge badge-danger">Exploitable</span>
            <p style="margin-top: 15px; margin-bottom: 5px;">Target Cookie: <code>MALICIOUS_SESSION_ID</code></p>
            <div class="code">
                # Violation Profile:<br>
                - Secure: False (MITM Risk)<br>
                - HttpOnly: False (XSS Risk)<br>
                - SameSite: None (CSRF Risk)
            </div>
        </div>

        <button onclick="triggerViolation()" class="btn-trigger">Broadcast Insecure Cookies</button>
        
        <p style="color: #a4b0be; font-size: 0.8rem; margin-top: 25px; line-height: 1.5;">
            After clicking, the extension will detect the broadcast.<br>
            Check your <strong>Main System Dashboard -> Audit Reports</strong>
        </p>
    </div>

    <script>
        function triggerViolation() {
            window.location.href = '/execute-violation';
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(VULNERABLE_UI)

@app.route('/execute-violation')
def execute():
    # This response sets multiple cookies that violate ALL standard security flags
    resp = make_response("""
        <div style="background:#000; color:#ff4757; font-family:monospace; padding:40px; text-align:center;">
            <h1>POLICIES VIOLATED SUCCESSFULLY</h1>
            <p>Insecure cookies have been broadcasted to your browser.</p>
            <p>Scanning thread initiated...</p>
            <script>
                setTimeout(() => { window.location.href = '/'; }, 3000);
            </script>
        </div>
    """)
    
    # 1. Violates ALL flags (Secure, HttpOnly, SameSite)
    # Using samesite='None' (string) requires secure=True in modern browsers, 
    # but we will try to force it to see if it gets flagged before rejection.
    # Also setting one with NO samesite attribute (defaults to Lax)
    resp.set_cookie('MALICIOUS_SESSION_ID', 'admin_hijack_token_123', 
                    secure=False, 
                    httponly=False)
    
    # 2. Violates HttpOnly (XSS Vulnerable)
    resp.set_cookie('PLAINTEXT_USER_DATA', 'user_email=attacker@evil.com', 
                    secure=True, 
                    httponly=False)
    
    # 3. Violates SameSite explicitly (CSRF Vulnerable)
    # Note: Modern Chrome might reject this if not Secure, but we want to test detection.
    resp.set_cookie('CSRF_VULNERABLE_TOKEN', 'secret_777', 
                    secure=False, 
                    httponly=True, 
                    samesite='None')

    return resp

if __name__ == '__main__':
    # Running on 8080 to avoid conflict with the main system (5000)
    print("Vulnerability Injection Lab starting on http://localhost:8080")
    # Binding to 0.0.0.0 to ensure accessibility
    app.run(host='0.0.0.0', port=8080, debug=True)
