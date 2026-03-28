from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash

app = create_app()

def reset_admin():
    with app.app_context():
        user = User.query.filter_by(username='admin').first()
        if user:
            user.password_hash = generate_password_hash('admin111')
            user.role = 'Admin' # Ensure role is correct
            db.session.commit()
            print("✅ Admin 'admin' paroli 'admin111' ga muvaffaqiyatli yangilandi!")
        else:
            admin = User(
                username='admin', 
                password_hash=generate_password_hash('admin111'),
                role='Admin',
                email='admin@smartcrm.com'
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Yangi Admin profili 'admin111' paroli bilan yaratildi!")

if __name__ == '__main__':
    reset_admin()
