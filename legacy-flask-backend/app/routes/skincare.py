from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import User, SkincareRecommendation, db
from app.services.ai_service import get_skincare_recommendation

bp = Blueprint('skincare', __name__)

@bp.route('/recommend', methods=['POST'])
@jwt_required()
def recommend_skincare():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    # Get AI recommendation based on skin type and concerns
    recommendation = get_skincare_recommendation(data)
    
    # Save the recommendation
    skincare_rec = SkincareRecommendation(
        user_id=user_id,
        skin_type=data['skin_type'],
        concerns=data.get('concerns', ''),
        recommendations=recommendation
    )
    
    db.session.add(skincare_rec)
    db.session.commit()
    
    return jsonify({
        'recommendation': recommendation
    }), 200

@bp.route('/history', methods=['GET'])
@jwt_required()
def get_recommendation_history():
    user_id = get_jwt_identity()
    recommendations = SkincareRecommendation.query.filter_by(user_id=user_id).all()
    
    return jsonify([{
        'id': rec.id,
        'skin_type': rec.skin_type,
        'concerns': rec.concerns,
        'recommendations': rec.recommendations,
        'created_at': rec.created_at.isoformat()
    } for rec in recommendations]), 200 