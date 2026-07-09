from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from config import Config, Database
import json
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = 'cookie-security-secret-key'

db = Database()

@app.after_request
def add_cors_headers(response):
    origin = request.headers.get('Origin')
    if origin:
        response.headers.add('Access-Control-Allow-Origin', origin)
    response.headers.add('Access-Control-Allow-Credentials', 'true')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response

# Helper for login check
def is_logged_in():
    return 'user_id' in session

def is_admin():
    return session.get('role') == 'admin'

# --- Routes ---

@app.route('/')
def index():
    if not is_logged_in():
        return redirect(url_for('login'))
    if is_admin():
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('user_dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = db.fetchone("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            # Log login activity
            db.execute("INSERT INTO logs (user_id, action, details) VALUES (%s, %s, %s)", 
                       (user['id'], 'Login', f"User {username} logged in successfully."))
            
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    if is_logged_in():
        db.execute("INSERT INTO logs (user_id, action, details) VALUES (%s, %s, %s)", 
                   (session['user_id'], 'Logout', f"User {session['username']} logged out."))
    session.clear()
    return redirect(url_for('login'))

# --- Admin Module ---

@app.route('/admin')
def admin_dashboard():
    if not is_admin(): return redirect(url_for('index'))
    
    vulns = db.fetchall("SELECT * FROM vulnerabilities ORDER BY detected_at DESC LIMIT 10")
    policies = db.fetchall("SELECT * FROM policies")
    logs = db.fetchall("SELECT l.*, u.username FROM logs l LEFT JOIN users u ON l.user_id = u.id ORDER BY timestamp DESC LIMIT 15")
    
    stats = {
        'total_vulns': db.fetchone("SELECT COUNT(*) as count FROM vulnerabilities")['count'],
        'high_severity': db.fetchone("SELECT COUNT(*) as count FROM vulnerabilities WHERE severity = 'HIGH'")['count'],
        'users_count': db.fetchone("SELECT COUNT(*) as count FROM users WHERE role = 'user'")['count'],
        'active_policies': db.fetchone("SELECT COUNT(*) as count FROM policies WHERE is_active = TRUE")['count'],
        'enforcement_on': db.fetchone("SELECT COUNT(*) as count FROM policies WHERE is_active = TRUE AND (enforce_secure=1 OR enforce_httponly=1 OR enforce_samesite=1)")['count'] > 0
    }
    
    return render_template('admin/dashboard.html', vulns=vulns, policies=policies, logs=logs, stats=stats)

@app.route('/admin/audit-reports')
def admin_audit_reports():
    if not is_admin(): return redirect(url_for('index'))
    vulns = db.fetchall("""
        SELECT v.*, u.username 
        FROM vulnerabilities v 
        LEFT JOIN users u ON v.user_id = u.id 
        ORDER BY detected_at DESC
    """)
    return render_template('admin/audit_reports.html', vulns=vulns)

@app.route('/admin/users')
def admin_user_management():
    if not is_admin(): return redirect(url_for('index'))
    users = db.fetchall("SELECT id, username, role, created_at FROM users")
    return render_template('admin/user_management.html', users=users)

@app.route('/admin/policies')
def admin_policies():
    if not is_admin(): return redirect(url_for('index'))
    policies = db.fetchall("SELECT * FROM policies")
    return render_template('admin/policies.html', policies=policies)

@app.route('/admin/policy/update', methods=['POST'])
def update_policy():
    if not is_admin(): return jsonify({'error': 'Unauthorized'}), 403
    
    policy_id = request.form.get('id')
    enforce_secure = 1 if 'enforce_secure' in request.form else 0
    enforce_httponly = 1 if 'enforce_httponly' in request.form else 0
    enforce_samesite = 1 if 'enforce_samesite' in request.form else 0
    samesite_val = request.form.get('preferred_samesite')
    
    db.execute("""
        UPDATE policies SET 
        enforce_secure = %s, enforce_httponly = %s, enforce_samesite = %s, preferred_samesite = %s 
        WHERE id = %s
    """, (enforce_secure, enforce_httponly, enforce_samesite, samesite_val, policy_id))
    
    db.execute("INSERT INTO logs (user_id, action, details) VALUES (%s, %s, %s)", 
               (session['user_id'], 'Policy Update', f"Updated policy ID {policy_id}"))
    
    flash('Policy updated successfully', 'success')
    return redirect(url_for('admin_policies'))

# --- User Module ---

@app.route('/dashboard')
def user_dashboard():
    if not is_logged_in(): return redirect(url_for('login'))
    
    # Get user's specific vulnerabilities
    vulns = db.fetchall("SELECT * FROM vulnerabilities WHERE user_id = %s ORDER BY detected_at DESC LIMIT 5", (session['user_id'],))
    
    # Get global policies (to show compliance requirements)
    policies = db.fetchall("SELECT * FROM policies WHERE is_active = TRUE")
    
    return render_template('user/dashboard.html', vulns=vulns, policies=policies)

@app.route('/user/request-scan', methods=['POST'])
def request_scan():
    if not is_logged_in(): return redirect(url_for('login'))
    
    target_url = request.form.get('url')
    if target_url:
        # Log the manual scan request
        db.execute("INSERT INTO logs (user_id, action, details) VALUES (%s, %s, %s)", 
                   (session['user_id'], 'Manual Scan Requested', f"User requested scan for: {target_url}"))
        
        flash(f'Scan request for {target_url} has been logged. Please visit the site with the extension active to complete the audit.', 'success')
    
    return redirect(url_for('user_dashboard'))

@app.route('/admin/domain-summary')
def admin_domain_summary():
    if not is_admin(): return redirect(url_for('index'))
    
    # Aggregate vulnerabilities by domain
    summary = db.fetchall("""
        SELECT domain, 
               COUNT(*) as total_issues, 
               SUM(CASE WHEN severity = 'HIGH' THEN 1 ELSE 0 END) as high_risk,
               MAX(detected_at) as last_audit
        FROM vulnerabilities 
        GROUP BY domain 
        ORDER BY high_risk DESC, total_issues DESC
    """)
    
    return render_template('admin/domain_summary.html', summary=summary)

@app.route('/user/history')
def user_history():
    if not is_logged_in(): return redirect(url_for('login'))
    
    vulns = db.fetchall("SELECT * FROM vulnerabilities WHERE user_id = %s ORDER BY detected_at DESC", (session['user_id'],))
    return render_template('user/history.html', vulns=vulns)

# --- API for Extension ---

@app.route('/api/report-vulnerability', methods=['POST'])
def report_vulnerability():
    # In a real scenario, this would use API keys, but for this project we use session or explicit userId from extension
    data = request.json
    if not data: return jsonify({'error': 'No data'}), 400
    
    # Extension now sends userId explicitly for reliability
    user_id = data.get('userId') or session.get('user_id')
    domain = data.get('domain')
    cookies = data.get('cookies', [])
    
    for cookie in cookies:
        if cookie.get('issues'):
            db.execute("""
                INSERT INTO vulnerabilities (user_id, domain, cookie_name, issues, severity)
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, domain, cookie['name'], ", ".join(cookie['issues']), cookie.get('severity', 'MEDIUM')))
            
            # Log the violation
            db.execute("INSERT INTO logs (user_id, action, details) VALUES (%s, %s, %s)", 
                       (user_id, 'Violation Detected', f"Insecure cookie '{cookie['name']}' found on {domain}"))

    return jsonify({'status': 'success', 'message': f"Reported {len(cookies)} cookies"})

@app.route('/api/get-policy', methods=['GET'])
def get_current_policy():
    policy = db.fetchone("SELECT * FROM policies WHERE is_active = TRUE LIMIT 1")
    return jsonify(policy)

if __name__ == '__main__':
    app.run(debug=True)
