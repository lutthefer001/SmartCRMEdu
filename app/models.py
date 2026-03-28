from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# Performance Optimized Many-to-Many Enrollment Cluster
enrollments = db.Table('enrollments',
    db.Column('group_id', db.Integer, db.ForeignKey('groups.id', ondelete='CASCADE'), primary_key=True),
    db.Column('student_id', db.Integer, db.ForeignKey('students.id', ondelete='CASCADE'), primary_key=True),
    db.Column('join_date', db.DateTime, default=datetime.utcnow, index=True)
)

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='Student', index=True) # Admin, Manager, Teacher, Student
    email = db.Column(db.String(100), unique=True, index=True)
    phone = db.Column(db.String(20), index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    student_profile = db.relationship('Student', back_populates='user', uselist=False, cascade="all, delete-orphan")
    groups_taught = db.relationship('Group', backref='teacher', lazy='dynamic')

class Course(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(12, 2), nullable=False) # Precision for currency consistency
    duration = db.Column(db.String(50)) # e.g. '3 months'
    groups = db.relationship('Group', backref='course', lazy='dynamic')

class Group(db.Model):
    __tablename__ = 'groups'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    room = db.Column(db.String(20))
    schedule = db.Column(db.String(100)) # e.g. 'Mon-Wed-Fri 14:00'
    
    # Many-to-Many Connection
    students = db.relationship('Student', secondary=enrollments, backref=db.backref('assigned_groups', lazy='dynamic'))

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True)
    balance = db.Column(db.Numeric(12, 2), default=0.00)
    status = db.Column(db.String(20), default='Active', index=True) # Active, Graduated, Frozen
    
    user = db.relationship('User', back_populates='student_profile')
    payments = db.relationship('Payment', backref='student', lazy='dynamic', cascade="all, delete-orphan")
    attendance = db.relationship('Attendance', backref='student', lazy='dynamic', cascade="all, delete-orphan")

class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date, index=True)
    status = db.Column(db.String(20), nullable=False, index=True) # Present, Absent, Late
    note = db.Column(db.String(255))

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    method = db.Column(db.String(20), index=True) # Cash, Card, Transfer
    date = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    description = db.Column(db.String(255))

class Lead(db.Model):
    __tablename__ = 'leads'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=False, index=True)
    source = db.Column(db.String(50), index=True) # Instagram, Telegram, Referral
    status = db.Column(db.String(20), default='New', index=True) # New, Warm, Hot, Lost, Converted
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
