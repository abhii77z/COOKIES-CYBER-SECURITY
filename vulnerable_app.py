from flask import Flask, make_response, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Vulnerable Cookie Lab</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f0f2f5; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .card { background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); text-align: center; max-width: 400px; }
        h1 { color: #d9534f; margin-bottom: 1rem; }
        p { color: #666; line-height: 1.5; }
        .btn { display: inline-block; background: #0275d8; color: white; padding: 10px 20px; border-radius: 5px; text-decoration: none; margin-top: 20px; font-weight: bold; }
        .cookie-list { text-align: left; background: #eee; padding: 10px; border-radius: 5px; margin-top: 15px; font-family: monospace; font-size: 0.8rem; }
    </style>
</head>
<body>
    <div class="card">
        <h1>Vulnerable Lab</h1>
        <p>This website is intentionally insecure for testing <strong>Insecure Cookie Flag Enforcer</strong>.</p>
        <div class="cookie-list">
            <strong>Cookies Set:</strong><br>
            - session_id (Missing Secure/HttpOnly/SameSite)<br>
            - user_preference (Missing HttpOnly)
        </div>
        <a href="/set-insecure-cookies" class="btn">Trigger Insecure Cookies</a>
        <p style="margin-top: 15px; font-size: 0.75rem;">Check your extension popup after clicking!</p>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/set-insecure-cookies')
def set_cookies():
    resp = make_response("<h1>Cookies have been set!</h1><p><a href='/'>Go back</a></p>")
    
    # Intentionally INSECURE cookies
    # No secure=True, no httponly=True, no samesite
    resp.set_cookie('vulnerable_session_id', 'admin_12345')
    
    # Partly insecure
    resp.set_cookie('user_theme', 'dark', secure=True) # Missing HttpOnly
    
    return resp

if __name__ == '__main__':
    # Running on a different port than the main app
    print("Starting Vulnerable Test Lab on http://localhost:8080")
    app.run(port=8080)
