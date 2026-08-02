from flask import render_template
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import os, uuid
from werkzeug.utils import secure_filename

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

app = Flask(__name__)
app.secret_key = 'salam-alborz-secret-2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///school.db'
db = SQLAlchemy(app)

UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

class Class_(db.Model):
    __tablename__ = 'classes'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class Admin(db.Model):
    __tablename__ = 'admins'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    national_id = db.Column(db.String(10), unique=True, nullable=False)

class Teacher(db.Model):
    __tablename__ = 'teachers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    national_id = db.Column(db.String(10), unique=True, nullable=False)

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    national_id = db.Column(db.String(10), unique=True, nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    class_ = db.relationship('Class_', backref='students')

class Homework(db.Model):
    __tablename__ = 'homework'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(100), nullable=False, default='عمومی')
    description = db.Column(db.Text)
    due_date = db.Column(db.String(20), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    image = db.Column(db.String(300))
    class_ = db.relationship('Class_', backref='homeworks')

class HomeworkSubmission(db.Model):
    __tablename__ = 'homework_submissions'
    id = db.Column(db.Integer, primary_key=True)
    homework_id = db.Column(db.Integer, db.ForeignKey('homework.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    image = db.Column(db.String(300))
    description = db.Column(db.Text)
    date = db.Column(db.String(20))
    homework = db.relationship('Homework', backref='submissions')
    student = db.relationship('Student', backref='homework_submissions')

class ScheduleEntry(db.Model):
    __tablename__ = 'schedule'
    id = db.Column(db.Integer, primary_key=True)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    day = db.Column(db.String(20), nullable=False)
    period = db.Column(db.Integer, nullable=False)
    subject = db.Column(db.String(100))
    teacher = db.Column(db.String(100))
    class_ = db.relationship('Class_', backref='schedule_entries')

class Exam(db.Model):
    __tablename__ = 'exams'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    due_date = db.Column(db.String(20), nullable=False)
    type = db.Column(db.String(20), default='test')  # 'test' یا 'essay'
    class_ = db.relationship('Class_', backref='exams')

class Question(db.Model):
    __tablename__ = 'questions'
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(300))
    option1 = db.Column(db.String(200))
    option2 = db.Column(db.String(200))
    option3 = db.Column(db.String(200))
    option4 = db.Column(db.String(200))
    correct_index = db.Column(db.Integer, nullable=True)
    exam = db.relationship('Exam', backref='questions')

class Submission(db.Model):
    __tablename__ = 'submissions'
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False)
    exam = db.relationship('Exam', backref='submissions')
    student = db.relationship('Student', backref='submissions')

class EssaySubmission(db.Model):
    __tablename__ = 'essay_submissions'
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    date = db.Column(db.String(20))
    exam = db.relationship('Exam', backref='essay_submissions')
    student = db.relationship('Student', backref='essay_submissions')

class EssayAnswer(db.Model):
    __tablename__ = 'essay_answers'
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    answer_text = db.Column(db.Text)
    score = db.Column(db.Integer)
    question = db.relationship('Question', backref='essay_answers')
    student = db.relationship('Student', backref='essay_answers')

class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(10), nullable=False)
    student = db.relationship('Student', backref='attendance_records')

class Announcement(db.Model):
    __tablename__ = 'announcements'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=True)
    date = db.Column(db.String(20), nullable=False)
    class_ = db.relationship('Class_', backref='announcements')

class CalendarEvent(db.Model):
    __tablename__ = 'calendar_events'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    type = db.Column(db.String(20), default='general')

class StudyLog(db.Model):
    __tablename__ = 'study_logs'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    hours = db.Column(db.Float, nullable=False)
    student = db.relationship('Student', backref='study_logs')

class Survey(db.Model):
    __tablename__ = 'surveys'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=True)
    date = db.Column(db.String(20), nullable=False)
    class_ = db.relationship('Class_', backref='surveys')

class SurveyQuestion(db.Model):
    __tablename__ = 'survey_questions'
    id = db.Column(db.Integer, primary_key=True)
    survey_id = db.Column(db.Integer, db.ForeignKey('surveys.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    survey = db.relationship('Survey', backref='questions')

class SurveyAnswer(db.Model):
    __tablename__ = 'survey_answers'
    id = db.Column(db.Integer, primary_key=True)
    survey_id = db.Column(db.Integer, db.ForeignKey('surveys.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('survey_questions.id'), nullable=False)
    respondent_role = db.Column(db.String(10), nullable=False)
    respondent_id = db.Column(db.Integer, nullable=False)
    rating = db.Column(db.Integer, nullable=False)

class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_role = db.Column(db.String(10))
    sender_id = db.Column(db.Integer)
    sender_name = db.Column(db.String(100))
    recipient_role = db.Column(db.String(10))
    recipient_id = db.Column(db.Integer)
    recipient_name = db.Column(db.String(100))
    subject = db.Column(db.String(200))
    body = db.Column(db.Text)
    date = db.Column(db.String(20))
    is_read = db.Column(db.Boolean, default=False)

class StudyPlan(db.Model):
    __tablename__ = 'study_plans'
    id = db.Column(db.Integer, primary_key=True)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    weekly_hours = db.Column(db.Float, nullable=False)
    class_ = db.relationship('Class_', backref='study_plans')

class StudyAdvice(db.Model):
    __tablename__ = 'study_advice'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    text = db.Column(db.Text, nullable=False)
    student = db.relationship('Student', backref='study_advice')

DAYS = ['شنبه', 'یکشنبه', 'دوشنبه', 'سه‌شنبه', 'چهارشنبه', 'پنجشنبه']
PERIODS = [1, 2, 3, 4, 5, 6]

import datetime as _dt

@app.route('/teacher/surveys', methods=['GET', 'POST'])
def teacher_surveys():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    if request.method == 'POST':
        class_id = request.form.get('class_id')
        s = Survey(title=request.form['title'].strip(), class_id=int(class_id) if class_id else None, date=_dt.date.today().isoformat())
        db.session.add(s)
        db.session.commit()
        return redirect(url_for('teacher_survey_questions', survey_id=s.id))
    classes = Class_.query.all()
    surveys = Survey.query.order_by(Survey.id.desc()).all()
    return render_template('teacher_surveys.html', classes=classes, surveys=surveys)

@app.route('/teacher/surveys/delete/<int:s_id>')
def delete_survey(s_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    SurveyAnswer.query.filter_by(survey_id=s_id).delete()
    SurveyQuestion.query.filter_by(survey_id=s_id).delete()
    Survey.query.filter_by(id=s_id).delete()
    db.session.commit()
    return redirect(url_for('teacher_surveys'))

@app.route('/teacher/surveys/<int:survey_id>/questions', methods=['GET', 'POST'])
def teacher_survey_questions(survey_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    survey = Survey.query.get_or_404(survey_id)
    if request.method == 'POST':
        db.session.add(SurveyQuestion(survey_id=survey_id, text=request.form['text'].strip()))
        db.session.commit()
    return render_template('teacher_survey_questions.html', survey=survey)

@app.route('/teacher/surveys/<int:survey_id>/results')
def teacher_survey_results(survey_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    survey = Survey.query.get_or_404(survey_id)
    results = []
    for q in survey.questions:
        answers = SurveyAnswer.query.filter_by(question_id=q.id).all()
        avg = round(sum(a.rating for a in answers) / len(answers), 1) if answers else 0
        results.append({'text': q.text, 'avg': avg, 'count': len(answers)})
    return render_template('teacher_survey_results.html', survey=survey, results=results)

@app.route('/surveys')
def view_surveys():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    surveys = Survey.query.filter(
        (Survey.class_id == session['class_id']) | (Survey.class_id.is_(None))
    ).order_by(Survey.id.desc()).all()
    answered_ids = {a.survey_id for a in SurveyAnswer.query.filter_by(respondent_role=session['role'], respondent_id=session['user_id']).all()}
    return render_template('view_surveys.html', surveys=surveys, answered_ids=answered_ids)

@app.route('/surveys/<int:survey_id>/take', methods=['GET', 'POST'])
def take_survey(survey_id):
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    survey = Survey.query.get_or_404(survey_id)
    already = SurveyAnswer.query.filter_by(survey_id=survey_id, respondent_role=session['role'], respondent_id=session['user_id']).first()
    if already:
        return redirect(url_for('view_surveys'))
    if request.method == 'POST':
        for q in survey.questions:
            rating = request.form.get(f'q_{q.id}')
            if rating:
                db.session.add(SurveyAnswer(survey_id=survey_id, question_id=q.id, respondent_role=session['role'], respondent_id=session['user_id'], rating=int(rating)))
        db.session.commit()
        return redirect(url_for('view_surveys'))
    return render_template('take_survey.html', survey=survey)

@app.route('/teacher/study-log', methods=['GET', 'POST'])
def teacher_study_log():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    students = Student.query.all()
    if request.method == 'POST':
        db.session.add(StudyLog(
            student_id=int(request.form['student_id']),
            date=request.form['date'],
            subject=request.form['subject'].strip(),
            hours=float(request.form['hours'])
        ))
        db.session.commit()
    student_id = request.args.get('student_id', type=int)
    logs = StudyLog.query.filter_by(student_id=student_id).order_by(StudyLog.date.desc()).all() if student_id else []
    return render_template('teacher_study_log.html', students=students, student_id=student_id, logs=logs)

@app.route('/teacher/study-log/delete/<int:log_id>')
def delete_teacher_study_log(log_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    log = StudyLog.query.get_or_404(log_id)
    sid = log.student_id
    db.session.delete(log)
    db.session.commit()
    return redirect(url_for('teacher_study_log', student_id=sid))

@app.route('/teacher/study-plan', methods=['GET', 'POST'])
def teacher_study_plan():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    classes = Class_.query.all()
    if not classes:
        return render_template('teacher_study_plan.html', classes=[], class_id=None, plans=[])
    class_id = int(request.values.get('class_id', classes[0].id))
    if request.method == 'POST':
        subject = request.form['subject'].strip()
        hours = float(request.form['weekly_hours'])
        existing = StudyPlan.query.filter_by(class_id=class_id, subject=subject).first()
        if existing:
            existing.weekly_hours = hours
        else:
            db.session.add(StudyPlan(class_id=class_id, subject=subject, weekly_hours=hours))
        db.session.commit()
    plans = StudyPlan.query.filter_by(class_id=class_id).all()
    return render_template('teacher_study_plan.html', classes=classes, class_id=class_id, plans=plans)

@app.route('/teacher/study-plan/delete/<int:p_id>')
def delete_study_plan(p_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    p = StudyPlan.query.get_or_404(p_id)
    cid = p.class_id
    db.session.delete(p)
    db.session.commit()
    return redirect(url_for('teacher_study_plan', class_id=cid))

@app.route('/teacher/study-advice', methods=['GET', 'POST'])
def teacher_study_advice():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    students = Student.query.all()
    if request.method == 'POST':
        db.session.add(StudyAdvice(student_id=int(request.form['student_id']), date=_dt.date.today().isoformat(), text=request.form['text'].strip()))
        db.session.commit()
    advice = StudyAdvice.query.order_by(StudyAdvice.id.desc()).limit(30).all()
    return render_template('teacher_study_advice.html', students=students, advice=advice)

@app.route('/study-log', methods=['GET', 'POST'])
def study_log():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    is_student = session['role'] == 'student'
    if request.method == 'POST' and is_student:
        db.session.add(StudyLog(
            student_id=session['student_id'],
            date=request.form['date'],
            subject=request.form['subject'].strip(),
            hours=float(request.form['hours'])
        ))
        db.session.commit()

    logs = StudyLog.query.filter_by(student_id=session['student_id']).order_by(StudyLog.date.desc()).all()
    by_subject = {}
    for l in logs:
        by_subject[l.subject] = by_subject.get(l.subject, 0) + l.hours
    total = sum(by_subject.values())

    plans = StudyPlan.query.filter_by(class_id=session['class_id']).all()
    advice = StudyAdvice.query.filter_by(student_id=session['student_id']).order_by(StudyAdvice.id.desc()).all()

    return render_template('study_log.html', logs=logs, by_subject=by_subject, total=total,
                            is_student=is_student, plans=plans, advice=advice)

@app.route('/study-log/delete/<int:log_id>')
def delete_study_log(log_id):
    if session.get('role') != 'student':
        return redirect(url_for('home'))
    log = StudyLog.query.get_or_404(log_id)
    if log.student_id == session['student_id']:
        db.session.delete(log)
        db.session.commit()
    return redirect(url_for('study_log'))

@app.route('/teacher/calendar', methods=['GET', 'POST'])
def teacher_calendar():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    if request.method == 'POST':
        db.session.add(CalendarEvent(title=request.form['title'].strip(), date=request.form['date'], type=request.form['type']))
        db.session.commit()
    events = CalendarEvent.query.order_by(CalendarEvent.date).all()
    return render_template('teacher_calendar.html', events=events)

@app.route('/teacher/calendar/delete/<int:e_id>')
def delete_calendar_event(e_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    CalendarEvent.query.filter_by(id=e_id).delete()
    db.session.commit()
    return redirect(url_for('teacher_calendar'))

@app.route('/calendar')
def view_calendar():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    events = CalendarEvent.query.order_by(CalendarEvent.date).all()
    return render_template('view_calendar.html', events=events)

@app.route('/messages/inbox')
def messages_inbox():
    if session.get('role') not in ('teacher', 'student', 'parent'):
        return redirect(url_for('home'))
    msgs = Message.query.filter_by(recipient_role=session['role'], recipient_id=session['user_id']).order_by(Message.id.desc()).all()
    return render_template('messages_inbox.html', msgs=msgs)

@app.route('/messages/sent')
def messages_sent():
    if session.get('role') not in ('teacher', 'student', 'parent'):
        return redirect(url_for('home'))
    msgs = Message.query.filter_by(sender_role=session['role'], sender_id=session['user_id']).order_by(Message.id.desc()).all()
    return render_template('messages_sent.html', msgs=msgs)

@app.route('/messages/compose', methods=['GET', 'POST'])
def messages_compose():
    role = session.get('role')
    if role not in ('teacher', 'student', 'parent'):
        return redirect(url_for('home'))
    if request.method == 'POST':
        r_role, r_id = request.form['recipient'].split(':')
        r_id = int(r_id)
        if r_role == 'teacher':
            r_name = Teacher.query.get(r_id).name
        elif r_role == 'student':
            r_name = Student.query.get(r_id).name
        else:
            r_name = f'والدین {Student.query.get(r_id).name}'
        db.session.add(Message(
            sender_role=role, sender_id=session['user_id'], sender_name=session['name'],
            recipient_role=r_role, recipient_id=r_id, recipient_name=r_name,
            subject=request.form['subject'].strip(), body=request.form['body'].strip(),
            date=_dt.date.today().isoformat(), is_read=False
        ))
        db.session.commit()
        return redirect(url_for('messages_sent'))
    teachers = Teacher.query.all()
    students = Student.query.all()
    return render_template('messages_compose.html', teachers=teachers, students=students, role=role)

@app.route('/messages/<int:m_id>')
def message_detail(m_id):
    if session.get('role') not in ('teacher', 'student', 'parent'):
        return redirect(url_for('home'))
    m = Message.query.get_or_404(m_id)
    if session['user_id'] == m.recipient_id and session['role'] == m.recipient_role and not m.is_read:
        m.is_read = True
        db.session.commit()
    return render_template('message_detail.html', m=m)

@app.route('/teacher/attendance', methods=['GET', 'POST'])
def teacher_attendance():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    classes = Class_.query.all()
    if not classes:
        return render_template('teacher_attendance.html', classes=[], students=[], class_id=None, date=None)

    class_id = int(request.values.get('class_id', classes[0].id))
    date = request.values.get('date') or __import__('datetime').date.today().isoformat()

    if request.method == 'POST':
        students = Student.query.filter_by(class_id=class_id).all()
        for s in students:
            status = request.form.get(f'status_{s.id}', 'present')
            record = Attendance.query.filter_by(student_id=s.id, date=date).first()
            if record:
                record.status = status
            else:
                db.session.add(Attendance(student_id=s.id, class_id=class_id, date=date, status=status))
        db.session.commit()

    students = Student.query.filter_by(class_id=class_id).all()
    existing = {a.student_id: a.status for a in Attendance.query.filter_by(class_id=class_id, date=date).all()}
    return render_template('teacher_attendance.html', classes=classes, students=students, class_id=class_id, date=date, existing=existing)

@app.route('/attendance')
def view_attendance():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    records = Attendance.query.filter_by(student_id=session['student_id']).order_by(Attendance.date.desc()).all()
    total = len(records)
    present = len([r for r in records if r.status == 'present'])
    pct = round((present / total) * 100) if total else 0
    return render_template('view_attendance.html', records=records, total=total, present=present, pct=pct)

@app.route('/homework/<int:hw_id>', methods=['GET', 'POST'])
def homework_detail(hw_id):
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    h = Homework.query.get_or_404(hw_id)
    is_student = session['role'] == 'student'

    if request.method == 'POST' and is_student:
        image_name = None
        file = request.files.get('image')
        if file and file.filename and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            image_name = f"{uuid.uuid4().hex}.{ext}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_name))
        existing = HomeworkSubmission.query.filter_by(homework_id=hw_id, student_id=session['student_id']).first()
        if existing:
            if image_name:
                existing.image = image_name
            existing.description = request.form.get('description', '').strip()
            existing.date = _dt.date.today().isoformat()
        else:
            db.session.add(HomeworkSubmission(
                homework_id=hw_id, student_id=session['student_id'],
                image=image_name, description=request.form.get('description', '').strip(),
                date=_dt.date.today().isoformat()
            ))
        db.session.commit()

    my_submission = HomeworkSubmission.query.filter_by(homework_id=hw_id, student_id=session['student_id']).first()
    return render_template('homework_detail.html', h=h, my_submission=my_submission, is_student=is_student)

@app.route('/announcements/<int:a_id>')
def announcement_detail(a_id):
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    a = Announcement.query.get_or_404(a_id)
    return render_template('announcement_detail.html', a=a)

@app.route('/teacher/announcements/<int:a_id>')
def teacher_announcement_detail(a_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    a = Announcement.query.get_or_404(a_id)
    return render_template('announcement_detail.html', a=a, teacher=True)

@app.route('/grades/<int:sub_id>')
def grade_detail(sub_id):
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    s = Submission.query.get_or_404(sub_id)
    if s.student_id != session['student_id']:
        return redirect(url_for('view_grades'))
    return render_template('grade_detail.html', s=s)

@app.route('/admin/announcements', methods=['GET', 'POST'])
def teacher_announcements():
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    if request.method == 'POST':
        class_id = request.form.get('class_id')
        db.session.add(Announcement(
            title=request.form['title'].strip(), body=request.form['body'].strip(),
            class_id=int(class_id) if class_id else None, date=_dt.date.today().isoformat()
        ))
        db.session.commit()
    classes = Class_.query.all()
    announcements = Announcement.query.order_by(Announcement.id.desc()).all()
    return render_template('teacher_announcements.html', classes=classes, announcements=announcements)

@app.route('/admin/announcements/delete/<int:a_id>')
def delete_announcement(a_id):
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    Announcement.query.filter_by(id=a_id).delete()
    db.session.commit()
    return redirect(url_for('teacher_announcements'))

@app.route('/announcements')
def view_announcements():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    items = Announcement.query.filter(
        (Announcement.class_id == session['class_id']) | (Announcement.class_id.is_(None))
    ).order_by(Announcement.id.desc()).all()
    return render_template('view_announcements.html', announcements=items)

@app.route('/grades')
def view_grades():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    subs = Submission.query.filter_by(student_id=session['student_id']).all()
    chart_labels = [s.exam.title for s in subs]
    chart_data = [round((s.score / s.total) * 100) for s in subs]
    return render_template('grades.html', subs=subs, chart_labels=chart_labels, chart_data=chart_data)

@app.route('/teacher/grades')
def teacher_grades():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    classes = Class_.query.all()
    class_id = request.args.get('class_id', type=int)
    students = Student.query.filter_by(class_id=class_id).all() if class_id else []
    return render_template('teacher_grades.html', classes=classes, students=students, class_id=class_id)

@app.route('/teacher/exams', methods=['GET', 'POST'])
def teacher_exams():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    if request.method == 'POST':
        exam = Exam(title=request.form['title'].strip(), class_id=int(request.form['class_id']),
                    due_date=request.form['due_date'], type=request.form['type'])
        db.session.add(exam)
        db.session.commit()
        return redirect(url_for('teacher_exam_questions', exam_id=exam.id))
    classes = Class_.query.all()
    exams = Exam.query.all()
    return render_template('teacher_exams.html', classes=classes, exams=exams)

@app.route('/teacher/exams/delete/<int:exam_id>')
def delete_exam(exam_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    Question.query.filter_by(exam_id=exam_id).delete()
    Submission.query.filter_by(exam_id=exam_id).delete()
    EssayAnswer.query.filter_by(exam_id=exam_id).delete()
    EssaySubmission.query.filter_by(exam_id=exam_id).delete()
    Exam.query.filter_by(id=exam_id).delete()
    db.session.commit()
    return redirect(url_for('teacher_exams'))

def _save_uploaded_image(field_name='image'):
    file = request.files.get(field_name)
    if file and file.filename and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        name = f"{uuid.uuid4().hex}.{ext}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], name))
        return name
    return None

@app.route('/teacher/exams/<int:exam_id>/questions', methods=['GET', 'POST'])
def teacher_exam_questions(exam_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    exam = Exam.query.get_or_404(exam_id)
    if request.method == 'POST':
        image_name = _save_uploaded_image()
        if exam.type == 'test':
            db.session.add(Question(
                exam_id=exam_id, text=request.form['text'].strip(), image=image_name,
                option1=request.form['option1'].strip(), option2=request.form['option2'].strip(),
                option3=request.form['option3'].strip(), option4=request.form['option4'].strip(),
                correct_index=int(request.form['correct_index'])
            ))
        else:
            db.session.add(Question(exam_id=exam_id, text=request.form['text'].strip(), image=image_name))
        db.session.commit()
    return render_template('teacher_exam_questions.html', exam=exam)

@app.route('/teacher/exams/<int:exam_id>/essay-answers')
def teacher_essay_answers(exam_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    exam = Exam.query.get_or_404(exam_id)
    answers_by_student = {}
    for a in EssayAnswer.query.filter_by(exam_id=exam_id).all():
        answers_by_student.setdefault(a.student_id, []).append(a)
    students = {s.id: s for s in Student.query.filter(Student.id.in_(answers_by_student.keys())).all()}
    return render_template('teacher_essay_answers.html', exam=exam, answers_by_student=answers_by_student, students=students)

@app.route('/teacher/essay-answers/score/<int:a_id>', methods=['POST'])
def score_essay_answer(a_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    a = EssayAnswer.query.get_or_404(a_id)
    a.score = int(request.form['score']) if request.form.get('score') else None
    db.session.commit()
    return redirect(url_for('teacher_essay_answers', exam_id=a.exam_id))

@app.route('/teacher/questions/delete/<int:q_id>')
def delete_question(q_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    q = Question.query.get_or_404(q_id)
    exam_id = q.exam_id
    db.session.delete(q)
    db.session.commit()
    return redirect(url_for('teacher_exam_questions', exam_id=exam_id))

@app.route('/exams/test')
def view_test_exams():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    exams = Exam.query.filter_by(class_id=session['class_id'], type='test').all()
    subs = {s.exam_id: s for s in Submission.query.filter_by(student_id=session['student_id']).all()}
    return render_template('view_exams.html', exams=exams, subs=subs, session_role=session.get('role'))

@app.route('/exams/essay')
def view_essay_exams():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    exams = Exam.query.filter_by(class_id=session['class_id'], type='essay').all()
    subs = {s.exam_id: s for s in EssaySubmission.query.filter_by(student_id=session['student_id']).all()}
    return render_template('view_essay_exams.html', exams=exams, subs=subs, session_role=session.get('role'))

@app.route('/exams')
def view_exams():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    exams = Exam.query.filter_by(class_id=session['class_id']).all()
    subs = {s.exam_id: s for s in Submission.query.filter_by(student_id=session['student_id']).all()}
    return render_template('view_exams.html', exams=exams, subs=subs, session_role=session.get('role'))

@app.route('/exams/<int:exam_id>/take', methods=['GET', 'POST'])
def take_exam(exam_id):
    if session.get('role') != 'student':
        return redirect(url_for('home'))
    exam = Exam.query.get_or_404(exam_id)
    if Submission.query.filter_by(exam_id=exam_id, student_id=session['student_id']).first():
        return redirect(url_for('view_test_exams'))
    if request.method == 'POST':
        score = 0
        for q in exam.questions:
            answer = request.form.get(f'q_{q.id}')
            if answer is not None and int(answer) == q.correct_index:
                score += 1
        db.session.add(Submission(exam_id=exam_id, student_id=session['student_id'], score=score, total=len(exam.questions)))
        db.session.commit()
        return render_template('exam_result.html', score=score, total=len(exam.questions))
    return render_template('take_exam.html', exam=exam)

@app.route('/exams/<int:exam_id>/take-essay', methods=['GET', 'POST'])
def take_essay_exam(exam_id):
    if session.get('role') != 'student':
        return redirect(url_for('home'))
    exam = Exam.query.get_or_404(exam_id)
    if EssaySubmission.query.filter_by(exam_id=exam_id, student_id=session['student_id']).first():
        return redirect(url_for('view_essay_exams'))
    if request.method == 'POST':
        for q in exam.questions:
            text = request.form.get(f'q_{q.id}', '').strip()
            db.session.add(EssayAnswer(exam_id=exam_id, question_id=q.id, student_id=session['student_id'], answer_text=text))
        db.session.add(EssaySubmission(exam_id=exam_id, student_id=session['student_id'], date=_dt.date.today().isoformat()))
        db.session.commit()
        return render_template('essay_result.html')
    return render_template('take_essay_exam.html', exam=exam)

@app.route('/teacher/schedule', methods=['GET', 'POST'])
def teacher_schedule():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    classes = Class_.query.all()
    if not classes:
        return render_template('teacher_schedule.html', classes=[], selected_class=None, grid={})
    class_id = int(request.values.get('class_id', classes[0].id))

    if request.method == 'POST':
        for day in DAYS:
            for period in PERIODS:
                subject = request.form.get(f'subject_{day}_{period}', '').strip()
                teacher = request.form.get(f'teacher_{day}_{period}', '').strip()
                entry = ScheduleEntry.query.filter_by(class_id=class_id, day=day, period=period).first()
                if entry:
                    entry.subject = subject
                    entry.teacher = teacher
                else:
                    db.session.add(ScheduleEntry(class_id=class_id, day=day, period=period, subject=subject, teacher=teacher))
        db.session.commit()

    entries = ScheduleEntry.query.filter_by(class_id=class_id).all()
    grid = {(e.day, e.period): e for e in entries}
    selected_class = Class_.query.get(class_id)
    return render_template('teacher_schedule.html', classes=classes, selected_class=selected_class, grid=grid, days=DAYS, periods=PERIODS)

@app.route('/schedule')
def view_schedule():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    entries = ScheduleEntry.query.filter_by(class_id=session['class_id']).all()
    grid = {(e.day, e.period): e for e in entries}
    return render_template('view_schedule.html', grid=grid, days=DAYS, periods=PERIODS)

@app.route('/teacher/homework', methods=['GET', 'POST'])
def teacher_homework():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    if request.method == 'POST':
        image_name = None
        file = request.files.get('image')
        if file and file.filename and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            image_name = f"{uuid.uuid4().hex}.{ext}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_name))
        db.session.add(Homework(
            title=request.form['title'].strip(),
            description=request.form.get('description', '').strip(),
            due_date=request.form['due_date'],
            class_id=int(request.form['class_id']),
            image=image_name
        ))
        db.session.commit()
    classes = Class_.query.all()
    homeworks = Homework.query.order_by(Homework.due_date).all()
    return render_template('teacher_homework.html', classes=classes, homeworks=homeworks)

@app.route('/teacher/homework/delete/<int:hw_id>')
def delete_homework(hw_id):
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    Homework.query.filter_by(id=hw_id).delete()
    db.session.commit()
    return redirect(url_for('teacher_homework'))

@app.route('/homework')
def view_homework():
    if session.get('role') not in ('student', 'parent'):
        return redirect(url_for('home'))
    subject = request.args.get('subject', '')
    show_all = request.args.get('show_all') == '1'

    query = Homework.query.filter_by(class_id=session['class_id'])
    if subject:
        query = query.filter_by(subject=subject)
    if not show_all:
        query = query.filter(Homework.due_date >= _dt.date.today().isoformat())

    homeworks = query.order_by(Homework.due_date).all()
    subjects = sorted(set(h.subject for h in Homework.query.filter_by(class_id=session['class_id']).all()))
    return render_template('view_homework.html', homeworks=homeworks, subjects=subjects, subject=subject, show_all=show_all)

@app.route('/', methods=['GET', 'POST'])
def home():
    error = None
    if request.method == 'POST':
        code = request.form['national_id'].strip()

        admin = Admin.query.filter_by(national_id=code).first()
        if admin:
            session['role'] = 'admin'
            session['name'] = admin.name
            session['user_id'] = admin.id
            return redirect(url_for('admin_dashboard'))

        teacher = Teacher.query.filter_by(national_id=code).first()
        if teacher:
            session['role'] = 'teacher'
            session['name'] = teacher.name
            session['user_id'] = teacher.id
            return redirect(url_for('teacher_dashboard'))

        if code.upper().startswith('P'):
            student = Student.query.filter_by(national_id=code[1:]).first()
            if student:
                session['role'] = 'parent'
                session['name'] = f'والدین {student.name}'
                session['user_id'] = student.id
                session['student_id'] = student.id
                session['class_id'] = student.class_id
                return redirect(url_for('parent_dashboard'))
            error = 'کد ملی یافت نشد'
            return render_template('login.html', error=error)

        student = Student.query.filter_by(national_id=code).first()
        if student:
            session['role'] = 'student'
            session['name'] = student.name
            session['user_id'] = student.id
            session['student_id'] = student.id
            session['class_id'] = student.class_id
            return redirect(url_for('student_dashboard'))

        error = 'کد ملی یافت نشد'
    return render_template('login.html', error=error)

@app.route('/setup-boss', methods=['GET', 'POST'])
def setup_boss():
    if Admin.query.first():
        return 'مدیر ارشد قبلاً ثبت شده. این صفحه فقط برای راه‌اندازی اولیه است.'
    if request.method == 'POST':
        db.session.add(Admin(name=request.form['name'].strip(), national_id=request.form['national_id'].strip()))
        db.session.commit()
        return redirect(url_for('home'))
    return render_template('setup_boss.html')

@app.route('/admin/teachers', methods=['GET', 'POST'])
def admin_teachers():
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    if request.method == 'POST':
        name = request.form['name'].strip()
        nid = request.form['national_id'].strip()
        if name and nid and not Teacher.query.filter_by(national_id=nid).first():
            db.session.add(Teacher(name=name, national_id=nid))
            db.session.commit()
    return render_template('teachers.html', teachers=Teacher.query.all())

@app.route('/admin/teachers/delete/<int:t_id>')
def delete_teacher(t_id):
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    Teacher.query.filter_by(id=t_id).delete()
    db.session.commit()
    return redirect(url_for('teacher_teachers'))

@app.route('/admin/admins', methods=['GET', 'POST'])
def manage_admins():
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    if request.method == 'POST':
        name = request.form['name'].strip()
        nid = request.form['national_id'].strip()
        if name and nid and not Admin.query.filter_by(national_id=nid).first():
            db.session.add(Admin(name=name, national_id=nid))
            db.session.commit()
    return render_template('admins.html', admins=Admin.query.all())

@app.route('/admin/admins/delete/<int:a_id>')
def delete_admin(a_id):
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    if Admin.query.count() > 1:
        Admin.query.filter_by(id=a_id).delete()
        db.session.commit()
    return redirect(url_for('manage_admins'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    announcements = Announcement.query.order_by(Announcement.id.desc()).limit(10).all()
    return render_template('dashboard.html', role='admin', name=session['name'], announcements=announcements, today=_dt.date.today().isoformat())

@app.route('/teacher/dashboard')
def teacher_dashboard():
    if session.get('role') not in ('teacher', 'admin'):
        return redirect(url_for('home'))
    announcements = Announcement.query.order_by(Announcement.id.desc()).limit(10).all()
    return render_template('dashboard.html', role='teacher', name=session['name'], announcements=announcements, today=_dt.date.today().isoformat())

@app.route('/student/dashboard')
def student_dashboard():
    if session.get('role') != 'student':
        return redirect(url_for('home'))
    announcements = Announcement.query.filter(
        (Announcement.class_id == session['class_id']) | (Announcement.class_id.is_(None))
    ).order_by(Announcement.id.desc()).limit(10).all()
    return render_template('dashboard.html', role='student', name=session['name'], announcements=announcements, today=_dt.date.today().isoformat())

@app.route('/parent/dashboard')
def parent_dashboard():
    if session.get('role') != 'parent':
        return redirect(url_for('home'))
    announcements = Announcement.query.filter(
        (Announcement.class_id == session['class_id']) | (Announcement.class_id.is_(None))
    ).order_by(Announcement.id.desc()).limit(10).all()
    return render_template('dashboard.html', role='parent', name=session['name'], announcements=announcements, today=_dt.date.today().isoformat())

@app.route('/admin/classes', methods=['GET', 'POST'])
def teacher_classes():
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    if request.method == 'POST':
        name = request.form['name'].strip()
        if name and not Class_.query.filter_by(name=name).first():
            db.session.add(Class_(name=name))
            db.session.commit()
    return render_template('classes.html', classes=Class_.query.all())

@app.route('/admin/classes/delete/<int:class_id>')
def delete_class(class_id):
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    Class_.query.filter_by(id=class_id).delete()
    db.session.commit()
    return redirect(url_for('teacher_classes'))

@app.route('/admin/students', methods=['GET', 'POST'])
def teacher_students():
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    if request.method == 'POST':
        name = request.form['name'].strip()
        national_id = request.form['national_id'].strip()
        class_id = request.form['class_id']
        if name and national_id and class_id:
            db.session.add(Student(name=name, national_id=national_id, class_id=int(class_id)))
            db.session.commit()
    classes = Class_.query.all()
    students = Student.query.all()
    return render_template('students.html', classes=classes, students=students)

@app.route('/admin/students/delete/<int:student_id>')
def delete_student(student_id):
    if session.get('role') != 'admin':
        return redirect(url_for('home'))
    Student.query.filter_by(id=student_id).delete()
    db.session.commit()
    return redirect(url_for('teacher_students'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)