import os
import sqlite3
import bcrypt
import json
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, url_for, session, flash, g

from utils.resume_parser import extract_text
from utils.skill_extractor import extract_skills, compare_skills
from utils.scoring import calculate_resume_score
from utils.jd_matcher import match_job_description
from utils.report_generator import generate_suggestions

app = Flask(__name__)
app.secret_key = 'your_super_secret_key_here' # Replace in production

DATABASE = 'database.db'
UPLOAD_FOLDER = os.path.join('static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        
        # Create Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                is_admin INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create Resumes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                filepath TEXT NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        ''')
        
        # Create Analyses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resume_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                category TEXT NOT NULL,
                extracted_text TEXT,
                skills_found TEXT,
                skills_missing TEXT,
                suggestions TEXT,
                jd_match_percentage INTEGER,
                analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (resume_id) REFERENCES resumes (id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        ''')
        
        # Default Admin Account
        cursor.execute("SELECT * FROM users WHERE email = 'admin@example.com'")
        if not cursor.fetchone():
            hashed_pw = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            cursor.execute('''
                INSERT INTO users (name, email, password, is_admin)
                VALUES (?, ?, ?, ?)
            ''', ('Admin', 'admin@example.com', hashed_pw, 1))
            
        db.commit()

# --- Auth Decorators ---
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            flash('Admin access required.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# --- ROUTES ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        db = get_db()
        cursor = db.cursor()
        
        cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
        if cursor.fetchone():
            flash('Email already registered!', 'danger')
            return redirect(url_for('signup'))
            
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute('INSERT INTO users (name, email, password) VALUES (?, ?, ?)', (name, email, hashed_pw))
        db.commit()
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['is_admin'] = user['is_admin']
            
            if user['is_admin']:
                return redirect(url_for('admin'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        SELECT a.id, r.filename, a.score, a.category, a.analyzed_at, a.jd_match_percentage
        FROM analyses a
        JOIN resumes r ON a.resume_id = r.id
        WHERE a.user_id = ?
        ORDER BY a.analyzed_at DESC
    ''', (session['user_id'],))
    history = cursor.fetchall()
    
    # Calculate averages for cards
    avg_score = 0
    if history:
        avg_score = sum(int(row['score']) for row in history) // len(history)

    return render_template('dashboard.html', history=history, avg_score=avg_score)

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if 'resume' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
            
        file = request.files['resume']
        job_role = request.form.get('job_role', 'general')
        
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
            
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add user_id to filename to prevent overwrites
            filename = f"user_{session['user_id']}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Save to Resumes table
            db = get_db()
            cursor = db.cursor()
            cursor.execute('''
                INSERT INTO resumes (user_id, filename, filepath)
                VALUES (?, ?, ?)
            ''', (session['user_id'], filename, filepath))
            resume_id = cursor.lastrowid
            
            # Start Analysis Process
            text = extract_text(filepath)
            
            if not text:
                 flash("Failed to extract text from the document.", "danger")
                 return redirect(url_for('upload'))

            skills_found = extract_skills(text)
            skill_comparison = compare_skills(skills_found, job_role)
            
            score, category, section_details = calculate_resume_score(text, skills_found)
            suggestions = generate_suggestions(score, skill_comparison['missing'], section_details)
            
            # Serialize structured data for DB storage
            skills_found_json = json.dumps(skills_found)
            skills_missing_json = json.dumps(skill_comparison['missing'])
            suggestions_json = json.dumps(suggestions)
            
            cursor.execute('''
                INSERT INTO analyses (resume_id, user_id, score, category, extracted_text, skills_found, skills_missing, suggestions)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (resume_id, session['user_id'], score, category, text, skills_found_json, skills_missing_json, suggestions_json))
            analysis_id = cursor.lastrowid
            db.commit()
            
            flash('Resume uploaded and analyzed successfully!', 'success')
            return redirect(url_for('result', analysis_id=analysis_id))
        else:
            flash('Allowed file types are pdf, docx, doc', 'danger')
            
    return render_template('upload.html')

@app.route('/result/<int:analysis_id>')
@login_required
def result(analysis_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        SELECT a.*, r.filename 
        FROM analyses a
        JOIN resumes r ON a.resume_id = r.id
        WHERE a.id = ? AND a.user_id = ?
    ''', (analysis_id, session['user_id']))
    analysis = cursor.fetchone()
    
    if not analysis:
        flash('Analysis not found or unauthorized.', 'danger')
        return redirect(url_for('dashboard'))
        
    # Deserialize JSON fields
    skills_found = json.loads(analysis['skills_found']) if analysis['skills_found'] else []
    skills_missing = json.loads(analysis['skills_missing']) if analysis['skills_missing'] else []
    suggestions = json.loads(analysis['suggestions']) if analysis['suggestions'] else []

    return render_template('result.html', analysis=analysis, skills_found=skills_found, skills_missing=skills_missing, suggestions=suggestions)

@app.route('/jd_match', methods=['GET', 'POST'])
@login_required
def jd_match():
    db = get_db()
    cursor = db.cursor()
    
    # Get user's latest resume by default
    cursor.execute('''
        SELECT * FROM analyses WHERE user_id = ? ORDER BY analyzed_at DESC LIMIT 1
    ''', (session['user_id'],))
    latest_analysis = cursor.fetchone()

    match_results = None

    if request.method == 'POST':
        jd_text = request.form['jd_text']
        analysis_id = request.form.get('analysis_id')
        
        if analysis_id:
            cursor.execute('SELECT * FROM analyses WHERE id = ? AND user_id = ?', (analysis_id, session['user_id']))
            selected_analysis = cursor.fetchone()
            
            if selected_analysis and jd_text:
                resume_text = selected_analysis['extracted_text']
                match_percentage, matched_kws, missing_kws = match_job_description(resume_text, jd_text)
                
                # Update DB with match percentage for history
                cursor.execute('UPDATE analyses SET jd_match_percentage = ? WHERE id = ?', (match_percentage, analysis_id))
                db.commit()
                
                match_results = {
                    'percentage': match_percentage,
                    'matched': matched_kws,
                    'missing': missing_kws
                }

    # Also pass a list of past analyses for the user to select from if they want to match an older one
    cursor.execute('''
        SELECT a.id, r.filename, a.analyzed_at 
        FROM analyses a JOIN resumes r ON a.resume_id = r.id 
        WHERE a.user_id = ? ORDER BY a.analyzed_at DESC
    ''', (session['user_id'],))
    user_resumes = cursor.fetchall()

    return render_template('jd_match.html', latest_analysis=latest_analysis, user_resumes=user_resumes, match_results=match_results)

@app.route('/history')
@login_required
def history():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        SELECT a.*, r.filename 
        FROM analyses a
        JOIN resumes r ON a.resume_id = r.id
        WHERE a.user_id = ?
        ORDER BY a.analyzed_at DESC
    ''', (session['user_id'],))
    history_data = cursor.fetchall()
    return render_template('history.html', history=history_data)

@app.route('/admin')
@admin_required
def admin():
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('SELECT COUNT(*) as count FROM users WHERE is_admin = 0')
    user_count = cursor.fetchone()['count']
    
    cursor.execute('SELECT COUNT(*) as count FROM resumes')
    resume_count = cursor.fetchone()['count']
    
    cursor.execute('''
        SELECT u.name, u.email, COUNT(r.id) as res_count
        FROM users u
        LEFT JOIN resumes r ON u.id = r.user_id
        WHERE u.is_admin = 0
        GROUP BY u.id
    ''')
    users = cursor.fetchall()
    
    return render_template('admin.html', user_count=user_count, resume_count=resume_count, users=users)

@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('DELETE FROM users WHERE id = ? AND is_admin = 0', (user_id,))
    db.commit()
    flash('User and their data deleted successfully.', 'success')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

