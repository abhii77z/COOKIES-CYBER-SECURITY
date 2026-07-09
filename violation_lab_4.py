from flask import Flask, make_response, render_template_string

app = Flask(__name__)

# Cyber-Audit Lab 4 UI
UI = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Legacy Violation Lab | Level 4</title>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root { --danger: #70a1ff; --accent: #ff7f50; --dark: #2f3542; }
        body { font-family: 'JetBrains Mono', monospace; background: #000; color: #fff; margin: 0; padding: 40px; display: flex; flex-direction: column; align-items: center; min-height: 100vh; }
        .lab-container { border: 2px solid #70a1ff; background: rgba(112, 161, 255, 0.05); padding: 40px; border-radius: 20px; box-shadow: 0 0 30px rgba(112, 161, 255, 0.2); max-width: 650px; text-align: center; width: 100%; }
        .header { color: #70a1ff; font-size: 1.5rem; font-weight: 700; margin-bottom: 20px; text-transform: uppercase; }
        .status-box { background: rgba(0,0,0,0.5); padding: 15px; border-radius: 10px; border-left: 5px solid #70a1ff; text-align: left; margin-bottom: 15px; }
        .btn-trigger { background: #70a1ff; color: #000; border: none; padding: 15px 30px; font-size: 1rem; font-weight: 700; border-radius: 50px; cursor: pointer; transition: 0.3s; }
        .btn-trigger:hover { transform: scale(1.05); box-shadow: 0 5px 20px rgba(112, 161, 255, 0.5); }
    </style>
</head>
<body>
    <div class="lab-container">
        <div class="header">💾 Legacy & Misc Lab (Level 4)</div>
        <p>Simulation of old system cookies and miscellaneous security gaps.</p>
        
        <div class="status-box">
            <strong>Vulnerabilities included:</strong>
            <ul style="font-size: 0.85rem; color: #ced4da;">
                <li>High: ColdFusion/Legacy Session leaking</li>
                <li>High: Dev-testing cookies left in production</li>
                <li>Medium: Language settings missing security</li>
                <li>Medium: Analytics ID missing Secure flag</li>
                <li>Medium: Feature flag cookie accessible via script</li>
            </ul>
        </div>

        <button onclick="location.href='/trigger'" class="btn-trigger">Inject Legacy Violations</button>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(UI)

@app.route('/trigger')
def trigger():
    resp = make_response("<h1>Level 4 Violations Set!</h1><p><a href='/'>Back</a></p>")
    
    # 1. Legacy Session
    resp.set_cookie('CFID', '123456', secure=False, httponly=False)
    
    # 2. Dev Cookie
    resp.set_cookie('test_user_bypass', 'true', secure=False, httponly=False)
    
    # 3. Lang settings
    resp.set_cookie('app_locale', 'en_US', secure=False, httponly=False)
    
    # 4. Analytics
    resp.set_cookie('_site_metrics', 'vis_101_new', secure=False, httponly=True)
    
    # 5. Feature Flags (XSS risk)
    resp.set_cookie('ff_beta_ui', 'enabled', secure=True, httponly=False)

    return resp

if __name__ == '__main__':
    print("Level 4 Lab starting on http://localhost:8084")
    app.run(port=8084, debug=True)
