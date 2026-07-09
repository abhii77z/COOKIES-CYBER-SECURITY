from flask import Flask, make_response, render_template_string

app = Flask(__name__)

# Cyber-Audit Lab 3 UI
UI = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>API Violation Lab | Level 3</title>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root { --danger: #ff4757; --accent: #1e90ff; --dark: #2f3542; }
        body { font-family: 'JetBrains Mono', monospace; background: #050510; color: #fff; margin: 0; padding: 40px; display: flex; flex-direction: column; align-items: center; min-height: 100vh; }
        .lab-container { border: 2px solid #ff4757; background: rgba(255, 71, 87, 0.05); padding: 40px; border-radius: 20px; box-shadow: 0 0 30px rgba(255, 71, 87, 0.2); max-width: 650px; text-align: center; width: 100%; }
        .header { color: #ff4757; font-size: 1.5rem; font-weight: 700; margin-bottom: 20px; text-transform: uppercase; }
        .status-box { background: rgba(0,0,0,0.5); padding: 15px; border-radius: 10px; border-left: 5px solid #ff4757; text-align: left; margin-bottom: 15px; }
        .btn-trigger { background: #ff4757; color: white; border: none; padding: 15px 30px; font-size: 1rem; font-weight: 700; border-radius: 50px; cursor: pointer; transition: 0.3s; }
        .btn-trigger:hover { transform: scale(1.05); box-shadow: 0 5px 20px rgba(255, 71, 87, 0.5); }
    </style>
</head>
<body>
    <div class="lab-container">
        <div class="header">📡 API & Cross-Site Lab (Level 3)</div>
        <p>Simulation of API keys and Cross-Site token leaks.</p>
        
        <div class="status-box">
            <strong>Vulnerabilities included:</strong>
            <ul style="font-size: 0.85rem; color: #ced4da;">
                <li>Critical: API Backend Key in JS-accessible cookie</li>
                <li>Critical: Internal Service Token missing Secure flag</li>
                <li>High: Debug metadata set without security</li>
                <li>High: Cross-Origin token missing SameSite restrictions</li>
                <li>Medium: Versioning cookie missing all flags</li>
            </ul>
        </div>

        <button onclick="location.href='/trigger'" class="btn-trigger">Inject API Violations</button>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(UI)

@app.route('/trigger')
def trigger():
    resp = make_response("<h1>Level 3 Violations Set!</h1><p><a href='/'>Back</a></p>")
    
    # 1. API Leak (XSS vulnerable)
    resp.set_cookie('internal_api_key', 'sk_live_51Mxyz_internal_only', secure=True, httponly=False)
    
    # 2. Service Token (MITM vulnerable)
    resp.set_cookie('service_discovery_token', 'node_cluster_auth_77', secure=False, httponly=True)
    
    # 3. Debug Info (No security)
    resp.set_cookie('debug_mode_enabled', 'true', secure=False, httponly=False)
    
    # 4. SameSite Policy Violation
    resp.set_cookie('legacy_api_bridge', 'bridge_auth_val', secure=True, httponly=True, samesite='None')
    
    # 5. Missing all
    resp.set_cookie('api_version_hint', 'v2.4.beta', secure=False, httponly=False)

    return resp

if __name__ == '__main__':
    print("Level 3 Lab starting on http://localhost:8083")
    app.run(port=8083, debug=True)
