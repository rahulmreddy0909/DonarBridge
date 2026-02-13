
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_session import Session
from models import db, User, NGO, NGONeed, Donation, BlockchainRecord, SupplyChainRecord, DonationFeedback
from ml_recommender import DonationRecommender
import os
from datetime import datetime, timedelta
import hashlib
import random
import string

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///donorbridge.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_FILE_DIR'] = '/tmp/flask_session'
app.config['SESSION_PERMANENT'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
app.config['SESSION_COOKIE_SAMESITE'] = 'None'
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True

Session(app)
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.session_protection = None

recommender = DonationRecommender()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def generate_tracking_number():
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"DB-{timestamp}-{random_part}"

def generate_transaction_hash(donation_id, stage):
    data = f"{donation_id}-{stage}-{datetime.now().isoformat()}"
    return hashlib.sha256(data.encode()).hexdigest()

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    recommended_items = []
    if current_user.is_authenticated and current_user.latitude and current_user.longitude:
        ngos = NGO.query.all()
        ngos_with_needs = [{'ngo': ngo} for ngo in ngos]
        recommended_items = recommender.get_recommended_items(
            current_user.latitude, current_user.longitude, ngos_with_needs
        )
    else:
        all_needs = NGONeed.query.order_by(NGONeed.priority.desc()).limit(10).all()
        recommended_items = [{
            'ngo_name': need.ngo.name,
            'ngo_id': need.ngo_id,
            'item_name': need.item_name,
            'item_category': need.item_category,
            'quantity_needed': need.quantity_needed,
            'priority': need.priority,
            'distance': None,
            'description': need.description
        } for need in all_needs]
    
    return render_template('index.html', recommended_items=recommended_items)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Log incoming form keys for debugging
        try:
            app.logger.debug('Register form keys: %s', list(request.form.keys()))
        except Exception:
            pass

        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        location = request.form.get('location', '').strip()
        # request.form.get supports a `type` parameter, but be defensive converting floats
        try:
            latitude = float(request.form.get('latitude')) if request.form.get('latitude') else None
        except Exception:
            latitude = None
        try:
            longitude = float(request.form.get('longitude')) if request.form.get('longitude') else None
        except Exception:
            longitude = None
        
        if not username or not email or not password:
            flash('Please fill in all required fields', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('register'))
        
        try:
            user = User(username=username, email=email, location=location, 
                       latitude=latitude, longitude=longitude)
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            app.logger.info('User created: %s (%s)', username, email)
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            app.logger.exception('Registration error for %s', username)
            flash('An error occurred during registration. Please try again.', 'error')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Please enter both username and password', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=True)
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    total_donations = current_user.get_total_donations()
    monetary_total = current_user.get_monetary_total()
    item_count = current_user.get_item_count()
    
    total_impact = 0
    for donation in current_user.donations:
        if donation.donation_type == 'money':
            impact = recommender.calculate_donation_impact(donation.amount)
            total_impact += impact['impact_value']
        elif donation.donation_type == 'item' and donation.item_value:
            impact = recommender.calculate_donation_impact(donation.item_value, donation.item_category or 'general')
            total_impact += impact['impact_value']
    
    recent_donations = Donation.query.filter_by(user_id=current_user.id).order_by(
        Donation.created_at.desc()
    ).limit(5).all()
    
    recommended_items = []
    if current_user.latitude and current_user.longitude:
        ngos = NGO.query.all()
        ngos_with_needs = [{'ngo': ngo} for ngo in ngos]
        recommended_items = recommender.get_recommended_items(
            current_user.latitude, current_user.longitude, ngos_with_needs
        )[:6]
    
    return render_template('dashboard.html', 
                         total_donations=total_donations,
                         monetary_total=monetary_total,
                         item_count=item_count,
                         total_impact=total_impact,
                         recent_donations=recent_donations,
                         recommended_items=recommended_items)

@app.route('/donate', methods=['GET', 'POST'])
@login_required
def donate():
    if request.method == 'POST':
        donation_type = request.form.get('donation_type')
        ngo_id = request.form.get('ngo_id', type=int)
        
        tracking_number = generate_tracking_number()
        
        if donation_type == 'money':
            amount = request.form.get('amount', type=float)
            
            donation = Donation(
                user_id=current_user.id,
                ngo_id=ngo_id,
                donation_type='money',
                amount=amount,
                tracking_number=tracking_number,
                status='processing'
            )
            db.session.add(donation)
            db.session.flush()
            
            stages = ['received', 'verified', 'allocated', 'disbursed']
            for i, stage in enumerate(stages):
                blockchain_record = BlockchainRecord(
                    donation_id=donation.id,
                    transaction_hash=generate_transaction_hash(donation.id, stage),
                    stage=stage,
                    amount=amount / len(stages) if stage == 'disbursed' else amount,
                    description=f"Payment {stage}",
                    status='completed' if i == 0 else 'pending'
                )
                db.session.add(blockchain_record)
            
            db.session.commit()
            flash(f'Donation successful! Tracking number: {tracking_number}', 'success')
            return redirect(url_for('track_donation', tracking_number=tracking_number))
        
        elif donation_type == 'item':
            item_name = request.form.get('item_name')
            item_category = request.form.get('item_category')
            item_quantity = request.form.get('item_quantity', type=int)
            item_value = request.form.get('item_value', type=float)
            
            donation = Donation(
                user_id=current_user.id,
                ngo_id=ngo_id,
                donation_type='item',
                item_name=item_name,
                item_category=item_category,
                item_quantity=item_quantity,
                item_value=item_value,
                tracking_number=tracking_number,
                status='pickup_scheduled'
            )
            db.session.add(donation)
            db.session.flush()
            
            supply_stages = [
                ('Pickup Scheduled', 'Item pickup from donor scheduled'),
                ('In Transit', 'Item collected and in transit to NGO'),
                ('Delivered', 'Item delivered to NGO warehouse'),
                ('Distributed', 'Item distributed to beneficiaries')
            ]
            
            for i, (status, description) in enumerate(supply_stages):
                supply_record = SupplyChainRecord(
                    donation_id=donation.id,
                    location=current_user.location if i == 0 else 'In Transit',
                    status=status,
                    description=description,
                    latitude=current_user.latitude if i == 0 else None,
                    longitude=current_user.longitude if i == 0 else None
                )
                db.session.add(supply_record)
            
            db.session.commit()
            flash(f'Item donation registered! Tracking number: {tracking_number}', 'success')
            return redirect(url_for('track_donation', tracking_number=tracking_number))
    
    ngos = NGO.query.all()
    return render_template('donate.html', ngos=ngos)

@app.route('/track/<tracking_number>')
@login_required
def track_donation(tracking_number):
    donation = Donation.query.filter_by(tracking_number=tracking_number).first_or_404()
    
    if donation.user_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('dashboard'))
    
    blockchain_records = []
    supply_chain_records = []
    
    if donation.donation_type == 'money':
        blockchain_records = BlockchainRecord.query.filter_by(
            donation_id=donation.id
        ).order_by(BlockchainRecord.timestamp).all()
    else:
        supply_chain_records = SupplyChainRecord.query.filter_by(
            donation_id=donation.id
        ).order_by(SupplyChainRecord.timestamp).all()
    
    feedback = DonationFeedback.query.filter_by(donation_id=donation.id).first()
    
    return render_template('track.html', 
                         donation=donation,
                         blockchain_records=blockchain_records,
                         supply_chain_records=supply_chain_records,
                         feedback=feedback)

@app.route('/ngos')
def ngos():
    all_ngos = NGO.query.all()
    
    nearby_ngos = []
    if current_user.is_authenticated and current_user.latitude and current_user.longitude:
        nearby_ngos = recommender.get_nearby_ngos(
            current_user.latitude, current_user.longitude, all_ngos
        )
    
    return render_template('ngos.html', ngos=all_ngos, nearby_ngos=nearby_ngos)

@app.route('/ngo/<int:ngo_id>')
def ngo_detail(ngo_id):
    ngo = NGO.query.get_or_404(ngo_id)
    needs = NGONeed.query.filter_by(ngo_id=ngo_id).all()
    return render_template('ngo_detail.html', ngo=ngo, needs=needs)

def init_sample_data():
    if NGO.query.count() == 0:
        sample_ngos = [
            {'name': 'Hope Foundation', 'description': 'Providing food and shelter to homeless', 
             'location': 'Mumbai, India', 'latitude': 19.0760, 'longitude': 72.8777,
             'contact_email': 'contact@hopefoundation.org', 'contact_phone': '+91-22-12345678'},
            {'name': 'Care India', 'description': 'Healthcare and education for underprivileged',
             'location': 'Delhi, India', 'latitude': 28.7041, 'longitude': 77.1025,
             'contact_email': 'info@careindia.org', 'contact_phone': '+91-11-23456789'},
            {'name': 'Seva Trust', 'description': 'Rural development and skill training',
             'location': 'Bangalore, India', 'latitude': 12.9716, 'longitude': 77.5946,
             'contact_email': 'contact@sevatrust.org', 'contact_phone': '+91-80-34567890'},
            {'name': 'Smile Foundation', 'description': 'Child education and welfare programs',
             'location': 'Chennai, India', 'latitude': 13.0827, 'longitude': 80.2707,
             'contact_email': 'info@smilefoundation.org', 'contact_phone': '+91-44-45678901'},
            {'name': 'Green Earth NGO', 'description': 'Environmental conservation and awareness',
             'location': 'Pune, India', 'latitude': 18.5204, 'longitude': 73.8567,
             'contact_email': 'contact@greenearth.org', 'contact_phone': '+91-20-56789012'}
        ]
        
        for ngo_data in sample_ngos:
            ngo = NGO(**ngo_data)
            db.session.add(ngo)
        
        db.session.commit()
        
        item_categories = [
            ('Clothing', ['Winter Jackets', 'Blankets', 'School Uniforms', 'Shoes']),
            ('Food', ['Rice', 'Cooking Oil', 'Pulses', 'Wheat Flour']),
            ('Education', ['Textbooks', 'Notebooks', 'Stationery', 'School Bags']),
            ('Medical', ['First Aid Kits', 'Medicines', 'Wheelchairs', 'Medical Equipment']),
            ('Shelter', ['Mattresses', 'Pillows', 'Bedsheets', 'Mosquito Nets'])
        ]
        
        priorities = ['high', 'medium', 'low']
        ngos = NGO.query.all()
        
        for ngo in ngos:
            for category, items in item_categories:
                for item in random.sample(items, 2):
                    need = NGONeed(
                        ngo_id=ngo.id,
                        item_category=category,
                        item_name=item,
                        quantity_needed=random.randint(10, 100),
                        priority=random.choice(priorities),
                        description=f"Urgent need for {item.lower()} to support our programs"
                    )
                    db.session.add(need)
        
        db.session.commit()

with app.app_context():
    db.create_all()
    init_sample_data()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
