# import jwt
# import datetime
# from functools import wraps
# from flask import request, jsonify
# import os

# SECRET_KEY = os.environ.get("JWT_SECRET", "dev_jwt_secret")

# def generate_token(user_id):
#     payload = {
#         'user_id': user_id,
#         'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=6)
#     }
#     token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')
#     return token

# def token_required(f):
#     @wraps(f)
#     def decorated(*args, **kwargs):
#         token = None
#         if 'Authorization' in request.headers:
#             bearer = request.headers['Authorization']
#             token = bearer.split()[1] if ' ' in bearer else bearer

#         if not token:
#             return jsonify({'message': 'Token is missing!'}), 401

#         try:
#             data = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
#             current_user_id = data['user_id']
#         except jwt.ExpiredSignatureError:
#             return jsonify({'message': 'Token expired!'}), 401
#         except Exception:
#             return jsonify({'message': 'Invalid token!'}), 401

#         return f(current_user_id, *args, **kwargs)

#     return decorated


from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from functools import wraps
from flask import jsonify

# Generate JWT token using flask_jwt_extended
def generate_token(user_id):
    return create_access_token(identity=user_id)

# Optional: Custom decorator if you want to extract user_id inside route functions
def token_required(f):
    @wraps(f)
    @jwt_required()
    def decorated(*args, **kwargs):
        current_user_id = get_jwt_identity()
        return f(current_user_id, *args, **kwargs)
    return decorated
