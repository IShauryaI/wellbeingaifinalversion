from app import create_app, db
from app.models import User, CompanyProfile, MedicineReview, SkincareRecommendation, VitaminRecommendation
import os

app = create_app()
# Define absolute database path
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.db')

if __name__ == '__main__':
    with app.app_context():
        # Check if tables need to be created (don't drop existing tables)
        if not os.path.exists(DB_PATH):
            db.create_all()
            print(f"Database tables created at {DB_PATH}")
        else:
            print(f"Using existing database at {DB_PATH}")
    
    # Disable auto-reloader to prevent database recreation
    app.run(debug=True, port=5001, use_reloader=False) 