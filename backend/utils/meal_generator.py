
import pulp
import json
import random
from typing import List, Dict, Tuple, Set

def define_meal_templates() -> Dict[str, List[str]]:
    """
    Define valid food group codes for each meal type based on provided alphabet codes.
    """
    return {
        'breakfast': ['A', 'B', 'D', 'E', 'G', 'L', 'K', 'M'],
        'snacks': ['C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K'],
        'lunch': ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'M', 'N', 'O', 'P', 'Q', 'R', 'S'],
        'dinner': ['A', 'B', 'C', 'D', 'E', 'F', 'H', 'I', 'J', 'K', 'M', 'N', 'O', 'P', 'Q', 'R', 'S']
    }

def generate_complete_meal_plan(filtered_foods: List[Dict], nutrition_targets: Dict) -> Dict:
    """Main function to generate complete meal plan"""
    try:
        full_plan = generate_day_meal_plan(
            filtered_foods,
            nutrition_targets["daily_kcal"],
            nutrition_targets["daily_protein"],
            nutrition_targets["daily_fat"],
            nutrition_targets["daily_carbs"]
        )
        return full_plan  # or full_plan["meals"] if your planner wraps it
    except Exception as e:
        raise Exception(f"Failed to generate meal plan: {str(e)}")
# def generate_complete_meal_plan(filtered_foods: List[Dict], nutrition_targets: Dict) -> Dict:
#     """Main function to generate complete meal plan with nutrition summaries."""
#     try:
#         # Generate full optimized ingredient list (main + alternatives)
#         ingredient_list = generate_day_meal_plan(
#             filtered_foods,
#             nutrition_targets["daily_kcal"],
#             nutrition_targets["daily_protein"],
#             nutrition_targets["daily_fat"],
#             nutrition_targets["daily_carbs"]
#         )

#         # Helper to sum nutrition
#         def sum_nutrition(foods):
#             return {
#                 "kcal": sum(f.get("kcal", 0) for f in foods),
#                 "protein": sum(f.get("protein", 0) for f in foods),
#                 "fat": sum(f.get("fat", 0) for f in foods),
#                 "carbs": sum(f.get("carbs", 0) for f in foods),
#             }

#         # Build set of ingredient names (lowercased) for filtering
#         ingredient_names = {
#             food["name"].lower()
#             for meal in ingredient_list.values()
#             for food in meal.get("main", [])
#         }

#         # Calculate meal-level nutrition summary (only foods in ingredient_list)
#         meal_nutrition_summary = {}
#         for meal_type, meal_data in ingredient_list.items():
#             filtered_foods_main = [
#                 f for f in meal_data.get("main", [])
#                 if f["name"].lower() in ingredient_names
#             ]
#             meal_nutrition_summary[meal_type] = sum_nutrition(filtered_foods_main)

#         # Calculate daily nutrition summary (sum of all ingredient list main foods)
#         all_main_foods = [
#             f for meal_data in ingredient_list.values()
#             for f in meal_data.get("main", [])
#             if f["name"].lower() in ingredient_names
#         ]
#         daily_nutrition_summary = sum_nutrition(all_main_foods)

#         return {
#             "meal_plan": ingredient_list,  # this is your current meal plan
#             "ingredient_list": ingredient_list,  # same structure, kept for clarity
#             "nutrition_targets": nutrition_targets,
#             "meal_nutrition_summary": meal_nutrition_summary,
#             "daily_nutrition_summary": daily_nutrition_summary
#         }
#     except Exception as e:
#         raise Exception(f"Failed to generate meal plan: {str(e)}")


def kJ_to_kcal(kj: float) -> float:
    """
    Convert kilojoules to kilocalories.
    """
    return kj / 4.184

def compute_nutrition(food: Dict, quantity: float) -> Dict:
    """
    Compute nutrition and add basic preparation instructions for a given food and quantity.
    Args:
        food: Food dictionary with nutritional data (enerc, protcnt, fatce, choavldf, fibtg).
        quantity: Quantity in grams.
    Returns:
        Dictionary with food name, quantity, nutrition, and preparation instructions.
    """
    factor = quantity / 100.0
    base_nutrition = {
        "name": food["name"],
        "quantity_g": round(quantity, 1),
        "kcal": round(kJ_to_kcal(food.get("enerc", 0)) * factor, 2),
        "protein": round(food.get("protcnt", 0) * factor, 2),
        "fat": round(food.get("fatce", 0) * factor, 2),
        "carbs": round(food.get("choavldf", 0) * factor, 2),
        "fiber": round(food.get("fibtg", 0) * factor, 2)
    }
    # Basic preparation instructions based on food group (Indian context)
    code = food.get('code', '')[0].upper()
    if code in ['A', 'B']:  # Cereals, Pulses
        base_nutrition["prep"] = f"Cook {quantity}g of {food['name']} with water or steam for 15-20 minutes. Add spices like turmeric and salt to taste."
    elif code == 'C':  # Vegetables
        base_nutrition["prep"] = f"Sauté {quantity}g of {food['name']} with 1 tsp oil, garlic, and spices for 10 minutes."
    elif code == 'D':  # Milk/Dairy
        base_nutrition["prep"] = f"Heat {quantity}g of {food['name']} and add to tea, coffee, or use as a base for curd."
    elif code in ['E', 'F']:  # Fruits, Nuts
        base_nutrition["prep"] = f"Consume {quantity}g of {food['name']} raw as a snack or dessert."
    elif code in ['G', 'H', 'I', 'J', 'K', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T']:  # Other groups
        base_nutrition["prep"] = f"Prepare {quantity}g of {food['name']} by boiling or frying with spices as preferred."
    else:
        base_nutrition["prep"] = f"Use {quantity}g of {food['name']} in a suitable dish with spices."
    return base_nutrition

def optimize_meal(
    foods: List[Dict],
    meal_type: str,
    target_kcal: float,
    target_protein: float,
    target_fat: float,
    target_carbs: float,
    used_foods: Set[str]
) -> Tuple[List[Dict], List[List[Dict]]]:
    """
    Optimize one main meal and up to 2 alternative meals using PuLP, selecting 5–6 foods.
    Args:
        foods: List of filtered food dictionaries (from IFCT 2017).
        meal_type: Breakfast, Lunch, Snacks, or Dinner.
        target_kcal, target_protein, target_fat, target_carbs: Nutritional targets.
        used_foods: Set of food names already used to avoid repetition.
    Returns:
        Main meal (list of food dicts), List of alternative meals (list of lists of food dicts).
    """
    meal_codes = define_meal_templates()[meal_type]
    valid_foods = [f for f in foods if f.get('code', '')[0].upper() in meal_codes and f['name'] not in used_foods]
    
    # Shuffle foods to promote variety
    random.shuffle(valid_foods)
    
    if len(valid_foods) < 5:
        print(f"Warning: Insufficient valid foods for {meal_type} (only {len(valid_foods)} available)")
        return ([], [])

    # Initialize PuLP problem
    prob = pulp.LpProblem(f"{meal_type}_Optimization", pulp.LpMinimize)
    
    # Decision variables: grams of each food (20g–150g to accommodate more foods)
    food_vars = pulp.LpVariable.dicts(
        "Food", range(len(valid_foods)), lowBound=0, upBound=150, cat='Continuous'
    )
    
    # Binary variables: whether a food is selected
    food_selected = pulp.LpVariable.dicts(
        "Selected", range(len(valid_foods)), cat='Binary'
    )

    # Auxiliary variables for absolute deviations
    kcal_pos_dev = pulp.LpVariable("kcal_pos_dev", lowBound=0, cat='Continuous')
    kcal_neg_dev = pulp.LpVariable("kcal_neg_dev", lowBound=0, cat='Continuous')
    protein_pos_dev = pulp.LpVariable("protein_pos_dev", lowBound=0, cat='Continuous')
    protein_neg_dev = pulp.LpVariable("protein_neg_dev", lowBound=0, cat='Continuous')
    fat_pos_dev = pulp.LpVariable("fat_pos_dev", lowBound=0, cat='Continuous')
    fat_neg_dev = pulp.LpVariable("fat_neg_dev", lowBound=0, cat='Continuous')
    carbs_pos_dev = pulp.LpVariable("carbs_pos_dev", lowBound=0, cat='Continuous')
    carbs_neg_dev = pulp.LpVariable("carbs_neg_dev", lowBound=0, cat='Continuous')

    # Objective: Minimize sum of deviations
    prob += kcal_pos_dev + kcal_neg_dev + protein_pos_dev + protein_neg_dev + \
            fat_pos_dev + fat_neg_dev + carbs_pos_dev + carbs_neg_dev

    # Constraints for deviations
    prob += pulp.lpSum(food_vars[i] * kJ_to_kcal(valid_foods[i].get('enerc', 0)) / 100 for i in range(len(valid_foods))) - target_kcal == kcal_pos_dev - kcal_neg_dev
    prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('protcnt', 0) / 100 for i in range(len(valid_foods))) - target_protein == protein_pos_dev - protein_neg_dev
    prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('fatce', 0) / 100 for i in range(len(valid_foods))) - target_fat == fat_pos_dev - fat_neg_dev
    prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('choavldf', 0) / 100 for i in range(len(valid_foods))) - target_carbs == carbs_pos_dev - carbs_neg_dev

    # Constraints
    # 1. Select 5–6 foods
    min_foods = 5
    max_foods = 6
    prob += pulp.lpSum(food_selected[i] for i in range(len(valid_foods))) >= min_foods
    prob += pulp.lpSum(food_selected[i] for i in range(len(valid_foods))) <= max_foods

    # 2. Ensure variety: at most one food per group
    food_groups = set(f.get('code', '')[0].upper() for f in valid_foods)
    for code in food_groups:
        prob += pulp.lpSum(food_selected[i] for i in range(len(valid_foods)) if valid_foods[i].get('code', '')[0].upper() == code) <= 1

    # 3. Link food selection to quantity (if selected, quantity 20g–150g)
    for i in range(len(valid_foods)):
        prob += food_vars[i] >= 20 * food_selected[i]
        prob += food_vars[i] <= 150 * food_selected[i]

    # 4. Nutritional constraints (within ±20% to accommodate more foods)
    tolerance = 0.20
    prob += pulp.lpSum(food_vars[i] * kJ_to_kcal(valid_foods[i].get('enerc', 0)) / 100 for i in range(len(valid_foods))) >= target_kcal * (1 - tolerance)
    prob += pulp.lpSum(food_vars[i] * kJ_to_kcal(valid_foods[i].get('enerc', 0)) / 100 for i in range(len(valid_foods))) <= target_kcal * (1 + tolerance)
    prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('protcnt', 0) / 100 for i in range(len(valid_foods))) >= target_protein * (1 - tolerance)
    prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('protcnt', 0) / 100 for i in range(len(valid_foods))) <= target_protein * (1 + tolerance)
    prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('fatce', 0) / 100 for i in range(len(valid_foods))) >= target_fat * (1 - tolerance)
    prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('fatce', 0) / 100 for i in range(len(valid_foods))) <= target_fat * (1 + tolerance)
    prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('choavldf', 0) / 100 for i in range(len(valid_foods))) >= target_carbs * (1 - tolerance)
    prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('choavldf', 0) / 100 for i in range(len(valid_foods))) <= target_carbs * (1 + tolerance)

    # Solve the problem
    prob.solve(pulp.PULP_CBC_CMD(msg=False))

    if pulp.LpStatus[prob.status] != 'Optimal':
        print(f"Warning: No optimal solution found for {meal_type}. Trying broader selection.")
        # Fallback: Relax constraints and retry
        prob = pulp.LpProblem(f"{meal_type}_Fallback", pulp.LpMinimize)
        food_vars = pulp.LpVariable.dicts("Food", range(len(valid_foods)), lowBound=0, upBound=150, cat='Continuous')
        food_selected = pulp.LpVariable.dicts("Selected", range(len(valid_foods)), cat='Binary')
        kcal_pos_dev = pulp.LpVariable("kcal_pos_dev", lowBound=0, cat='Continuous')
        kcal_neg_dev = pulp.LpVariable("kcal_neg_dev", lowBound=0, cat='Continuous')
        protein_pos_dev = pulp.LpVariable("protein_pos_dev", lowBound=0, cat='Continuous')
        protein_neg_dev = pulp.LpVariable("protein_neg_dev", lowBound=0, cat='Continuous')
        fat_pos_dev = pulp.LpVariable("fat_pos_dev", lowBound=0, cat='Continuous')
        fat_neg_dev = pulp.LpVariable("fat_neg_dev", lowBound=0, cat='Continuous')
        carbs_pos_dev = pulp.LpVariable("carbs_pos_dev", lowBound=0, cat='Continuous')
        carbs_neg_dev = pulp.LpVariable("carbs_neg_dev", lowBound=0, cat='Continuous')
        prob += kcal_pos_dev + kcal_neg_dev + protein_pos_dev + protein_neg_dev + \
                fat_pos_dev + fat_neg_dev + carbs_pos_dev + carbs_neg_dev
        prob += pulp.lpSum(food_vars[i] * kJ_to_kcal(valid_foods[i].get('enerc', 0)) / 100 for i in range(len(valid_foods))) - target_kcal == kcal_pos_dev - kcal_neg_dev
        prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('protcnt', 0) / 100 for i in range(len(valid_foods))) - target_protein == protein_pos_dev - protein_neg_dev
        prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('fatce', 0) / 100 for i in range(len(valid_foods))) - target_fat == fat_pos_dev - fat_neg_dev
        prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('choavldf', 0) / 100 for i in range(len(valid_foods))) - target_carbs == carbs_pos_dev - carbs_neg_dev
        prob += pulp.lpSum(food_selected[i] for i in range(len(valid_foods))) >= min_foods
        prob += pulp.lpSum(food_selected[i] for i in range(len(valid_foods))) <= max_foods
        for i in range(len(valid_foods)):
            prob += food_vars[i] >= 20 * food_selected[i]
            prob += food_vars[i] <= 150 * food_selected[i]
        prob += pulp.lpSum(food_vars[i] * kJ_to_kcal(valid_foods[i].get('enerc', 0)) / 100 for i in range(len(valid_foods))) >= target_kcal * (1 - tolerance)
        prob += pulp.lpSum(food_vars[i] * kJ_to_kcal(valid_foods[i].get('enerc', 0)) / 100 for i in range(len(valid_foods))) <= target_kcal * (1 + tolerance)
        prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('protcnt', 0) / 100 for i in range(len(valid_foods))) >= target_protein * (1 - tolerance)
        prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('protcnt', 0) / 100 for i in range(len(valid_foods))) <= target_protein * (1 + tolerance)
        prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('fatce', 0) / 100 for i in range(len(valid_foods))) >= target_fat * (1 - tolerance)
        prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('fatce', 0) / 100 for i in range(len(valid_foods))) <= target_fat * (1 + tolerance)
        prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('choavldf', 0) / 100 for i in range(len(valid_foods))) >= target_carbs * (1 - tolerance)
        prob += pulp.lpSum(food_vars[i] * valid_foods[i].get('choavldf', 0) / 100 for i in range(len(valid_foods))) <= target_carbs * (1 + tolerance)
        prob.solve(pulp.PULP_CBC_CMD(msg=False))
        if pulp.LpStatus[prob.status] != 'Optimal':
            print(f"Warning: Fallback failed for {meal_type}")
            return ([], [])

    # Extract main meal
    main_meal = []
    selected_foods = set()
    for i in range(len(valid_foods)):
        if food_vars[i].varValue > 0:
            qty = food_vars[i].varValue
            nutri = compute_nutrition(valid_foods[i], qty)
            main_meal.append(nutri)
            selected_foods.add(valid_foods[i]['name'])

    # Generate 2 alternative meals
    alternatives = []
    for alt in range(2):
        temp_used_foods = used_foods | selected_foods
        temp_valid_foods = [f for f in foods if f.get('code', '')[0].upper() in meal_codes and f['name'] not in temp_used_foods]
        random.shuffle(temp_valid_foods)
        
        if len(temp_valid_foods) < min_foods:
            print(f"Warning: Insufficient foods for alternative {alt+1} of {meal_type}")
            continue

        alt_prob = pulp.LpProblem(f"{meal_type}_Alt_{alt+1}", pulp.LpMinimize)
        alt_food_vars = pulp.LpVariable.dicts("Food", range(len(temp_valid_foods)), lowBound=0, upBound=150, cat='Continuous')
        alt_food_selected = pulp.LpVariable.dicts("Selected", range(len(temp_valid_foods)), cat='Binary')
        alt_kcal_pos_dev = pulp.LpVariable(f"alt_{alt}_kcal_pos_dev", lowBound=0, cat='Continuous')
        alt_kcal_neg_dev = pulp.LpVariable(f"alt_{alt}_kcal_neg_dev", lowBound=0, cat='Continuous')
        alt_protein_pos_dev = pulp.LpVariable(f"alt_{alt}_protein_pos_dev", lowBound=0, cat='Continuous')
        alt_protein_neg_dev = pulp.LpVariable(f"alt_{alt}_protein_neg_dev", lowBound=0, cat='Continuous')
        alt_fat_pos_dev = pulp.LpVariable(f"alt_{alt}_fat_pos_dev", lowBound=0, cat='Continuous')
        alt_fat_neg_dev = pulp.LpVariable(f"alt_{alt}_fat_neg_dev", lowBound=0, cat='Continuous')
        alt_carbs_pos_dev = pulp.LpVariable(f"alt_{alt}_carbs_pos_dev", lowBound=0, cat='Continuous')
        alt_carbs_neg_dev = pulp.LpVariable(f"alt_{alt}_carbs_neg_dev", lowBound=0, cat='Continuous')

        alt_prob += alt_kcal_pos_dev + alt_kcal_neg_dev + alt_protein_pos_dev + alt_protein_neg_dev + \
                    alt_fat_pos_dev + alt_fat_neg_dev + alt_carbs_pos_dev + alt_carbs_neg_dev

        alt_prob += pulp.lpSum(alt_food_vars[i] * kJ_to_kcal(temp_valid_foods[i].get('enerc', 0)) / 100 for i in range(len(temp_valid_foods))) - target_kcal == alt_kcal_pos_dev - alt_kcal_neg_dev
        alt_prob += pulp.lpSum(alt_food_vars[i] * temp_valid_foods[i].get('protcnt', 0) / 100 for i in range(len(temp_valid_foods))) - target_protein == alt_protein_pos_dev - alt_protein_neg_dev
        alt_prob += pulp.lpSum(alt_food_vars[i] * temp_valid_foods[i].get('fatce', 0) / 100 for i in range(len(temp_valid_foods))) - target_fat == alt_fat_pos_dev - alt_fat_neg_dev
        alt_prob += pulp.lpSum(alt_food_vars[i] * temp_valid_foods[i].get('choavldf', 0) / 100 for i in range(len(temp_valid_foods))) - target_carbs == alt_carbs_pos_dev - alt_carbs_neg_dev
        
        alt_prob += pulp.lpSum(alt_food_selected[i] for i in range(len(temp_valid_foods))) >= min_foods
        alt_prob += pulp.lpSum(alt_food_selected[i] for i in range(len(temp_valid_foods))) <= max_foods
        
        for code in food_groups:
            alt_prob += pulp.lpSum(alt_food_selected[i] for i in range(len(temp_valid_foods)) if temp_valid_foods[i].get('code', '')[0].upper() == code) <= 1
        
        for i in range(len(temp_valid_foods)):
            alt_prob += alt_food_vars[i] >= 20 * alt_food_selected[i]
            alt_prob += alt_food_vars[i] <= 150 * alt_food_selected[i]
        
        alt_prob += pulp.lpSum(alt_food_vars[i] * kJ_to_kcal(temp_valid_foods[i].get('enerc', 0)) / 100 for i in range(len(temp_valid_foods))) >= target_kcal * (1 - tolerance)
        alt_prob += pulp.lpSum(alt_food_vars[i] * kJ_to_kcal(temp_valid_foods[i].get('enerc', 0)) / 100 for i in range(len(temp_valid_foods))) <= target_kcal * (1 + tolerance)
        alt_prob += pulp.lpSum(alt_food_vars[i] * temp_valid_foods[i].get('protcnt', 0) / 100 for i in range(len(temp_valid_foods))) >= target_protein * (1 - tolerance)
        alt_prob += pulp.lpSum(alt_food_vars[i] * temp_valid_foods[i].get('protcnt', 0) / 100 for i in range(len(temp_valid_foods))) <= target_protein * (1 + tolerance)
        alt_prob += pulp.lpSum(alt_food_vars[i] * temp_valid_foods[i].get('fatce', 0) / 100 for i in range(len(temp_valid_foods))) >= target_fat * (1 - tolerance)
        alt_prob += pulp.lpSum(alt_food_vars[i] * temp_valid_foods[i].get('fatce', 0) / 100 for i in range(len(temp_valid_foods))) <= target_fat * (1 + tolerance)
        alt_prob += pulp.lpSum(alt_food_vars[i] * temp_valid_foods[i].get('choavldf', 0) / 100 for i in range(len(temp_valid_foods))) >= target_carbs * (1 - tolerance)
        alt_prob += pulp.lpSum(alt_food_vars[i] * temp_valid_foods[i].get('choavldf', 0) / 100 for i in range(len(temp_valid_foods))) <= target_carbs * (1 + tolerance)
        
        alt_prob.solve(pulp.PULP_CBC_CMD(msg=False))
        
        if pulp.LpStatus[alt_prob.status] == 'Optimal':
            alt_meal = []
            for i in range(len(temp_valid_foods)):
                if alt_food_vars[i].varValue > 0:
                    qty = alt_food_vars[i].varValue
                    nutri = compute_nutrition(temp_valid_foods[i], qty)
                    alt_meal.append(nutri)
                    selected_foods.add(temp_valid_foods[i]['name'])
            alternatives.append(alt_meal)

    print(f"Selected foods for {meal_type}: {[food['name'] for food in main_meal]}")
    print(f"Alternatives for {meal_type}: {[[food['name'] for food in alt] for alt in alternatives]}")
    return main_meal, alternatives

def generate_day_meal_plan(
    foods: List[Dict],
    daily_kcal: float,
    daily_protein: float,
    daily_fat: float,
    daily_carbs: float
) -> Dict:
    """
    Generate a full day's meal plan (Breakfast, Lunch, Snacks, Dinner).
    Args:
        foods: List of filtered food dictionaries (from IFCT 2017).
        daily_kcal, daily_protein, daily_fat, daily_carbs: Daily nutritional targets.
    Returns:
        Dictionary with meal plans in the format {meal: {"main": [], "alternatives": [[]]}}.
    """
    split = {
        "breakfast": 0.25,
        "lunch": 0.35,
        "snacks": 0.10,
        "dinner": 0.30
    }

    meal_plan = {}
    used_foods = set()

    # Debug: Print available food codes
    codes = {}
    for food in foods:
        code = food.get('code', '')[0].upper() if food.get('code') else 'Unknown'
        codes[code] = codes.get(code, 0) + 1
    print(f"Available Food Codes: {codes}")

    for meal_type, ratio in split.items():
        try:
            main_meal, alternatives = optimize_meal(
                foods=foods,
                meal_type=meal_type,
                target_kcal=daily_kcal * ratio,
                target_protein=daily_protein * ratio,
                target_fat=daily_fat * ratio,
                target_carbs=daily_carbs * ratio,
                used_foods=used_foods
            )
            meal_plan[meal_type] = {
                "main": main_meal,
                "alternatives": alternatives
            }
            for food in main_meal:
                used_foods.add(food["name"])
            for alt in alternatives:
                for food in alt:
                    used_foods.add(food["name"])
        except Exception as e:
            print(f"Warning: Could not generate {meal_type} - {e}")
            meal_plan[meal_type] = {
                "main": [],
                "alternatives": []
            }

    return meal_plan

def load_recipes(recipe_file):
    with open(recipe_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def find_matching_recipes(ingredient_list, recipes, remaining_data, top_n):
    """
    Find recipes with the most matching ingredients from the provided list.
    Args:
        ingredient_list: List of food names from the meal plan.
        recipes: List of recipe dictionaries from indian_recipes_cleaned_fixed.json.
        remaining_data: List of food dictionaries to exclude (from remaining_foods).
        top_n: Number of top matching recipes to return (default: 3).
    Returns:
        List of up to top_n recipe dictionaries, sorted by number of matching ingredients.
    """
    # top_n=1
    ingredient_set = set(i.lower().strip() for i in ingredient_list)
    bad_set = set(i.get('name', '').lower().strip() for i in remaining_data if i.get('name'))
    matched = []

    for recipe in recipes:
        recipe_ings = set(i.lower().strip() for i in recipe['ingredients'])
        # Skip if any bad ingredient is present
        if recipe_ings & bad_set:
            continue
        # Count matching ingredients
        common = ingredient_set & recipe_ings
        match_count = len(common)
        if match_count > 0:  # Only include recipes with at least one match
            matched.append((recipe, match_count))

    # Sort by match count (descending) and select top_n
    matched.sort(key=lambda x: x[1], reverse=True)
    return [recipe for recipe, _ in matched[:top_n]]

def find_matching_recipes_for_mealplan(meal_plan, recipes, remaining_data):
    # recipe_plan = {}
    # for meal_type, meal_data in meal_plan.items():
    #     recipe_plan[meal_type] = {
    #         "main": find_matching_recipes(
    #             [item['name'] for item in meal_data["main"]],
    #             recipes,
    #             remaining_data
    #         ),
    #         "alternatives": [
    #             find_matching_recipes(
    #                 [item['name'] for item in alt],
    #                 recipes,
    #                 remaining_data
    #             ) for alt in meal_data["alternatives"]
    #         ]
    #     }
    # return recipe_plan

    """
    meal_plan: dict in format {meal_type: {"main": [...], "alternatives": [[...], [...]]}}
    recipes: list of recipe dicts
    remaining_data: list of excluded food dicts
    """
    recipe_plan = {}

    for meal_type, data in meal_plan.items():
        # Main recipe
        main_ingredients = [item["name"] for item in data["main"]]
        main_recipe = find_matching_recipes(main_ingredients, recipes, remaining_data, top_n=1)
        
        # Alternatives
        alt_recipes = []
        for alt_list in data["alternatives"]:
            alt_ingredients = [item["name"] for item in alt_list]
            recipe = find_matching_recipes(alt_ingredients, recipes, remaining_data, top_n=1)
            alt_recipes.append(recipe)

        recipe_plan[meal_type] = {
            "main": main_recipe,
            "alternatives": alt_recipes
        }

    return recipe_plan

