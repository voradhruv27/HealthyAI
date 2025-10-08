from flask import Blueprint, request, jsonify, current_app
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from utils.nutri_calculator import calculate_nutrition_targets, filter_foods_for_user
from utils.meal_generator import generate_complete_meal_plan, load_recipes, find_matching_recipes_for_mealplan
from utils.auth_utils import generate_token, token_required
import logging
import os
from dotenv import load_dotenv
from bson import ObjectId
from flask_jwt_extended import current_user, jwt_required, get_jwt_identity, create_access_token


load_dotenv()

# 📌 Initialize Blueprint
routes = Blueprint('routes', __name__,url_prefix='/api')

# 📌 Setup MongoDB
client = MongoClient(os.getenv("MONGO_URI"))
db = client["HealthyAI"]
users = db["users"]
user_inputs = db["user_inputs"]

# 🔐 User Registration

# @routes.route('/register', methods=['POST'])
# def register():
#     data = request.json
#     email = data.get('email', '').strip().lower()
#     password = data.get('password')
#     # name = data.get('name', '').strip()

#     if not email or not password:
#         return jsonify({'error': 'Email and password are required'}), 400

#     if db.users.find_one({'email': email}):
#         return jsonify({'error': 'User already exists'}), 409

#     hashed_password = generate_password_hash(password)
#     user_id = users.insert_one({
#         # 'name': name,
#         'email': email,
#         'password': hashed_password
#     }).inserted_id

#     return jsonify({
#         'message': 'User registered successfully',
#         'user_id': str(user_id)
#     }), 201
@routes.route('/register', methods=['POST'])
def register():
    data = request.json
    email = data.get('email', '').strip().lower()
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    if users.find_one({'email': email}):
        return jsonify({'error': 'User already exists'}), 409

    hashed_password = generate_password_hash(password)
    user_id = users.insert_one({
        'email': email,
        'password': hashed_password
    }).inserted_id

    return jsonify({'message': 'User registered successfully', 'user_id': str(user_id)}), 201



# 🔐 Login and Token Generation

# @routes.route('/login', methods=['POST'])
# def login():
#     data = request.json
#     email = data.get('email', '').strip().lower()
#     password = data.get('password')

#     if not email or not password:
#         return jsonify({'message': 'Email and password required'}), 400

#     user = db.users.find_one({'email': email})
#     if not user:
#         return jsonify({'message': 'User not found'}), 404

#     if not check_password_hash(user['password'], password):
#         return jsonify({'message': 'Incorrect password'}), 401

#     token = generate_token(str(user['_id']))
#     if isinstance(token, bytes):  # Convert bytes to string if needed
#         token = token.decode('utf-8')

#     return jsonify({'token': token}), 200
@routes.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email', '').strip().lower()
    password = data.get('password')

    user = users.find_one({'email': email})
    if not user:
        return jsonify({'message': 'User not found'}), 404

    if not check_password_hash(user['password'], password):
        return jsonify({'message': 'Incorrect password'}), 401

    user_id = str(user['_id'])
    token = generate_token(user_id)

    # Return the full user object (safe fields only!)
    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': {
            'id': user_id,
            'email': user['email'],
            'name': user.get('name', ''),
            # Add other fields as needed, but avoid sending sensitive info like password
        }
    }), 200


# ✅ Save or Update Profile (Protected)

@routes.route('/user_inputs', methods=['POST'])
@jwt_required()
def save_or_update_user_inputs():
    user_id = get_jwt_identity()
    input_data = request.get_json()

    if not input_data:
        return jsonify({"error": "No input data provided"}), 400

    try:
        # Step 1: Add user ID to input data
        input_data['user_id'] = user_id

        # Step 2: Calculate nutrition targets
        nutrition_targets = calculate_nutrition_targets(input_data)
        # print(nutrition_targets)
        input_data['nutrition_targets'] = nutrition_targets
        # print(input_data)

        # Step 3: Filter foods by preference (veg, allergy)
        filtered_foods, remaining_data = filter_foods_for_user(input_data)
        if not filtered_foods:
            return jsonify({'error': 'No suitable foods found for your preferences'}), 400
        
        # Step 4: Generate full ingredients plan
        ingredient_list = generate_complete_meal_plan(filtered_foods, nutrition_targets)
        # print("Meal Plan structure:", ingredient_list.keys())  # Should print: breakfast, lunch, etc.
        # print(ingredient_list)

        # Step to load recipe dataset
        recipes = load_recipes('/home/dhruv/Documents/Project/backend/data/indian_recipes_fully_cleaned_v2.json')

        # Step to match ingredient_list with recipe dataset
        meal_plan = find_matching_recipes_for_mealplan(ingredient_list, recipes, remaining_data)
        # print("Meal Plan structure:", meal_plan.keys())  # Should print: breakfast, lunch, etc.

        # ✅ Step 5: Clean meal plan for storage (only food names)
        def extract_food_names(meal_items):
            return [item.get('name') for item in meal_items]

        def clean_meal_plan(plan):
            cleaned = {}
            for meal_type, data in plan.items():
                cleaned[meal_type] = {
                    'main': extract_food_names(data.get('main', [])),
                    'alternatives': [
                        extract_food_names(alt) for alt in data.get('alternatives', [])
                    ]
                }
            return cleaned


        cleaned_meal_plan = clean_meal_plan(meal_plan)

        # ✅ Step 6: Prepare input data for DB (store only names)
        input_data['last_meal_plan'] = cleaned_meal_plan

        # Step 7: Save to MongoDB
        existing_data = user_inputs.find_one({"user_id": str(user_id)})
        if existing_data:
            user_inputs.update_one({"user_id": user_id}, {"$set": input_data})
        else:
            user_inputs.insert_one(input_data)

        # ✅ Step 8: Return full plan in response (for frontend)
        return jsonify({
            "nutrition_targets": nutrition_targets,
            "meal_plan": meal_plan,  # full version
            "ingredient_list": ingredient_list # send the pure ingredient data
        }), 200

    except Exception as e:
        print(f"❌ Error generating meal plan: {e}")
        return jsonify({"error": "Meal plan generation failed"}), 500
# @routes.route('/user_inputs', methods=['POST'])
# @jwt_required()
# def save_or_update_user_inputs():
#     user_id = get_jwt_identity()
#     input_data = request.get_json()

#     if not input_data:
#         return jsonify({"error": "No input data provided"}), 400

#     try:
#         # Step 1: Add user ID
#         input_data['user_id'] = user_id

#         # Step 2: Calculate nutrition targets
#         nutrition_targets = calculate_nutrition_targets(input_data)
#         input_data['nutrition_targets'] = nutrition_targets

#         # Step 3: Filter foods
#         filtered_foods, remaining_data = filter_foods_for_user(input_data)
#         if not filtered_foods:
#             return jsonify({'error': 'No suitable foods found for your preferences'}), 400

#         # Step 4: Generate ingredient list (nutrition data)
#         ingredient_list = generate_complete_meal_plan(filtered_foods, nutrition_targets)

#         # Step 5: Load recipes & match
#         recipes = load_recipes('/home/dhruv/Documents/Project/backend/data/indian_recipes_fully_cleaned_v2.json')
#         recipe_plan = find_matching_recipes_for_mealplan(ingredient_list, recipes, remaining_data)

#         # Step 6: Merge recipe info into ingredient_list so we keep nutrition values
#         merged_plan = {}
#         for meal_type in ingredient_list:
#             meal_data = ingredient_list.get(meal_type, {})
#             merged_plan[meal_type] = {
#             "main": meal_data.get("main", []),                # safe default
#             "alternatives": meal_data.get("alternatives", []) # safe default
#         }
#         # If recipe info exists for this meal, attach it
#         if meal_type in recipe_plan:
#             merged_plan[meal_type]["recipes"] = recipe_plan[meal_type]


#         # Step 7: Save only names to DB
#         def extract_food_names(meal_items):
#             return [item.get('name') for item in meal_items]

#         def clean_meal_plan(plan):
#             cleaned = {}
#             for meal_type, data in plan.items():
#                 cleaned[meal_type] = {
#                     'main': extract_food_names(data.get('main', [])),
#                     'alternatives': [extract_food_names(alt) for alt in data.get('alternatives', [])]
#                 }
#             return cleaned

#         cleaned_meal_plan = clean_meal_plan(ingredient_list)
#         input_data['last_meal_plan'] = cleaned_meal_plan

#         existing_data = user_inputs.find_one({"user_id": str(user_id)})
#         if existing_data:
#             user_inputs.update_one({"user_id": user_id}, {"$set": input_data})
#         else:
#             user_inputs.insert_one(input_data)

#         # Step 8: Send merged plan to frontend
#         return jsonify({
#             "nutrition_targets": nutrition_targets,
#             "meal_plan": merged_plan,  # ✅ recipes + nutrition together
#         }), 200

#     except Exception as e:
#         print(f"❌ Error generating meal plan: {e}")
#         return jsonify({"error": "Meal plan generation failed"}), 500



# ✅ Save Profile and Generate Meal
@routes.route('/user/profile', methods=['POST'])
@jwt_required()
def save_updated_profile():
    user_id = get_jwt_identity()
    data = request.get_json()

    required_fields = ['age', 'gender', 'weight', 'height', 'activity', 'goal', 'diet_type']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400

    # Add default allergy value and user_id
    data['user_id'] = user_id
    data['allergy'] = data.get('allergy', 'None')

    try:
        # Step 1: Calculate nutrition targets
        nutrition_targets = calculate_nutrition_targets(data)

        # Step 2: Filter foods (just for meal generation, not stored)
        filtered_foods = filter_foods_for_user(data)
        if not filtered_foods:
            return jsonify({'error': 'No suitable foods found'}), 400

        # Step 3: Generate meal plan (only for response, not stored)
        meal_plan = generate_complete_meal_plan(filtered_foods, nutrition_targets)

        # Step 4: Store only selected data
        profile_data = {
            'user_id': user_id,
            'age': data['age'],
            'gender': data['gender'],
            'weight': data['weight'],
            'height': data['height'],
            'activity': data['activity'],
            'goal': data['goal'],
            'diet_type': data['diet_type'],
            'allergy': data['allergy'],
            'nutrition_targets': nutrition_targets
        }

        user_inputs.update_one({'user_id': user_id}, {'$set': profile_data}, upsert=True)

        # Step 5: Return full response (but not saving meal_plan)
        return jsonify({
            'message': 'Profile saved and meal plan generated',
            'nutrition_targets': nutrition_targets,
            'meal_plan': meal_plan,
            'available_foods_count': len(filtered_foods)
        }), 200

    except Exception as e:
        logging.error(f"Meal generation failed: {e}")
        return jsonify({'error': 'Unable to generate meal plan'}), 500



# 🔁 Regenerate Meal Plan
    # @routes.route("/api/generate-meal", methods=["POST"])
    # @token_required
    # def generate_meal(current_user_id):
    #     # ✅ Fetch the user profile using ID
    #     user = user_inputs.find_one({"_id": ObjectId(current_user_id)})

    #     if not user:
    #         return jsonify({"error": "User not found"}), 404

    #     # ✅ Extract required fields
    #     gender = user.get("gender")
    #     age = user.get("age")
    #     height = user.get("height")
    #     weight = user.get("weight")
    #     activity = user.get("activity")
    #     goal = user.get("goal")
    #     allergies = user.get("allergies")

    #     # ✅ Ensure all are present
    #     if not all([gender, age, height, weight, activity, goal]):
    #         return jsonify({"error": "Incomplete user profile. Please fill out user_inputs first."}), 400

    #     # ✅ Generate meal plan using stored user profile
    #     meal_plan = generate_complete_meal_plan(
    #         gender=gender,
    #         age=age,
    #         height=height,
    #         weight=weight,
    #         activity=activity,
    #         goal=goal,
    #         allergies=allergies  # Pass this to filter allergic foods
    #     )

    #     return jsonify(meal_plan)

# @routes.route('/meal-plan/regenerate', methods=['POST'])
# @token_required
# def regenerate_meal(current_user_id):
#     profile = db.user_inputs.find_one({'user_id': current_user_id})
#     if not profile:
#         return jsonify({'error': 'Profile not found'}), 404

#     try:
#         nutrition_targets = calculate_nutrition_targets(profile)
#         filtered_foods = filter_foods_for_user(profile)
#         if not filtered_foods:
#             return jsonify({'error': 'No foods available'}), 400

#         meal_plan = generate_complete_meal_plan(filtered_foods, nutrition_targets)

#         db.user_inputs.update_one(
#             {'user_id': current_user_id},
#             {'$set': {'last_meal_plan': meal_plan}}
#         )

#         return jsonify({'message': 'Meal plan regenerated', 'meal_plan': meal_plan}), 200

#     except Exception as e:
#         logging.error(f"Meal plan regeneration failed: {e}")
#         return jsonify({'error': 'Failed to regenerate meal plan'}), 500

# 📋 View Profile (Optional route)
@routes.route('/user/profile', methods=['GET'])
@jwt_required()
def get_user_profile():
    user_id = get_jwt_identity()

    # Find the user profile from the database
    profile = user_inputs.find_one({'user_id': user_id}, {'_id': 0})  # exclude MongoDB's _id field

    if not profile:
        return jsonify({'error': 'User profile not found'}), 404

    return jsonify({
        'message': 'Profile fetched successfully',
        'profile': profile
    }), 200



# 🔧 Error handlers
@routes.app_errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@routes.app_errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# @routes.route('/user/profile', methods=['POST'])
# @token_required
# def save_profile(current_user):
#     db = current_app.config['DB']
#     user_profiles = db['user_inputs']

#     data = request.get_json()
#     user_id = ObjectId(current_user['_id'])  # From token

#     profile_data = {
#         "user_id": user_id,
#         "gender": data.get("gender"),
#         "age": data.get("age"),
#         "weight": data.get("weight"),
#         "height": data.get("height"),
#         "goal": data.get("goal"),
#         "activity": data.get("activity")
#     }

#     user_profiles.update_one(
#         {"user_id": user_id},
#         {"$set": profile_data},
#         upsert=True
#     )

#     return jsonify({"message": "Profile saved"}), 200


# @routes.route('/test-login', methods=['POST'])
# def test_login():
#     # Simulate a login and return a valid JWT
#     access_token = create_access_token(identity="test_user_id")
#     return jsonify(access_token=access_token)