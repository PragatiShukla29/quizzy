import os
import json
import random
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Question, Score
from sqlalchemy import desc

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_super_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quiz.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Negative Marking Settings
MARKS_CORRECT = 1.0
MARKS_WRONG = -0.25
MARKS_SKIPPED = 0.0

# Questions per quiz mode
QUESTION_LIMITS = {
    'Easy':   5,
    'Medium': 10,
    'Hard':   15,
    'Mixed':  10,
}
# Timer seconds per mode
TIMER_SECONDS = {
    'Easy':   5  * 45,   # 3m 45s
    'Medium': 10 * 60,   # 10m
    'Hard':   15 * 75,   # 18m 45s
    'Mixed':  10 * 60,   # 10m
}

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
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

@app.context_processor
def inject_user():
    user = None
    if 'user_id' in session:
        user = db.session.get(User, session['user_id'])
    return dict(current_user=user)

@app.route('/')
def index():
    if 'user_id' in session:
        user = db.session.get(User, session['user_id'])
        recent_scores = Score.query.filter_by(user_id=user.id).order_by(desc(Score.timestamp)).limit(5).all()
        return render_template('index.html', recent_scores=recent_scores)
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
        else:
            new_user = User(username=username, password_hash=generate_password_hash(password))
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful!', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password_hash, request.form['password']):
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('index'))
        flash('Invalid credentials.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/start_quiz', methods=['GET', 'POST'])
@login_required
def start_quiz():
    if request.method == 'POST':
        category = request.form.get('category')
        difficulty = request.form.get('difficulty')
        
        # We store these in session to fetch questions on the next page
        session['quiz_category'] = category
        session['quiz_difficulty'] = difficulty
        return redirect(url_for('quiz'))
        
    return render_template('start_quiz.html')

@app.route('/quiz')
@login_required
def quiz():
    category = session.get('quiz_category', 'Mixed')
    difficulty = session.get('quiz_difficulty', 'Medium')

    query = Question.query
    if category != 'Mixed':
        query = query.filter_by(category=category)
    if difficulty != 'Mixed':
        query = query.filter_by(difficulty=difficulty)

    questions = query.all()

    if not questions:
        flash(f'No questions found for {category} - {difficulty}. Try another combination.', 'warning')
        return redirect(url_for('start_quiz'))

    # Shuffle for randomness, then cap to limit (no repeats)
    random.shuffle(questions)
    limit = QUESTION_LIMITS.get(difficulty, 10)
    questions = questions[:limit]

    timer_secs = TIMER_SECONDS.get(difficulty, 600)

    q_data = [{
        'id': q.id,
        'text': q.text,
        'options': {'A': q.option_a, 'B': q.option_b, 'C': q.option_c, 'D': q.option_d}
    } for q in questions]

    return render_template(
        'quiz.html',
        questions_json=json.dumps(q_data),
        category=category,
        difficulty=difficulty,
        timer_secs=timer_secs,
        total_questions=len(questions)
    )

@app.route('/submit_quiz', methods=['POST'])
@login_required
def submit_quiz():
    # Expecting JSON like: {"answers": {"1": "A", "2": "C"}, "time_spent": 120}
    data = request.json
    answers = data.get('answers', {})
    category = session.get('quiz_category', 'Mixed')
    difficulty = session.get('quiz_difficulty', 'Medium')
    
    # Fetch original questions used in this quiz
    question_ids = list(answers.keys())
    if not question_ids:
        # User submitted without answering any? Still need to fetch all questions to know total.
        # But we don't know which questions were served since they are stateless.
        # For simplicity, we assume they passed all question IDs in the payload even if unanswered.
        pass

    # To be safe, we expect the frontend to send all question IDs it received
    all_q_ids = data.get('question_ids', [])
    questions = Question.query.filter(Question.id.in_(all_q_ids)).all()
    
    correct_count = 0
    wrong_count = 0
    skipped_count = 0
    
    results_data = []
    
    for q in questions:
        ans = answers.get(str(q.id))
        is_correct = False
        
        if not ans:
            skipped_count += 1
        elif ans == q.correct_option:
            correct_count += 1
            is_correct = True
        else:
            wrong_count += 1
            
        results_data.append({
            'question': q.text,
            'user_answer': ans,
            'correct_answer': q.correct_option,
            'is_correct': is_correct,
            'options': {'A': q.option_a, 'B': q.option_b, 'C': q.option_c, 'D': q.option_d}
        })
        
    final_score = (correct_count * MARKS_CORRECT) + (wrong_count * MARKS_WRONG)
    total_questions = len(questions)
    accuracy = (correct_count / total_questions * 100) if total_questions > 0 else 0
    
    new_score = Score(
        user_id=session['user_id'],
        category=category,
        difficulty=difficulty,
        correct_count=correct_count,
        wrong_count=wrong_count,
        skipped_count=skipped_count,
        total=total_questions,
        score=final_score,
        accuracy=accuracy
    )
    db.session.add(new_score)
    db.session.commit()

    # Store results in the DB-backed Score object is not needed here;
    # We pass results via a query on the result page using question_ids from the score.
    # We store a minimal list of (q_id, user_answer) pairs in session to avoid cookie overflow.
    session['last_answers'] = {str(k): v for k, v in answers.items()}
    session['last_qids'] = all_q_ids
    return jsonify({"redirect": url_for('result', score_id=new_score.id)})

@app.route('/result/<int:score_id>')
@login_required
def result(score_id):
    score_obj = db.session.get(Score, score_id)
    if score_obj is None:
        flash('Result not found.', 'danger')
        return redirect(url_for('index'))
    if score_obj.user_id != session['user_id'] and not session.get('is_admin'):
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))

    # Rebuild results_data from session-stored answers + question IDs
    results_data = None
    last_answers = session.get('last_answers')
    last_qids = session.get('last_qids')
    if last_answers is not None and last_qids is not None:
        questions = Question.query.filter(Question.id.in_(last_qids)).all()
        # Preserve order from last_qids
        q_map = {q.id: q for q in questions}
        results_data = []
        for qid in last_qids:
            q = q_map.get(int(qid))
            if not q:
                continue
            ans = last_answers.get(str(qid))
            is_correct = ans == q.correct_option
            results_data.append({
                'question': q.text,
                'user_answer': ans,
                'correct_answer': q.correct_option,
                'is_correct': is_correct,
                'options': {'A': q.option_a, 'B': q.option_b, 'C': q.option_c, 'D': q.option_d}
            })

    return render_template('result.html', score=score_obj, results_data=results_data)

@app.route('/leaderboard')
def leaderboard():
    top_scores = Score.query.order_by(desc(Score.score), Score.timestamp).limit(10).all()
    return render_template('leaderboard.html', top_scores=top_scores)

@app.route('/admin')
@admin_required
def admin():
    questions = Question.query.all()
    return render_template('admin.html', questions=questions)

@app.route('/admin/add', methods=['POST'])
@admin_required
def add_question():
    new_q = Question(
        text=request.form['text'],
        option_a=request.form['option_a'],
        option_b=request.form['option_b'],
        option_c=request.form['option_c'],
        option_d=request.form['option_d'],
        correct_option=request.form['correct_option'],
        category=request.form['category'],
        difficulty=request.form['difficulty']
    )
    db.session.add(new_q)
    db.session.commit()
    flash('Question added!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/delete/<int:q_id>')
@admin_required
def delete_question(q_id):
    q = db.session.get(Question, q_id)
    if q is None:
        flash('Question not found.', 'danger')
        return redirect(url_for('admin'))
    db.session.delete(q)
    db.session.commit()
    flash('Question deleted.', 'info')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    os.makedirs('instance', exist_ok=True)
    # Auto-initialize DB on first run
    with app.app_context():
        from models import db as _db
        _db.create_all()
        from werkzeug.security import generate_password_hash as _gph
        admin_check = User.query.filter_by(username='admin').first()
        if not admin_check:
            admin_user = User(username='admin', password_hash=_gph('admin'), is_admin=True)
            _db.session.add(admin_user)
            _db.session.commit()
            print("Default admin created: username='admin', password='admin'")
    app.run(debug=True)
