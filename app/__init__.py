import os
from flask import Flask

def create_app():
    app = Flask(__name__)
    
    # Configure secrets and database
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_key_for_task_management_129837')
    
    # Ensure the instance folder exists for SQLite
    instance_path = os.path.join(app.root_path, '..', 'instance')
    os.makedirs(instance_path, exist_ok=True)
    
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
        'DATABASE_URL', 
        f"sqlite:///{os.path.normpath(os.path.join(instance_path, 'database.db'))}"
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Import db from models and initialize
    from app.models import db
    db.init_app(app)

    # Custom template filters
    @app.template_filter('datetimeformat')
    def datetimeformat(value, format='%Y-%m-%d'):
        if value is None:
            return ""
        return value.strftime(format)

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)

    return app
