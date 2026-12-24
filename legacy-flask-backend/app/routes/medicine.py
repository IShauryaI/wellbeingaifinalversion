from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import User, MedicineReview, db
import pandas as pd
from app.services.ai_service import get_medicine_recommendation

bp = Blueprint('medicine', __name__)

@bp.route('/recommend', methods=['POST'])
@jwt_required()
def recommend_medicine():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    # Get AI recommendation based on questionnaire
    recommendation = get_medicine_recommendation(data)
    
    return jsonify({
        'recommendation': recommendation
    }), 200

@bp.route('/review', methods=['POST'])
def add_review():
    try:
        print("Received review request")
        data = request.get_json()
        print("Request data:", data)
        
        # Validate required fields
        if not data:
            print("No data provided")
            return jsonify({'error': 'No data provided'}), 422
            
        if not data.get('medicine_name'):
            print("Missing medicine_name")
            return jsonify({'error': 'Medicine name is required'}), 422
            
        if not data.get('rating'):
            print("Missing rating")
            return jsonify({'error': 'Rating is required'}), 422
            
        if not data.get('review_text'):
            print("Missing review_text")
            return jsonify({'error': 'Review text is required'}), 422
            
        # Create review without user_id for anonymous reviews
        review = MedicineReview(
            medicine_name=data['medicine_name'],
            condition=data.get('condition'),
            duration=data.get('duration'),
            dosage=data.get('dosage'),
            age=data.get('age'),
            rating=data['rating'],
            review_text=data['review_text'],
            side_effects_text=data.get('side_effects_text'),
            would_recommend=data.get('would_recommend')
        )
        
        print("Creating review with data:", {
            'medicine_name': data['medicine_name'],
            'condition': data.get('condition'),
            'duration': data.get('duration'),
            'dosage': data.get('dosage'),
            'age': data.get('age'),
            'rating': data['rating'],
            'review_text': data['review_text'],
            'side_effects_text': data.get('side_effects_text'),
            'would_recommend': data.get('would_recommend')
        })
        
        db.session.add(review)
        db.session.commit()
        print("Review added successfully")
        
        return jsonify({'message': 'Review added successfully'}), 201
    except Exception as e:
        db.session.rollback()
        print("Error adding review:", str(e))
        print("Error type:", type(e))
        import traceback
        print("Traceback:", traceback.format_exc())
        return jsonify({'error': 'Failed to add review. Please try again.'}), 500

@bp.route('/reviews', methods=['GET'])
def get_reviews():
    try:
        reviews = MedicineReview.query.all()
        return jsonify([{
            'id': review.id,
            'medicine_name': review.medicine_name,
            'condition': review.condition,
            'duration': review.duration,
            'dosage': review.dosage,
            'age': review.age,
            'rating': review.rating,
            'review_text': review.review_text,
            'side_effects_text': review.side_effects_text,
            'would_recommend': review.would_recommend,
            'created_at': review.created_at.isoformat()
        } for review in reviews]), 200
    except Exception as e:
        print(f"Error getting reviews: {str(e)}")  # Add logging
        return jsonify({'error': 'Failed to load reviews. Please try again.'}), 500

@bp.route('/insights', methods=['GET'])
@jwt_required()
def get_insights():
    try:
        # Check if user is pharma rep
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user.is_pharma_rep:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Get insights from reviews
        reviews = MedicineReview.query.all()
        
        # Calculate average ratings per medicine
        medicine_ratings = {}
        for review in reviews:
            if review.medicine_name not in medicine_ratings:
                medicine_ratings[review.medicine_name] = {'total': 0, 'count': 0}
            medicine_ratings[review.medicine_name]['total'] += review.rating
            medicine_ratings[review.medicine_name]['count'] += 1
        
        insights = {
            'average_ratings': {
                medicine: data['total'] / data['count']
                for medicine, data in medicine_ratings.items()
            },
            'total_reviews': len(reviews)
        }
        
        return jsonify(insights), 200
    except Exception as e:
        print(f"Error getting insights: {str(e)}")  # Add logging
        return jsonify({'error': 'Failed to load insights. Please try again.'}), 500 