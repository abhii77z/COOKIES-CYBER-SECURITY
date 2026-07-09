from flask import Flask, make_response, render_template_string
import time

app = Flask(__name__)

# Fintech / Banking Security Lab UI
FINTECH_UI = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>FinSafe Banking | Compliance Stress Test</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root { --primary: #00d2ff; --secondary: #3a7bd5; --accent: #fbc531; --dark: #1e272e; }
        body { font-family: 'Outfit', sans-serif; background: var(--dark); color: #fff; margin: 0; padding: 20px; display: flex; flex-direction: column; justify-content: center; align-items: center; min-height: 100vh; }
        .fin-container { background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.1); padding: 40px; border-radius: 24px; box-shadow: 0 20px 50px rgba(0,0,0,0.5); max-width: 550px; text-align: center; width: 100%; border-top: 4px solid var(--primary); }
        .logo { font-size: 2rem; font-weight: 800; background: linear-gradient(45deg, var(--primary), var(--secondary)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 20px; text-transform: uppercase; }
        .status-pill { display: inline-block; background: rgba(251, 197, 49, 0.1); color: var(--accent); padding: 6px 16px; border-radius: 50px; font-size: 0.8rem; font-weight: 700; margin-bottom: 20px; border: 1px solid var(--accent); }
        .warning-box { background: rgba(0,0,0,0.3); padding: 20px; border-radius: 12px; text-align: left; margin-bottom: 30px; border-left: 4px solid var(--accent); }
        .warning-box p { margin: 0; font-size: 0.9rem; color: #ced4da; }
        .cookie-table { width: 100%; font-size: 0.8rem; margin-top: 15px; border-collapse: collapse; }
        .cookie-table td { padding: 8px; border-bottom: 1px solid rgba(255,255,255,0.05); }
        .cookie-table .val { font-family: monospace; color: var(--primary); }
        .btn-bank { background: linear-gradient(45deg, var(--primary), var(--secondary)); color: white; border: none; padding: 18px 36px; font-size: 1rem; font-weight: 700; border-radius: 12px; cursor: pointer; transition: 0.3s; width: 100%; box-shadow: 0 10px 20px rgba(0, 210, 255, 0.3); margin-top: 10px; }
        .btn-bank:hover { transform: translateY(-3px); box-shadow: 0 15px 30px rgba(0, 210, 255, 0.5); }
        .nav-link { color: #808e9b; text-decoration: none; font-size: 0.85rem; margin-bottom: 20px; display: block; }
        .nav-link:hover { color: var(--primary); }
    </style>
</head>
<body>
    <a href="http://localhost:5000/dashboard" class="nav-link">← Return to Compliance Center</a>
    
    <div class="fin-container">
        <div class="logo">FinSafe Portal</div>
        <div class="status-pill">SCENARIO: INSECURE FINANCIAL DATA</div>
        
        <p>This portal simulates a legacy banking interface where sensitive financial tokens are broadcasted without modern flag enforcement.</p>
        
        <div class="warning-box">
            <p><strong>Exposed Assets:</strong></p>
            <table class="cookie-table">
                <tr><td>Account Hash:</td><td class="val">ACC_7721_X</td></tr>
                <tr><td>Credit Hint:</td><td class="val">VISA_..442</td></tr>
                <tr><td>Auth Method:</td><td class="val">PLAIN_SESSION</td></tr>
            </table>
        </div>

        <button onclick="distributeTokens()" class="btn-bank">Simulate Transaction & Set Cookies</button>
        
        <p style="color: #808e9b; font-size: 0.75rem; margin-top: 25px; line-height: 1.6;">
            Forensic analysis will detect: <br>
            - Lack of <code>HttpOnly</code> on account identifiers <br>
            - <code>SameSite=None</code> on sensitive financial triggers
        </p>
    </div>

    <script>
        function distributeTokens() {
            window.location.href = '/process-transaction';
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(FINTECH_UI)

@app.route('/process-transaction')
def process():
    # Simulate a transaction that sets MULTIPLE insecure cookies
    resp = make_response("""
        <div style="background:#1e272e; color:#00d2ff; font-family:'Outfit',sans-serif; padding:100px 40px; text-align:center; min-height:100vh; display:flex; flex-direction:column; justify-content:center;">
            <h1 style="font-size:3rem; margin-bottom:10px;">TRANSACTION BROADCASTED</h1>
            <p style="color:#ced4da; font-size:1.2rem;">Financial tokens have been injected into the browser state.</p>
            <p style="color:#fbc531;">Analyzing compliance status...</p>
            <script>
                setTimeout(() => { window.location.href = '/'; }, 3000);
            </script>
        </div>
    """)
    
    # 1. Broadly insecure financial session (Violates ALL)
    resp.set_cookie('FIN_SESSION_TOKEN', 'bank_auth_9988776655', 
                    secure=False, 
                    httponly=False)
    
    # 2. Sensitive data exposed to JS (Violates HttpOnly)
    resp.set_cookie('LAST_ACC_DIGITS', '4421', 
                    secure=True, 
                    httponly=False)
    
    # 3. Explicit CSRF risk (Violates SameSite)
    resp.set_cookie('TRANSACTION_ID', 'TXN_665_PENDING', 
                    secure=False, 
                    httponly=True, 
                    samesite='None')
    
    # 4. Another insecure flag
    resp.set_cookie('USER_CREDIT_LIMIT', '50000', 
                    secure=False, 
                    httponly=True)

    return resp

if __name__ == '__main__':
    # Running on 8081 to allow coexistence with other labs
    print("FinTech Violation Lab starting on http://localhost:8081")
    app.run(host='0.0.0.0', port=8081, debug=True)
