from flask import Flask, make_response, render_template_string

app = Flask(__name__)

# Cyber-Audit Lab 1 UI
UI = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Auth Violation Lab | Level 1</title>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root { --danger: #ff4757; --accent: #2ed573; --dark: #2f3542; }
        body { font-family: 'JetBrains Mono', monospace; background: #0a0a0a; color: #fff; margin: 0; padding: 40px; display: flex; flex-direction: column; align-items: center; min-height: 100vh; }
        .lab-container { border: 2px solid #3742fa; background: rgba(55, 66, 250, 0.05); padding: 40px; border-radius: 20px; box-shadow: 0 0 30px rgba(55, 66, 250, 0.2); max-width: 650px; text-align: center; width: 100%; }
        .header { color: #3742fa; font-size: 1.5rem; font-weight: 700; margin-bottom: 20px; text-transform: uppercase; }
        .status-box { background: rgba(0,0,0,0.5); padding: 15px; border-radius: 10px; border-left: 5px solid #3742fa; text-align: left; margin-bottom: 15px; }
        .btn-trigger { background: #3742fa; color: white; border: none; padding: 15px 30px; font-size: 1rem; font-weight: 700; border-radius: 50px; cursor: pointer; transition: 0.3s; }
        .btn-trigger:hover { transform: scale(1.05); box-shadow: 0 5px 20px rgba(55, 66, 250, 0.5); }
    </style>
</head>
<body>
    <div class="lab-container">
        <div class="header">🔓 Auth & Session Lab (Level 1)</div>
        <p>This lab simulates a broken authentication system with 5+ cookie violations.</p>
        
        <div class="status-box">
            <strong>Vulnerabilities included:</strong>
            <ul style="font-size: 0.85rem; color: #ced4da;">
                <li>Critical: Unsecured Admin Session</li>
                <li>Critical: Script-accessible Auth Token</li>
                <li>High: CSRF-vulnerable Login Cookie</li>
                <li>Medium: Missing Secure flag on Sensitive Data</li>
                <li>Low: Implicit SameSite on Legacy Session</li>
            </ul>
        </div>

        <button onclick="location.href='/trigger'" class="btn-trigger">Inject Auth Violations</button>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(UI)

@app.route('/trigger')
def trigger():
    resp = make_response("<h1>Level 1 Violations Set!</h1><p><a href='/'>Back</a></p>")
    
    # 1. Critical: Missing ALL flags
    resp.set_cookie('admin_session', 'super_secret_master_token_999', secure=False, httponly=False)
    
    # 2. XSS Risk: Missing HttpOnly
    resp.set_cookie('auth_token', 'jwt_payload_xyz_123', secure=True, httponly=False)
    
    # 3. MITM Risk: Missing Secure
    resp.set_cookie('user_privileges', 'read_write_delete', secure=False, httponly=True)
    
    # 4. CSRF Risk: SameSite None but NOT Secure (Modern browsers flag this)
    resp.set_cookie('cross_site_auth', 'active', secure=False, httponly=True, samesite='None')
    
    # 5. Policy Mismatch: SameSite Lax when policy might want Strict
    resp.set_cookie('login_persistence', 'true', secure=True, httponly=True, samesite='Lax')

    return resp

if __name__ == '__main__':
    print("Level 1 Lab starting on http://localhost:8081")
    app.run(port=8081, debug=True)
