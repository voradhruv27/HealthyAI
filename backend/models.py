# from werkzeug.security import generate_password_hash, check_password_hash
# from datetime import datetime
# from bson.objectid import ObjectId
# import json
# from app import user_collection, profile_collection

# class User:
#     @staticmethod
#     def create_user(email, password):
#         """Create a new user with hashed password"""
#         password_hash = generate_password_hash(password)
#         user_data = {
#             "email": email,
#             "password_hash": password_hash,
#             "created_at": datetime.utcnow()
#         }
#         try:
#             result = user_collection.insert_one(user_data)
#             return str(result.inserted_id)
#         except Exception as e:
#             raise Exception(f"Error creating user: {str(e)}")

#     @staticmethod
#     def find_by_email(email):
#         """Find user by email"""
#         try:
#             user = user_collection.find_one({"email": email})
#             return user
#         except Exception as e:
#             raise Exception(f"Error finding user: {str(e)}")

#     @staticmethod
#     def verify_password(stored_password_hash, provided_password):
#         """Verify password against hash"""
#         return check_password_hash(stored_password_hash, provided_password)


# class UserProfile:
#     @staticmethod
#     def create_or_update_profile(user_id, profile_data):
#         """Create or update user profile"""
#         try:
#             existing = profile_collection.find_one({"user_id": user_id})
#             update_data = {}

#             for key, value in profile_data.items():
#                 if key in ['nutrition_targets', 'last_meal_plan'] and isinstance(value, dict):
#                     update_data[key] = json.dumps(value)
#                 else:
#                     update_data[key] = value
#             update_data['updated_at'] = datetime.utcnow()

#             if existing:
#                 profile_collection.update_one({"user_id": user_id}, {"$set": update_data})
#             else:
#                 update_data["user_id"] = user_id
#                 profile_collection.insert_one(update_data)
#             return True
#         except Exception as e:
#             raise Exception(f"Error updating profile: {str(e)}")

#     @staticmethod
#     def get_profile(user_id):
#         """Get user profile by user_id"""
#         try:
#             profile = profile_collection.find_one({"user_id": user_id})
#             if profile:
#                 profile['id'] = str(profile['_id'])
#                 del profile['_id']
#                 # Convert JSON back to dict
#                 if 'nutrition_targets' in profile:
#                     profile['nutrition_targets'] = json.loads(profile['nutrition_targets'])
#                 if 'last_meal_plan' in profile:
#                     profile['last_meal_plan'] = json.loads(profile['last_meal_plan'])
#                 return profile
#             return None
#         except Exception as e:
#             raise Exception(f"Error getting profile: {str(e)}")


from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from bson.objectid import ObjectId
import json
from app import user_collection, profile_collection

class User:
    @staticmethod
    def create_user(email, password):
        """Create a new user with hashed password"""
        password_hash = generate_password_hash(password)
        user_data = {
            "email": email,
            "password_hash": password_hash,
            "created_at": datetime.utcnow()
        }
        try:
            result = user_collection.insert_one(user_data)
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Error creating user: {str(e)}")

    @staticmethod
    def find_by_email(email):
        """Find user by email"""
        try:
            return user_collection.find_one({"email": email})
        except Exception as e:
            raise Exception(f"Error finding user: {str(e)}")

    @staticmethod
    def verify_password(stored_password_hash, provided_password):
        """Verify password against hash"""
        return check_password_hash(stored_password_hash, provided_password)


class UserProfile:
    @staticmethod
    def create_or_update_profile(user_id, profile_data):
        """Create or update user profile"""
        try:
            update_data = {
                key: json.dumps(value) if key in ['nutrition_targets', 'last_meal_plan'] and isinstance(value, dict)
                else value
                for key, value in profile_data.items()
            }
            update_data['updated_at'] = datetime.utcnow()

            existing = profile_collection.find_one({"user_id": user_id})
            if existing:
                profile_collection.update_one({"user_id": user_id}, {"$set": update_data})
            else:
                update_data["user_id"] = user_id
                profile_collection.insert_one(update_data)
            return True
        except Exception as e:
            raise Exception(f"Error updating profile: {str(e)}")

    @staticmethod
    def get_profile(user_id):
        """Get user profile by user_id"""
        try:
            profile = profile_collection.find_one({"user_id": user_id})
            if profile:
                profile['id'] = str(profile.pop('_id'))
                if 'nutrition_targets' in profile:
                    profile['nutrition_targets'] = json.loads(profile['nutrition_targets'])
                if 'last_meal_plan' in profile:
                    profile['last_meal_plan'] = json.loads(profile['last_meal_plan'])
                return profile
            return None
        except Exception as e:
            raise Exception(f"Error getting profile: {str(e)}")
