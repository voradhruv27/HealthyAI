# import os
# import logging
# from flask import Flask
# from flask_sqlalchemy import SQLAlchemy
# from flask_cors import CORS
# from werkzeug.middleware.proxy_fix import ProxyFix
# from sqlalchemy.orm import DeclarativeBase

# # Configure logging
# logging.basicConfig(level=logging.DEBUG)

# class Base(DeclarativeBase):
#     pass

# # Create database instance
# db = SQLAlchemy(model_class=Base)

# # Create Flask app
# app = Flask(__name__)
# app.secret_key = os.environ.get("SESSION_SECRET", "dev_secret_key_change_in_production")
# app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# # Configure database - using SQLite for simplicity
# app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "mongodb://localhost:27017/HealthyAI")
# app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
#     "pool_recycle": 300,
#     "pool_pre_ping": True,
# }

# # Initialize database
# db.init_app(app)

# # Configure CORS
# CORS(app)

# # Import models and routes after app initialization
# with app.app_context():
#     import models
#     import routes
#     db.create_all()

# # Health check endpoint
# @app.route('/health')
# def health_check():
#     return {'status': 'healthy', 'service': 'HealthyAI Backend'}, 200

# if __name__ == '__main__':
#     app.run(debug=True, host='0.0.0.0', port=5000)


# import os
# import logging
# from flask import Flask
# from flask_cors import CORS
# from werkzeug.middleware.proxy_fix import ProxyFix
# from pymongo import MongoClient
# from dotenv import load_dotenv

# # Load environment variables from .env
# load_dotenv()

# # Configure logging
# logging.basicConfig(level=logging.DEBUG)

# # Create Flask app
# app = Flask(__name__)
# app.secret_key = os.environ.get("SESSION_SECRET", "dev_secret_key_change_in_production")
# app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# # Configure MongoDB
# MONGO_URI = os.environ.get("DATABASE_URL")
# client = MongoClient(MONGO_URI)

# # Extract DB name from URI if not using get_default_database()
# db_name = MongoClient(MONGO_URI).get_default_database().name if '/' in MONGO_URI.split('//')[-1] else 'HealthyAI'
# db = client[db_name]

# # Log DB connection
# app.logger.info(f"Connected to MongoDB at {MONGO_URI}, using database '{db_name}'")

# # Make `db` accessible globally (optional)
# app.db = db

# # Configure CORS
# CORS(app)

# # Import routes after DB setup
# with app.app_context():
#     import routes  # You can use `from flask import current_app` in routes to access `current_app.db`

# # Health check endpoint
# @app.route('/health')
# def health_check():
#     return {'status': 'healthy', 'service': 'HealthyAI Backend'}, 200

# if __name__ == '__main__':
#     app.run(debug=True, host='0.0.0.0', port=5000)


from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from pymongo import MongoClient
from dotenv import load_dotenv
from routes import routes


app = Flask(__name__)

CORS(app,origins='http://localhost:5173', supports_credentials=True)

app.register_blueprint(routes)


load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
print(f"Connecting to MongoDB at: {MONGO_URI}")
client = MongoClient(MONGO_URI)
db = client["HealthyAI"]
users_collection = db["users"]

@app.route('/api/hello', methods=['GET'])
def hello():
    return jsonify({"message": "Hello from Flask!"})

# ✅ New Route to Save User Input
@app.route('/save-user-input', methods=['POST'])
def save_user_input():
    try:
        data = request.json
        required_fields = [
            "user_id", "name", "age", "weight", "height",
            "activityLevel", "goal", "diet_type", "allergy"
        ]
        if not all(field in data for field in required_fields):
            return jsonify({"error": "Missing required fields"}), 400

        db.user_inputs.insert_one(data)
        return jsonify({"message": "User input saved successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
    # ✅ New Route to Save Users Registration
@app.route('/create-user', methods=['POST'])
def create_user():
    try:
        data = request.json
        required_fields = ["user_id", "email", "password"]

        if not all(field in data for field in required_fields):
            return jsonify({"error": "Missing required user fields"}), 400

        # Optional: Check if user already exists
        if db.users.find_one({"user_id": data["user_id"]}):
            return jsonify({"error": "User already exists"}), 409

        db.users.insert_one(data)
        return jsonify({"message": "User created successfully"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
