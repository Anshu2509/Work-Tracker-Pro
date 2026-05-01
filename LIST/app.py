import os
import smtplib
import threading
from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from flask import Flask, jsonify, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from apscheduler.schedulers.background import BackgroundScheduler

app = Flask(__name__)
# Required for session security
app.config['SECRET_KEY'] = 'work-tracker-pro-secure-key-2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# ─── Models ──────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    tasks = db.relationship('Task', backref='owner', lazy=True)

class Task(db.Model):
    id        = db.Column(db.Integer, primary_key=True)
    task_name = db.Column(db.String(300), nullable=False)
    due_date  = db.Column(db.String(10),  nullable=False)
    due_time  = db.Column(db.String(5),   nullable=False)
    priority  = db.Column(db.String(10),  default='Medium')
    email     = db.Column(db.String(120), nullable=False)
    reminded  = db.Column(db.Boolean,     default=False)
    warned    = db.Column(db.Boolean,     default=False)
    user_id   = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def to_dict(self):
        return {
            'id': self.id, 'task_name': self.task_name, 'due_date': self.due_date,
            'due_time': self.due_time, 'priority': self.priority, 'email': self.email,
            'reminded': self.reminded, 'warned': self.warned
        }

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()

# ─── Navigation Flow Routes ──────────────────────────────────────────────────

@app.route('/')
def home():
    # If already logged in, go to dashboard. If not, go to signup.
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    return redirect(url_for('signup'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(username=username).first()
        if user_exists:
            return "Error: Username already exists. Please go back and try another."
        
        hashed_pw = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        # After Register -> Redirect to Login
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            # After Login -> Redirect to Dashboard
            return redirect(url_for('index'))
        else:
            return "Invalid credentials. Please go back and try again."
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def index():
    # The Main Page
    return render_template('index.html', name=current_user.username)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# ─── API Endpoints ───────────────────────────────────────────────────────────

@app.route('/tasks', methods=['GET'])
@login_required
def get_tasks():
    tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.due_date, Task.due_time).all()
    return jsonify([t.to_dict() for t in tasks])

@app.route('/tasks', methods=['POST'])
@login_required
def add_task():
    data = request.get_json()
    # Check if we are receiving all 4 required fields from JS
    if not data or not all(k in data for k in ('task_name', 'due_date', 'due_time', 'email')):
        return jsonify({'error': 'Missing fields'}), 400

    task = Task(
        task_name=data['task_name'],
        due_date=data['due_date'],
        due_time=data['due_time'],
        email=data['email'],
        priority=data.get('priority', 'Medium'),
        user_id=current_user.id # This connects the task to YOU
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    return jsonify({'deleted': task_id})

# ─── Email & Scheduler ───────────────────────────────────────────────────────
SMTP_USER = "your_email@gmail.com"
SMTP_PASSWORD = "your_app_password"

def _send_email(subject, body_html, recipient):
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'], msg['From'], msg['To'] = subject, SMTP_USER, recipient
        msg.attach(MIMEText(body_html, 'html'))
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_USER, recipient, msg.as_string())
    except Exception as exc: print(f"[EMAIL ERROR] {exc}")

def check_reminders():
    with app.app_context():
        now = datetime.now()
        now_s, date_s = now.strftime('%H:%M'), now.strftime('%Y-%m-%d')
        warn_s = (now + timedelta(minutes=30)).strftime('%H:%M')
        tasks = Task.query.filter_by(reminded=False).all()
        for t in tasks:
            if not t.warned and t.due_date == date_s and t.due_time == warn_s:
                threading.Thread(target=_send_email, args=(f"Warning: {t.task_name}", f"Task {t.task_name} due soon!", t.email), daemon=True).start()
                t.warned = True; db.session.commit()
            if t.due_date == date_s and t.due_time == now_s:
                threading.Thread(target=_send_email, args=(f"Due: {t.task_name}", f"Task {t.task_name} is due now!", t.email), daemon=True).start()
                t.reminded = True; db.session.commit()

scheduler = BackgroundScheduler()
scheduler.add_job(check_reminders, 'interval', seconds=10)
scheduler.start()

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)