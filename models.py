from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import json

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    donations = db.relationship('Donation', backref='donor', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_total_donations(self):
        return len(self.donations)
    
    def get_monetary_total(self):
        return sum(d.amount for d in self.donations if d.donation_type == 'money')
    
    def get_item_count(self):
        return len([d for d in self.donations if d.donation_type == 'item'])

class NGO(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    contact_email = db.Column(db.String(120))
    contact_phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    needs = db.relationship('NGONeed', backref='ngo', lazy=True)
    donations = db.relationship('Donation', backref='ngo', lazy=True)

class NGONeed(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ngo_id = db.Column(db.Integer, db.ForeignKey('ngo.id'), nullable=False)
    item_category = db.Column(db.String(100), nullable=False)
    item_name = db.Column(db.String(200), nullable=False)
    quantity_needed = db.Column(db.Integer, default=0)
    priority = db.Column(db.String(20), default='medium')
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    ngo_id = db.Column(db.Integer, db.ForeignKey('ngo.id'), nullable=False)
    donation_type = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Float)
    item_name = db.Column(db.String(200))
    item_category = db.Column(db.String(100))
    item_quantity = db.Column(db.Integer)
    item_value = db.Column(db.Float)
    tracking_number = db.Column(db.String(50), unique=True)
    status = db.Column(db.String(50), default='initiated')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    blockchain_records = db.relationship('BlockchainRecord', backref='donation', lazy=True)
    supply_chain_records = db.relationship('SupplyChainRecord', backref='donation', lazy=True)

class BlockchainRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donation_id = db.Column(db.Integer, db.ForeignKey('donation.id'), nullable=False)
    transaction_hash = db.Column(db.String(100), unique=True)
    stage = db.Column(db.String(50))
    amount = db.Column(db.Float)
    description = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')

class SupplyChainRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donation_id = db.Column(db.Integer, db.ForeignKey('donation.id'), nullable=False)
    location = db.Column(db.String(200))
    status = db.Column(db.String(50))
    description = db.Column(db.Text)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    ngo_feedback = db.Column(db.Text)

class DonationFeedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    donation_id = db.Column(db.Integer, db.ForeignKey('donation.id'), nullable=False)
    ngo_id = db.Column(db.Integer, db.ForeignKey('ngo.id'), nullable=False)
    rating = db.Column(db.Integer)
    feedback_text = db.Column(db.Text)
    impact_description = db.Column(db.Text)
    photos = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
