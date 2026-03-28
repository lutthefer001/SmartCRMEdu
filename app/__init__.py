from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import db, User, Student, Group, Course, Lead, Payment, Attendance
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'smart-crm-neon-premium-99')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ─────────────────────────────────────────────────────────────
    # AUTH ROUTES
    # ─────────────────────────────────────────────────────────────
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard') if current_user.role != 'Student' else url_for('cabinet'))
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            user = User.query.filter_by(username=username).first()
            if user and check_password_hash(user.password_hash, password):
                login_user(user)
                next_page = request.args.get('next')
                if user.role == 'Student':
                    return redirect(url_for('cabinet'))
                return redirect(next_page or url_for('dashboard'))
            flash('Foydalanuvchi nomi yoki parol noto\'g\'ri!')
        return render_template('login.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            phone = request.form.get('phone', '').strip()
            password = request.form.get('password', '')
            confirm = request.form.get('confirm_password', '')

            if password != confirm:
                flash('Parollar mos kelmadi!')
                return redirect(url_for('register'))
            if User.query.filter_by(username=username).first():
                flash('Bu username allaqachon mavjud!')
                return redirect(url_for('register'))

            new_user = User(
                username=username,
                email=email,
                phone=phone,
                password_hash=generate_password_hash(password),
                role='Student'
            )
            db.session.add(new_user)
            db.session.commit()
            new_student = Student(user_id=new_user.id, balance=0, status='Active')
            db.session.add(new_student)
            db.session.commit()
            flash('Hisob muvaffaqiyatli yaratildi! Endi kiring.')
            return redirect(url_for('login'))
        return render_template('register.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        return redirect(url_for('login'))

    # ─────────────────────────────────────────────────────────────
    # DASHBOARD
    # ─────────────────────────────────────────────────────────────
    @app.route('/')
    @login_required
    def dashboard():
        if current_user.role == 'Student':
            return redirect(url_for('cabinet'))
        stats = {
            'students': Student.query.count(),
            'groups': Group.query.count(),
            'leads': Lead.query.count(),
            'revenue': db.session.query(db.func.sum(Payment.amount)).scalar() or 0
        }
        recent_students = Student.query.order_by(Student.id.desc()).limit(5).all()
        recent_payments = Payment.query.order_by(Payment.date.desc()).limit(5).all()
        return render_template('dashboard.html', active_page='dashboard',
                               stats=stats, recent_students=recent_students,
                               recent_payments=recent_payments)

    # ─────────────────────────────────────────────────────────────
    # STUDENTS
    # ─────────────────────────────────────────────────────────────
    @app.route('/students')
    @login_required
    def students():
        if current_user.role == 'Student':
            return redirect(url_for('cabinet'))
        q = request.args.get('q', '').strip()
        query = Student.query.join(User)
        if q:
            query = query.filter(User.username.ilike(f'%{q}%') | User.phone.ilike(f'%{q}%'))
        all_students = query.all()
        return render_template('students.html', active_page='students', students=all_students, q=q)

    @app.route('/students/add', methods=['GET', 'POST'])
    @login_required
    def add_student():
        if current_user.role not in ['Admin', 'Manager']:
            return redirect(url_for('students'))
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            phone = request.form.get('phone', '').strip()
            password = request.form.get('password', 'student123')
            if User.query.filter_by(username=username).first():
                flash('Bu username allaqachon mavjud!')
                return redirect(url_for('add_student'))
            new_user = User(username=username, phone=phone,
                            password_hash=generate_password_hash(password), role='Student')
            db.session.add(new_user)
            db.session.commit()
            new_student = Student(user_id=new_user.id, balance=0, status='Active')
            db.session.add(new_student)
            db.session.commit()
            flash(f'Talaba "{username}" muvaffaqiyatli qo\'shildi!')
            return redirect(url_for('students'))
        return render_template('add_student.html', active_page='students')

    @app.route('/students/delete/<int:student_id>', methods=['POST'])
    @login_required
    def delete_student(student_id):
        if current_user.role not in ['Admin', 'Manager']:
            return redirect(url_for('students'))
        student = Student.query.get_or_404(student_id)
        user = student.user
        db.session.delete(student)
        db.session.delete(user)
        db.session.commit()
        flash('Talaba o\'chirildi.')
        return redirect(url_for('students'))

    # ─────────────────────────────────────────────────────────────
    # GROUPS
    # ─────────────────────────────────────────────────────────────
    @app.route('/groups')
    @login_required
    def groups():
        all_groups = Group.query.all()
        all_courses = Course.query.all()
        teachers = User.query.filter_by(role='Teacher').all()
        return render_template('groups.html', active_page='groups',
                               groups=all_groups, courses=all_courses, teachers=teachers)

    @app.route('/groups/add', methods=['POST'])
    @login_required
    def add_group():
        if current_user.role not in ['Admin', 'Manager']:
            return redirect(url_for('groups'))
        name = request.form.get('name', '').strip()
        course_id = request.form.get('course_id')
        teacher_id = request.form.get('teacher_id') or None
        room = request.form.get('room', '').strip()
        schedule = request.form.get('schedule', '').strip()
        new_group = Group(name=name, course_id=course_id, teacher_id=teacher_id,
                          room=room, schedule=schedule)
        db.session.add(new_group)
        db.session.commit()
        flash(f'Guruh "{name}" muvaffaqiyatli qo\'shildi!')
        return redirect(url_for('groups'))

    @app.route('/groups/delete/<int:group_id>', methods=['POST'])
    @login_required
    def delete_group(group_id):
        if current_user.role not in ['Admin', 'Manager']:
            return redirect(url_for('groups'))
        group = Group.query.get_or_404(group_id)
        db.session.delete(group)
        db.session.commit()
        flash('Guruh o\'chirildi.')
        return redirect(url_for('groups'))

    # ─────────────────────────────────────────────────────────────
    # FINANCE
    # ─────────────────────────────────────────────────────────────
    @app.route('/finance')
    @login_required
    def finance():
        if current_user.role == 'Student':
            return redirect(url_for('cabinet'))
        payments = Payment.query.order_by(Payment.date.desc()).all()
        students = Student.query.join(User).all()
        total = db.session.query(db.func.sum(Payment.amount)).scalar() or 0
        return render_template('finance.html', active_page='finance',
                               payments=payments, students=students, total=total)

    @app.route('/finance/add', methods=['POST'])
    @login_required
    def add_payment():
        if current_user.role not in ['Admin', 'Manager']:
            return redirect(url_for('finance'))
        student_id = request.form.get('student_id')
        amount = float(request.form.get('amount', 0))
        method = request.form.get('method', 'Cash')

        student = Student.query.get(student_id)
        if student:
            payment = Payment(student_id=student_id, amount=amount, method=method, date=datetime.utcnow())
            student.balance = float(student.balance or 0) + amount
            db.session.add(payment)
            db.session.commit()
            flash(f'{amount:,.0f} UZS to\'lov muvaffaqiyatli kiritildi!')
        return redirect(url_for('finance'))

    # ─────────────────────────────────────────────────────────────
    # LEADS (CRM)
    # ─────────────────────────────────────────────────────────────
    @app.route('/leads')
    @login_required
    def leads():
        if current_user.role == 'Student':
            return redirect(url_for('cabinet'))
        all_leads = Lead.query.order_by(Lead.created_at.desc()).all()
        return render_template('leads.html', active_page='leads', leads=all_leads)

    @app.route('/leads/add', methods=['POST'])
    @login_required
    def add_lead():
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        source = request.form.get('source', 'Manual')
        notes = request.form.get('notes', '')
        lead = Lead(name=name, phone=phone, source=source, status='New', notes=notes)
        db.session.add(lead)
        db.session.commit()
        flash(f'Yangi lid "{name}" qo\'shildi!')
        return redirect(url_for('leads'))

    @app.route('/leads/update/<int:lead_id>', methods=['POST'])
    @login_required
    def update_lead(lead_id):
        lead = Lead.query.get_or_404(lead_id)
        lead.status = request.form.get('status', lead.status)
        db.session.commit()
        flash('Lid holati yangilandi!')
        return redirect(url_for('leads'))

    @app.route('/leads/delete/<int:lead_id>', methods=['POST'])
    @login_required
    def delete_lead(lead_id):
        lead = Lead.query.get_or_404(lead_id)
        db.session.delete(lead)
        db.session.commit()
        flash('Lid o\'chirildi.')
        return redirect(url_for('leads'))

    # ─────────────────────────────────────────────────────────────
    # STUDENT CABINET
    # ─────────────────────────────────────────────────────────────
    @app.route('/cabinet')
    @login_required
    def cabinet():
        if current_user.role != 'Student':
            return redirect(url_for('dashboard'))
        student = Student.query.filter_by(user_id=current_user.id).first()
        return render_template('cabinet.html', active_page='cabinet', student=student)

    @app.route('/cabinet/certificate')
    @login_required
    def certificate():
        if current_user.role != 'Student':
            return redirect(url_for('dashboard'))
        student = Student.query.filter_by(user_id=current_user.id).first()
        groups = list(student.assigned_groups) if student else []
        return render_template('certificate.html', student=student, groups=groups)

    @app.route('/cabinet/message', methods=['POST'])
    @login_required
    def send_message():
        subject = request.form.get('subject', 'Boshqa')
        message = request.form.get('message', '').strip()
        if message:
            # Store in DB as a Lead note or simply flash success
            # For now, log it and confirm - can be extended to email/Telegram later
            flash(f'Xabaringiz qabul qilindi! Mavzu: "{subject}". Tez orada bog\'lanamiz.')
        else:
            flash('Xabar bo\'sh bo\'lmasligi kerak!')
        return redirect(url_for('cabinet'))

    # ─────────────────────────────────────────────────────────────
    # SETTINGS
    # ─────────────────────────────────────────────────────────────
    @app.route('/settings', methods=['GET', 'POST'])
    @login_required
    def settings():
        if request.method == 'POST':
            action = request.form.get('action')
            if action == 'update_profile':
                current_user.email = request.form.get('email', '').strip()
                current_user.phone = request.form.get('phone', '').strip()
                db.session.commit()
                flash('Profil muvaffaqiyatli yangilandi!')
            elif action == 'change_password':
                old_pass = request.form.get('old_password', '')
                new_pass = request.form.get('new_password', '')
                if check_password_hash(current_user.password_hash, old_pass):
                    current_user.password_hash = generate_password_hash(new_pass)
                    db.session.commit()
                    flash('Parol muvaffaqiyatli o\'zgartirildi!')
                else:
                    flash('Eski parol noto\'g\'ri!')
            return redirect(url_for('settings'))
        return render_template('settings.html', active_page='settings')

    # ─────────────────────────────────────────────────────────────
    # COURSES (Admin only)
    # ─────────────────────────────────────────────────────────────
    @app.route('/courses/add', methods=['POST'])
    @login_required
    def add_course():
        if current_user.role != 'Admin':
            return redirect(url_for('dashboard'))
        name = request.form.get('name', '').strip()
        price = float(request.form.get('price', 0))
        duration = request.form.get('duration', '')
        description = request.form.get('description', '')
        course = Course(name=name, price=price, duration=duration, description=description)
        db.session.add(course)
        db.session.commit()
        flash(f'Kurs "{name}" qo\'shildi!')
        return redirect(url_for('groups'))

    with app.app_context():
        db.create_all()

    return app
