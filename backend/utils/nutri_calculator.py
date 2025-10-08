import json
import os


# --- Nutrition Calculators ---
def calculate_bmr(gender, weight, height, age):
    weight = float(weight)
    height = float(height)
    age = float(age)
    if gender.lower() == "male":
        return 88.362 + 13.397 * weight + 4.799 * height - 5.677 * age
    else:
        return 447.593 + 9.247 * weight + 3.098 * height - 4.330 * age

def calculate_tdee(bmr, activity_level):
    activity_factors = {"light": 1.2, "moderate": 1.55, "active": 1.9}
    return bmr * activity_factors.get(activity_level.lower(), 1.2)

def adjust_calories_for_goal(tdee, goal):
    if goal.lower() == "lose_weight":
        return tdee - 500
    elif goal.lower() == "gain_weight":
        return tdee + 500
    return tdee

def get_macro_targets(calories, goal):
    if goal.lower() == "lose_weight":
        carb_pct, protein_pct, fat_pct = 0.4, 0.3, 0.3
    elif goal.lower() == "gagain_weightin":
        carb_pct, protein_pct, fat_pct = 0.55, 0.2, 0.25
    else:
        carb_pct, protein_pct, fat_pct = 0.50, 0.20, 0.30

    return {
        "carbs_g": round((calories * carb_pct) / 4, 2),
        "protein_g": round((calories * protein_pct) / 4, 2),
        "fat_g": round((calories * fat_pct) / 9, 2)
    }

# --- Filters ---
def apply_diet_filter(food, diet_type):
    if diet_type == "vegetarian":
        non_veg_code_prefixes = ["M", "N", "O", "P", "Q", "R", "S"]
        code = food.get("code", "")
        return not (code and code[0].upper() in non_veg_code_prefixes)
    return True

# def apply_allergy_filter(food, allergy):
#     if allergy == "None":
#         return True
#     name = food["name"].lower()
#     if allergy == "Gluten":
#         return not any(w in name for w in ["wheat", "barley", "rye", "maida", "atta"])
#     elif allergy == "Dairy":
#         return food.get("lactose", 0) == 0
#     elif allergy == "Nuts":
#         return not any(n in name for n in ["almond", "peanut", "cashew", "walnut", "nut"])
#     return True
def apply_allergy_filter(food, allergy):
    if not allergy or allergy == "None":
        return True

    allergies = [a.strip().lower() for a in allergy.split(",")]
    name = food["name"].lower()

    if "gluten" in allergies and any(w in name for w in ["wheat", "barley", "rye", "maida", "atta"]):
        return False
    if "dairy" in allergies and food.get("lactose", 0) != 0:
        return False
    if "nuts" in allergies and any(n in name for n in ["almond", "peanut", "cashew", "walnut", "nut"]):
        return False
    return True


def apply_all_filters(food, user):
    return (
        apply_diet_filter(food, user["diet_type"]) and
        apply_allergy_filter(food, user["allergy"])
    )

# --- Dataset Loader ---
def load_food_data():
    try:
        base_dir = os.path.dirname(__file__)  # backend/utils
        ifct_path = os.path.join(base_dir, '..', 'data', 'IFCT2017_cleaned.json')
        ifct_path = os.path.abspath(ifct_path)  # convert to full path

        if not os.path.exists(ifct_path):
            raise FileNotFoundError(f"Dataset not found at {ifct_path}")

        with open(ifct_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except Exception as e:
        print(f"❌ Error loading IFCT2017 dataset: {e}")
        return []
    
# food_data = load_food_data()

# def get_food_filters():
#     # Placeholder for remaining_data (could be empty or based on other logic)
#     remaining_data = []
#     return food_data, remaining_data

# --- Public Methods ---
def calculate_nutrition_targets(user_data):
    bmr = calculate_bmr(
        user_data["gender"], 
        user_data["weight"], 
        user_data["height"], 
        user_data["age"]
    )
    tdee = calculate_tdee(bmr, user_data["activity"])
    calories = adjust_calories_for_goal(tdee, user_data["goal"])
    macros = get_macro_targets(calories, user_data["goal"])
    
    return {
        "bmr": round(bmr, 2),
        "tdee": round(tdee, 2),
        "calories": round(calories, 2),
        "daily_kcal": round(calories, 2),
        "daily_calories": round(calories, 2),
        "daily_protein": macros["protein_g"],
        "daily_fat": macros["fat_g"],
        "daily_carbs": macros["carbs_g"],
        "protein_g": macros["protein_g"],
        "fat_g": macros["fat_g"],
        "carbs_g": macros["carbs_g"]
    }


# def filter_foods_for_user(user_data):
#     food_data = load_food_data()
#     filtered_foods = []
#     seen_names = set()
#     for food in food_data:
#         if apply_all_filters(food, user_data) and food["name"] not in seen_names:
#             filtered_foods.append(food)
#             seen_names.add(food["name"])
#     return filtered_foods

def filter_foods_for_user(user_data):
    food_data = load_food_data()
    filtered_foods = []
    # for food in food_data:
    #     if apply_all_filters(food, user_data):
    #         filtered_foods.append(food)
    filtered_foods = [food for food in food_data if apply_all_filters(food, user_data)]
    remaining_data = [food for food in food_data if food not in filtered_foods]
    return filtered_foods, remaining_data



# --- Optional Testing Block ---
if __name__ == "__main__":
    user = {
        "age": 40,
        "gender": "male",
        "weight": 75,
        "height": 172,
        "activity": "low",
        "goal": "lose",
        "diet_type": "veg",
        "allergy": "None"
    }

    print("\n🔍 Calculating Doctor-Level Nutritional Targets...\n")
    targets = calculate_nutrition_targets(user)
    for key, val in targets.items():
        print(f"{key}: {val}")

    print("\n📊 Filtering Foods...\n")
    filtered_foods, remaining_data = filter_foods_for_user(user)
    if not filtered_foods:
        print("⚠️ No foods matched the filters.")
    else:
        print(f"✅ {len(filtered_foods)} food items matched.")
        print("Top 5 suggestions:")
        for food in filtered_foods[:]:
            print("•", food["name"])
