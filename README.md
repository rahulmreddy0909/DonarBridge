# DonorBridge - Transparent NGO Donation Platform

A comprehensive web application that provides complete transparency for NGO donations through blockchain tracking for monetary contributions and supply chain tracking for item donations.

## Features

### 1. Blockchain Payment Tracking
Track every monetary donation through a transparent blockchain ledger with 4 stages:
- **Received**: Payment received from donor
- **Verified**: Transaction verified and confirmed
- **Allocated**: Funds allocated to specific programs
- **Disbursed**: Money used for intended purpose

Each transaction has a unique SHA-256 hash and timestamp for complete transparency.

### 2. Supply Chain Tracking
Real-time tracking of donated items through 4 stages:
- **Pickup Scheduled**: Item collection scheduled from donor
- **In Transit**: Item collected and moving to NGO
- **Delivered**: Item delivered to NGO warehouse
- **Distributed**: Item distributed to beneficiaries

Includes location tracking with latitude/longitude and NGO feedback.

### 3. ML-Powered Recommendations
- Uses Haversine distance calculation to find NGOs within 50km
- Priority-based scoring (high/medium/low)
- Personalized recommendations based on your location
- Shows most urgent needs from nearby NGOs

### 4. User Dashboard
Track your impact with:
- Total number of donations
- Total monetary contributions
- Items donated count
- **Impact Value**: See the multiplied value of your donations (e.g., ₹1000 donation = ₹12,000+ impact)
- Recent donations with tracking links

### 5. Dual Donation Types
**Money Donations:**
- Quick donation amounts (₹500, ₹1000, ₹2000, ₹5000)
- Automatic blockchain tracking
- Transparent fund utilization

**Item Donations:**
- Categories: Clothing, Food, Education, Medical, Shelter
- Quantity and value tracking
- Real-time supply chain updates
- NGO feedback on received items

## Getting Started

### Prerequisites
The application is already configured and running. All dependencies are installed:
- Python 3.11
- Flask
- SQLAlchemy
- scikit-learn
- pandas

### Running the Application

The app runs automatically via the workflow. To manually run:
```bash
python app.py
```

The application will be available at: `http://0.0.0.0:5000`

### First-Time Setup

1. **Register an Account**
   - Click "Register" in the navigation
   - Fill in your details
   - Click "Get My Location" to enable personalized recommendations
   - Submit to create your account

2. **Login**
   - Use your username and password to login
   - You'll be redirected to your dashboard

3. **Make a Donation**
   - Choose between Money or Items
   - Select an NGO
   - Fill in donation details
   - Submit and receive a tracking number

4. **Track Your Donation**
   - View blockchain stages for money donations
   - See supply chain updates for item donations
   - Get NGO feedback when available

## Sample NGOs

The application comes pre-loaded with 5 sample NGOs:

1. **Hope Foundation** (Mumbai)
   - Focus: Food and shelter for homeless

2. **Care India** (Delhi)
   - Focus: Healthcare and education

3. **Seva Trust** (Bangalore)
   - Focus: Rural development and skill training

4. **Smile Foundation** (Chennai)
   - Focus: Child education and welfare

5. **Green Earth NGO** (Pune)
   - Focus: Environmental conservation

Each NGO has multiple urgent needs across different categories.

## Understanding Your Impact

The platform multiplies your donation value to show real impact:

| Category | Multiplier | Example |
|----------|-----------|---------|
| Food | 15x | ₹1000 → ₹15,000 impact |
| Clothing | 10x | ₹1000 → ₹10,000 impact |
| Education | 20x | ₹1000 → ₹20,000 impact |
| Medical | 25x | ₹1000 → ₹25,000 impact |
| Shelter | 30x | ₹1000 → ₹30,000 impact |

## Tracking Number Format

Every donation receives a unique tracking number:
```
DB-YYYYMMDDHHMMSS-XXXXXX
```
Example: `DB-20251126143052-A7K9P2`

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite with SQLAlchemy ORM
- **ML**: scikit-learn for recommendations
- **Frontend**: HTML5, CSS3 (Dark Theme), JavaScript
- **Authentication**: Flask-Login with password hashing

## Security

- Passwords are hashed using Werkzeug's security functions
- Session management via Flask-Login
- Secret key configuration via environment variables
- SQL injection protection through SQLAlchemy ORM

## File Structure

```
DonorBridge/
├── app.py                      # Main Flask application
├── models.py                   # Database models
├── ml_recommender.py           # ML recommendation engine
├── templates/                  # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   ├── dashboard.html
│   ├── donate.html
│   ├── track.html
│   ├── ngos.html
│   └── ngo_detail.html
├── static/
│   ├── css/style.css          # Dark theme styles
│   ├── js/main.js             # JavaScript functionality
│   └── images/logo.png        # DonorBridge logo
└── donorbridge.db             # SQLite database (auto-created)
```

## Environment Variables

- `SESSION_SECRET`: Flask session secret (set for production)

## Future Enhancements

1. Real blockchain integration (Ethereum/Polygon)
2. Live GPS tracking for item deliveries
3. Photo upload for donation verification
4. Email/SMS notifications
5. NGO admin portal
6. Advanced analytics and reporting

## Support

For issues or questions, check the NGO contact information or review the tracking details.

## License

Built for transparent, trustworthy NGO donations.

---

**Note**: This is a development version with mock blockchain and sample data. For production use, integrate with actual blockchain networks and payment gateways.
