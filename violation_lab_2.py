from flask import Flask, make_response, render_template_string

app = Flask(__name__)

# Cyber-Audit Lab 2 UI
UI = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Tracking Violation Lab | Level 2</title>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root { --danger: #ffa502; --accent: #7bed9f; --dark: #2f3542; }
        body { font-family: 'JetBrains Mono', monospace; background: #0f1715; color: #fff; margin: 0; padding: 40px; display: flex; flex-direction: column; align-items: center; min-height: 100vh; }
        .lab-container { border: 2px solid #eccc68; background: rgba(236, 204, 104, 0.05); padding: 40px; border-radius: 20px; box-shadow: 0 0 30px rgba(236, 204, 104, 0.2); max-width: 650px; text-align: center; width: 100%; }
        .header { color: #eccc68; font-size: 1.5rem; font-weight: 700; margin-bottom: 20px; text-transform: uppercase; }
        .status-box { background: rgba(0,0,0,0.5); padding: 15px; border-radius: 10px; border-left: 5px solid #eccc68; text-align: left; margin-bottom: 15px; }
        .btn-trigger { background: #eccc68; color: #000; border: none; padding: 15px 30px; font-size: 1rem; font-weight: 700; border-radius: 50px; cursor: pointer; transition: 0.3s; }
        .btn-trigger:hover { transform: scale(1.05); box-shadow: 0 5px 20px rgba(236, 204, 104, 0.5); }
    </style>
</head>
<body>
    <div class="lab-container">
        <div class="header">🍪 Preferences & Tracking Lab (Level 2)</div>
        <p>Simulation of insecure tracking and preference management.</p>
        
        <div class="status-box">
            <strong>Vulnerabilities included:</strong>
            <ul style="font-size: 0.85rem; color: #ced4da;">
                <li>High: User PII in insecure cookie</li>
                <li>Medium: Shopping Cart ID without Secure flag</li>
                <li>Medium: Ad Tracking cookie accessible to JS</li>
                <li>Low: User Theme preference missing security flags</li>
                <li>Critical: "Remember Me" token with NO protection</li>
            </ul>
        </div>

        <button onclick="location.href='/trigger'" class="btn-trigger">Inject Tracking Violations</button>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(UI)

@app.route('/trigger')
def trigger():
    resp = make_response("<h1>Level 2 Violations Set!</h1><p><a href='/'>Back</a></p>")
    
    # 1. Critical: Permanent Token with no security
    resp.set_cookie('remember_me_token', 'long_lived_secret_cookie_000', secure=False, httponly=False)
    
    # 2. Privacy Leak: PII in insecure cookie
    resp.set_cookie('user_email', 'victim@example.com', secure=False, httponly=True)
    
    # 3. MITM Risk: Shopping Cart
    resp.set_cookie('cart_id', 'cart_88776655', secure=False, httponly=True)
    
    # 4. XSS Risk: Ad Tracking
    resp.set_cookie('track_id', 'click_stream_data_abc', secure=True, httponly=False)
    
    # 5. Missing all: UI Prefs
    resp.set_cookie('last_viewed_module', 'admin_vulnerabilities', secure=False, httponly=False)

    return resp

if __name__ == '__main__':
    print("Level 2 Lab starting on http://localhost:8082")
    app.run(port=8082, debug=True)
