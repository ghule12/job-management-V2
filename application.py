from flask import Flask
from flask_login import LoginManager
from flask_migrate import Migrate
import os
from dotenv import load_dotenv
from extensions import db
from models import User

load_dotenv()

# Create Flask application
app = Flask(__name__, template_folder='app/templates')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///job_management.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Register blueprints
from app.routes.auth import bp as auth_bp
from app.routes.main import bp as main_bp
from app.routes.jobs import bp as jobs_bp
from app.routes.teams import bp as teams_bp
from app.routes.members import bp as members_bp

app.register_blueprint(auth_bp)
app.register_blueprint(main_bp)
app.register_blueprint(jobs_bp)
app.register_blueprint(teams_bp)
app.register_blueprint(members_bp)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create default admin user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Default admin user created: username='admin', password='admin123'")
    
    app.run(debug=True)
