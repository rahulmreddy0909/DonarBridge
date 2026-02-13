from app import app, db
from models import User

if __name__ == '__main__':
    test_username = 'testuser_for_debug'
    test_email = 'debug_test@example.com'
    with app.app_context():
        # Remove existing test user if present
        existing = User.query.filter_by(username=test_username).first()
        if existing:
            db.session.delete(existing)
            db.session.commit()

        client = app.test_client()
        data = {
            'username': test_username,
            'email': test_email,
            'password': 'secret123',
            'location': 'Debug City',
            'latitude': '12.34',
            'longitude': '56.78'
        }

        resp = client.post('/register', data=data, follow_redirects=False)
        print('POST /register -> status:', resp.status_code)
        print('Location header:', resp.headers.get('Location'))

        user = User.query.filter_by(username=test_username).first()
        print('User created in DB?:', bool(user))
        if user:
            print('User id:', user.id, 'email:', user.email)

        if resp.status_code != 302:
            print('\nResponse body (truncated):')
            print(resp.data.decode()[:2000])
