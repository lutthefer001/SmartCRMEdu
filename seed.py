from app import create_app, db
from app.models import User, Course, Group, Student, Lead, Payment
from datetime import datetime
import random

app = create_app()

def seed_data():
    with app.app_context():
        # Clean Start (Optional)
        # db.drop_all()
        db.create_all()

        # 1. Users (Admin, Teacher) - Force Sync
        admin = User.query.filter_by(username='admin').first()
        admin_pass = generate_password_hash('admin111')
        teacher_pass = generate_password_hash('teacher123')

        if not admin:
            admin = User(username='admin', password_hash=admin_pass, role='Admin', email='admin@smartcrm.com', phone='+998901234567')
            db.session.add(admin)
            print("Nodes: Admin created.")
        else:
            admin.password_hash = admin_pass
            admin.role = 'Admin'
            print("Nodes: Admin synchronization complete.")

        teacher = User.query.filter_by(username='nodir_teacher').first()
        if not teacher:
            teacher = User(username='nodir_teacher', password_hash=teacher_pass, role='Teacher', email='nodir@smartcrm.com', phone='+998907654321')
            db.session.add(teacher)
            print("Nodes: Teacher created.")
        else:
            teacher.password_hash = teacher_pass
            print("Nodes: Teacher synchronization complete.")

        db.session.commit()

        # 2. Courses
        python = Course(name='Python Foundation', description='Learn Python from scratch', price=1200000, duration='3 months')
        english = Course(name='English B1', description='Intermediate English Course', price=800000, duration='4 months')
        ds = Course(name='Data Science', description='Master Data Analysis', price=2500000, duration='6 months')
        db.session.add_all([python, english, ds])
        db.session.commit()

        # 3. Groups
        g1 = Group(name='Python-001', course_id=python.id, teacher_id=teacher.id, room='Room 3', schedule='Mon-Wed-Fri 14:00')
        g2 = Group(name='English-102', course_id=english.id, teacher_id=teacher.id, room='Room 1', schedule='Tue-Thu-Sat 16:00')
        db.session.add_all([g1, g2])
        db.session.commit()

        # 4. Students
        names = ['Abdurahmon Jumanov', 'Sevinch Mahmudova', 'Jasur Ismoilov', 'Malika Karimova', 'Temur Aliev']
        for name in names:
            user = User(username=name.lower().replace(' ', '_'), password_hash='password', role='Student', phone=f'+99899{random.randint(1000000, 9999999)}')
            db.session.add(user)
            db.session.commit()
            
            student = Student(user_id=user.id, balance=random.randint(-100000, 2000000), status='Active')
            db.session.add(student)
            
            # Enrollment
            g1.students.append(student)
            
            # Random payments
            if random.choice([True, False]):
                payment = Payment(student_id=student.id, amount=random.randint(500000, 1500000), method='Cash', date=datetime.utcnow())
                db.session.add(payment)

        # 5. Leads
        lead_sources = ['Instagram', 'Telegram', 'Referral', 'Website']
        lead_statuses = ['New', 'Warm', 'Hot', 'Converted']
        for i in range(12):
            lead = Lead(
                name=f"Lead Node {i+1}", 
                phone=f"+99890{random.randint(1000000, 9999999)}", 
                source=random.choice(lead_sources), 
                status=random.choice(lead_statuses),
                notes="Interested in Python course."
            )
            db.session.add(lead)

        db.session.commit()
        print("🎉 Database seeded successfully with Neon 3D Cluster data!")

if __name__ == '__main__':
    seed_data()
