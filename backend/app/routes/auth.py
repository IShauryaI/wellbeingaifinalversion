from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.models import User, CompanyProfile, db

bp = Blueprint('auth', __name__)

@bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        print(f"Registration attempt with email: {data.get('email')}, is_pharma_rep: {data.get('is_pharma_rep')}")
        
        if not data or 'email' not in data or 'password' not in data:
            print("Missing required fields in registration")
            return jsonify({'error': 'Missing required fields'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            print(f"Email {data['email']} already registered")
            return jsonify({'error': 'Email already registered'}), 400
        
        # Create user
        user = User(
            email=data['email'],
            password=generate_password_hash(data['password']),
            is_pharma_rep=data.get('is_pharma_rep', False)
        )
        
        db.session.add(user)
        db.session.flush()  # Get the user ID without committing
        print(f"Created user with ID: {user.id}, email: {user.email}, is_pharma_rep: {user.is_pharma_rep}")
        
        # If this is a PharmaRep, create company profile
        if data.get('is_pharma_rep'):
            company_profile = CompanyProfile(
                user_id=user.id,
                company_name=data.get('company_name'),
                company_type=data.get('company_type'),
                registration_number=data.get('registration_number'),
                company_address=data.get('company_address'),
                contact_number=data.get('contact_number'),
                website_url=data.get('website_url'),
                company_description=data.get('company_description')
            )
            db.session.add(company_profile)
            print(f"Created company profile for user {user.id}: {data.get('company_name')}")
        
        db.session.commit()
        print(f"Committed user registration for {user.email}")
        
        # Create access token immediately after registration
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'is_pharma_rep': user.is_pharma_rep
        }), 201
    except Exception as e:
        db.session.rollback()
        print(f"Registration error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        print(f"Login attempt with email: {data.get('email')}")
        
        if not data or 'email' not in data or 'password' not in data:
            print("Missing required fields in login")
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Debug: Check all users in database
        all_users = User.query.all()
        print(f"All users in database: {[u.email for u in all_users]}")
        
        user = User.query.filter_by(email=data['email']).first()
        
        if not user:
            print(f"No user found with email: {data['email']}")
            # Specific error for non-existent user
            return jsonify({'error': 'User not found', 'code': 'USER_NOT_FOUND'}), 401
        
        print(f"Found user: {user.email}, checking password...")
        if not check_password_hash(user.password, data['password']):
            print("Password verification failed")
            # Error for incorrect password
            return jsonify({'error': 'Invalid password', 'code': 'INVALID_PASSWORD'}), 401
        
        access_token = create_access_token(identity=user.id)
        print(f"Login successful for {user.email}, is_pharma_rep: {user.is_pharma_rep}")
        return jsonify({
            'access_token': access_token,
            'is_pharma_rep': user.is_pharma_rep
        }), 200
    except Exception as e:
        print(f"Login error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'id': user.id,
            'email': user.email,
            'is_pharma_rep': user.is_pharma_rep
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500 