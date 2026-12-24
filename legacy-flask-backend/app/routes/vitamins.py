from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import User, VitaminRecommendation, db
from app.services.ai_service import get_vitamin_recommendation

bp = Blueprint('vitamins', __name__)

@bp.route('/recommend', methods=['POST'])
@jwt_required()
def recommend_vitamins():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    # Get AI recommendation based on health conditions and lifestyle
    recommendation = get_vitamin_recommendation(data)
    
    # Save the recommendation
    vitamin_rec = VitaminRecommendation(
        user_id=user_id,
        health_conditions=data.get('health_conditions', ''),
        lifestyle_factors=data.get('lifestyle_factors', ''),
        recommendations=recommendation
    )
    
    db.session.add(vitamin_rec)
    db.session.commit()
    
    return jsonify({
        'recommendation': recommendation
    }), 200

@bp.route('/history', methods=['GET'])
@jwt_required()
def get_recommendation_history():
    user_id = get_jwt_identity()
    recommendations = VitaminRecommendation.query.filter_by(user_id=user_id).all()
    
    return jsonify([{
        'id': rec.id,
        'health_conditions': rec.health_conditions,
        'lifestyle_factors': rec.lifestyle_factors,
        'recommendations': rec.recommendations,
        'created_at': rec.created_at.isoformat()
    } for rec in recommendations]), 200 