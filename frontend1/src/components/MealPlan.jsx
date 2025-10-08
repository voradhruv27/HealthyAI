import React, { useState } from "react";
import { Clock, ChefHat, Info, Utensils } from "lucide-react";

function MealPlan({ mealPlan }) {
  const [selectedMeal, setSelectedMeal] = useState("breakfast");
  const [selectedVariant, setSelectedVariant] = useState("main");


  if (!mealPlan) {
    return (
      <div className="text-center py-5">
        <Utensils size={64} className="text-muted mb-3" />
        <h4>No meal plan available</h4>
        <p className="text-muted">
          Generate your profile to get a personalized meal plan.
        </p>
      </div>
    );
  }

  const mealTypes = ["breakfast", "lunch", "snacks", "dinner"];
  const currentMealData = mealPlan[selectedMeal];


  const calculateTotalNutrition = (foods) => {
    return foods.reduce(
      (total, food) => ({
        kcal: total.kcal + (food.kcal || 0),
        protein: total.protein + (food.protein || 0),
        fat: total.fat + (food.fat || 0),
        carbs: total.carbs + (food.carbs || 0),
      }),
      { kcal: 0, protein: 0, fat: 0, carbs: 0 }
    );
  };

  const renderFoodItem = (food, index) => (
    <div key={index} className="card mb-2">
      <div className="card-body p-3">
        <div className="row align-items-center">
          <div className="col-md-6">
            <h6 className="mb-1">{food.name}</h6>
            <small className="text-muted">
              <strong>{food.quantity}g</strong>
            </small>
          </div>
          <div className="col-md-6">
            <div className="row text-center">
              <div className="col-3">
                <small className="text-muted d-block">Kcal</small>
                <strong>{Math.round(food.kcal || 0)}</strong>
              </div>
              <div className="col-3">
                <small className="text-muted d-block">Protein</small>
                <strong>{Math.round(food.protein || 0)}g</strong>
              </div>
              <div className="col-3">
                <small className="text-muted d-block">Fat</small>
                <strong>{Math.round(food.fat || 0)}g</strong>
              </div>
              <div className="col-3">
                <small className="text-muted d-block">Carbs</small>
                <strong>{Math.round(food.carbs || 0)}g</strong>
              </div>
            </div>
          </div>
        </div>

        {food.instructions && (
          <div className="mt-2">
            <small className="text-muted">
              <ChefHat size={12} className="me-1" />
              {food.instructions}
            </small>
          </div>
        )}
      </div>
    </div>
  );

  const renderNutritionSummary = (foods) => {
    const totals = calculateTotalNutrition(foods);

    return (
      <div className="bg-light rounded p-3 mb-3">
        <h6 className="mb-2">
          <BarChart3 size={16} className="me-2" />
          Nutrition Summary
        </h6>
        <div className="row text-center">
          <div className="col-3">
            <div className="bg-primary bg-opacity-10 rounded p-2">
              <strong className="text-primary d-block">
                {Math.round(totals.kcal)}
              </strong>
              <small className="text-muted">Calories</small>
            </div>
          </div>
          <div className="col-3">
            <div className="bg-success bg-opacity-10 rounded p-2">
              <strong className="text-success d-block">
                {Math.round(totals.protein)}g
              </strong>
              <small className="text-muted">Protein</small>
            </div>
          </div>
          <div className="col-3">
            <div className="bg-warning bg-opacity-10 rounded p-2">
              <strong className="text-warning d-block">
                {Math.round(totals.fat)}g
              </strong>
              <small className="text-muted">Fat</small>
            </div>
          </div>
          <div className="col-3">
            <div className="bg-info bg-opacity-10 rounded p-2">
              <strong className="text-info d-block">
                {Math.round(totals.carbs)}g
              </strong>
              <small className="text-muted">Carbs</small>
            </div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="row">
      <div className="col-lg-10 mx-auto">
        {/* Meal Type Selector */}
        <div className="card mb-4">
          <div className="card-header">
            <h5 className="card-title mb-0">
              <Utensils size={20} className="me-2" />
              Your Personalized Meal Plan
            </h5>
          </div>
          <div className="card-body p-0">
            <nav className="nav nav-pills nav-fill">
              {mealTypes.map((meal) => (
                <button
                  key={meal}
                  className={`nav-link ${
                    selectedMeal === meal ? "active" : ""
                  }`}
                  onClick={() => {
                    setSelectedMeal(meal);
                    setSelectedVariant("main");
                  }}
                >
                  {meal.charAt(0).toUpperCase() + meal.slice(1)}
                </button>
              ))}
            </nav>
          </div>
        </div>

        {/* Meal Content */}
        {currentMealData && (
          <div className="card">
            <div className="card-header d-flex justify-content-between align-items-center">
              <h6 className="mb-0">
                {selectedMeal.charAt(0).toUpperCase() + selectedMeal.slice(1)}{" "}
                Options
              </h6>

              {/* Variant Selector */}
              <div className="btn-group btn-group-sm" role="group">
                <input
                  type="radio"
                  className="btn-check"
                  name="variant"
                  id="main"
                  checked={selectedVariant === "main"}
                  onChange={() => setSelectedVariant("main")}
                />
                <label className="btn btn-outline-primary" htmlFor="main">
                  Main
                </label>

                {currentMealData.alternatives &&
                  currentMealData.alternatives.length > 0 && (
                    <>
                      {currentMealData.alternatives.map((_, index) => (
                        <React.Fragment key={index}>
                          <input
                            type="radio"
                            className="btn-check"
                            name="variant"
                            id={`alt-${index}`}
                            checked={selectedVariant === `alt-${index}`}
                            onChange={() => setSelectedVariant(`alt-${index}`)}
                          />
                          <label
                            className="btn btn-outline-primary"
                            htmlFor={`alt-${index}`}
                          >
                            Alt {index + 1}
                          </label>
                        </React.Fragment>
                      ))}
                    </>
                  )}
              </div>
            </div>

            <div className="card-body">
              {(() => {
                let foods = [];
                if (selectedVariant === "main") {
                  foods = currentMealData.main || [];
                } else {
                  const altIndex = parseInt(selectedVariant.split("-")[1]);
                  foods = currentMealData.alternatives?.[altIndex] || [];
                }

                if (foods.length === 0) {
                  return (
                    <div className="text-center py-4">
                      <Info size={48} className="text-muted mb-3" />
                      <p className="text-muted">
                        No foods available for this option.
                      </p>
                    </div>
                  );
                }

                return (
                  <>
                    {renderNutritionSummary(foods)}

                    <div className="row">
                      <div className="col-12 capitalize">
                        <h6 className="mb-3">
                          <ChefHat size={16} className="me-2" />
                          Food Items ({foods.length})
                        </h6>
                        {foods.map((food, index) => renderFoodItem(food, index))}
                      </div>
                    </div>

                    {/* Cooking Instructions */}
                    <div className="mt-4 p-3 bg-light rounded">
                      <h6 className="mb-2">
                        <Clock size={16} className="me-2" />
                        General Cooking Tips
                      </h6>
                      <ul className="mb-0 small text-muted">
                        <li>
                          Measure ingredients accurately for best nutritional
                          results
                        </li>
                        <li>
                          Use minimal oil for cooking (already accounted in
                          calculations)
                        </li>
                        <li>
                          Steam or grill vegetables to retain maximum nutrients
                        </li>
                        <li>Drink plenty of water throughout the day</li>
                        {selectedMeal === "breakfast" && (
                          <li>Have breakfast within 2 hours of waking up</li>
                        )}
                        {selectedMeal === "dinner" && (
                          <li>
                            Try to have dinner at least 2-3 hours before bedtime
                          </li>
                        )}
                      </ul>
                    </div>
                  </>
                );
              })()}
            </div>
          </div>
        )}

        {/* Daily Summary */}
        <div className="card mt-4">
          <div className="card-header">
            <h6 className="mb-0">Daily Nutrition Summary</h6>
          </div>
          <div className="card-body">
            {(() => {
              const dailyTotals = { kcal: 0, protein: 0, fat: 0, carbs: 0 };

              mealTypes.forEach((meal) => {
                if (mealPlan[meal]?.main) {
                  const mealTotals = calculateTotalNutrition(
                    mealPlan[meal].main
                  );
                  dailyTotals.kcal += mealTotals.kcal;
                  dailyTotals.protein += mealTotals.protein;
                  dailyTotals.fat += mealTotals.fat;
                  dailyTotals.carbs += mealTotals.carbs;
                }
              });

              return (
                <div className="row text-center">
                  <div className="col-md-3">
                    <div className="bg-primary bg-opacity-10 rounded p-3">
                      <h4 className="text-primary mb-1">
                        {Math.round(dailyTotals.kcal)}
                      </h4>
                      <small className="text-muted">Total Calories</small>
                    </div>
                  </div>
                  <div className="col-md-3">
                    <div className="bg-success bg-opacity-10 rounded p-3">
                      <h4 className="text-success mb-1">
                        {Math.round(dailyTotals.protein)}g
                      </h4>
                      <small className="text-muted">Total Protein</small>
                    </div>
                  </div>
                  <div className="col-md-3">
                    <div className="bg-warning bg-opacity-10 rounded p-3">
                      <h4 className="text-warning mb-1">
                        {Math.round(dailyTotals.fat)}g
                      </h4>
                      <small className="text-muted">Total Fat</small>
                    </div>
                  </div>
                  <div className="col-md-3">
                    <div className="bg-info bg-opacity-10 rounded p-3">
                      <h4 className="text-info mb-1">
                        {Math.round(dailyTotals.carbs)}g
                      </h4>
                      <small className="text-muted">Total Carbs</small>
                    </div>
                  </div>
                </div>
              );
            })()}
          </div>
        </div>
      </div>
    </div>
  );
}

function BarChart3({ size, className }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
    >
      <path d="M12 20V10" />
      <path d="M18 20V4" />
      <path d="M6 20v-6" />
    </svg>
  );
}

export default MealPlan;
