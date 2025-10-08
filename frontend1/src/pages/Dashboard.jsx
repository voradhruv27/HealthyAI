import React, { useState, useEffect } from 'react';
// import { useForm } from 'react-hook-form';
import { RefreshCw, Target, Utensils, BarChart3, Clock, ChefHat } from 'lucide-react';
import api from '../services/api';
import toast from 'react-hot-toast';
import MealPlan from '../components/MealPlan';
import ProfileForm from '../components/ProfileForm';

function Dashboard() {
  const [profile, setProfile] = useState(null);
  const [mealPlan, setMealPlan] = useState(null);
  const [nutritionTargets, setNutritionTargets] = useState(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [activeTab, setActiveTab] = useState('profile');

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      const response = await api.get('/user/profile');
      const profileData = response.data.profile;
      // console.log(profileData);
  
      if (profileData) {
        setProfile(profileData);
        setNutritionTargets(profileData.nutrition_targets);
        setMealPlan(profileData.last_meal_plan);       
  
          // if (profileData.last_meal_plan) {
          //   setActiveTab('meal-plan');
          // }
      } else {
        // No profile yet, show profile form
        setActiveTab('profile-form');
      }
    } catch (error) {
      if (error.response?.status === 404) {
        // Profile not found – this is OK on first use
        setActiveTab('profile-form');
      } else {
        console.error('Error fetching profile:', error);
        toast.error('Failed to load profile');
      }
    } finally {
      setLoading(false);
    }
  };
  

  const handleProfileSubmit = async (data) => {
    setGenerating(true);
    try {
      const response = await api.post('/user_inputs', data);
      const { nutrition_targets, meal_plan } = response.data;
      
      setNutritionTargets(nutrition_targets);
      setMealPlan(meal_plan);
      setProfile({ ...data, nutrition_targets, last_meal_plan: meal_plan });
      setActiveTab('meal-plan');
      
      toast.success('Profile updated and meal plan generated!');
    } catch (error) {
      const message = error.response?.data?.error || 'Failed to generate meal plan';
      toast.error(message);
    } finally {
      setGenerating(false);
    }
  };

  const regenerateMealPlan = async () => {
    setGenerating(true);
    try {
      const response = await api.post('/meal-plan/regenerate');
      const { meal_plan } = response.data;
      
      setMealPlan(meal_plan);
      toast.success('New meal plan generated!');
    } catch (error) {
      const message = error.response?.data?.error || 'Failed to regenerate meal plan';
      toast.error(message);
    } finally {
      setGenerating(false);
    }
  };

  if (loading) {
    return (
      <div className="d-flex justify-content-center align-items-center min-vh-100">
        <div className="spinner-border text-primary" role="status">
          <span className="visually-hidden">Loading...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="container-fluid py-4">
      <div className="row">
        <div className="col-12">
          <div className="d-flex justify-content-between align-items-center mb-4">
            <h1 className="h3 mb-0">Nutrition Dashboard</h1>
            {mealPlan && (
              <button
                className="btn btn-outline-primary"
                onClick={regenerateMealPlan}
                disabled={generating}
              >
                <RefreshCw size={16} className={`me-2 ${generating ? 'spin' : ''}`} />
                {generating ? 'Generating...' : 'New Meal Plan'}
              </button>
            )}
          </div>

          {/* Navigation Tabs */}
          <ul className="nav nav-tabs mb-4">
            <li className="nav-item">
              <button
                className={`nav-link ${activeTab === 'profile' ? 'active' : ''}`}
                onClick={() => setActiveTab('profile')}
              >
                <Target size={16} className="me-2" />
                Profile & Goals
              </button>
            </li>
            {nutritionTargets && (
              <li className="nav-item">
                <button
                  className={`nav-link ${activeTab === 'nutrition' ? 'active' : ''}`}
                  onClick={() => setActiveTab('nutrition')}
                >
                  <BarChart3 size={16} className="me-2" />
                  Nutrition Targets
                </button>
              </li>
            )}
            {mealPlan && (
              <li className="nav-item">
                <button
                  className={`nav-link ${activeTab === 'meal-plan' ? 'active' : ''}`}
                  onClick={() => setActiveTab('meal-plan')}
                >
                  <Utensils size={16} className="me-2" />
                  Meal Plan
                </button>
              </li>
            )}
          </ul>

          {/* Tab Content */}
          <div className="tab-content">
            {/* Profile Tab */}
            {activeTab === 'profile' && (
              <div className="tab-pane fade show active">
                <div className="row">
                  <div className="col-lg-8 mx-auto">
                    <div className="card">
                      <div className="card-header">
                        <h5 className="card-title mb-0">Personal Information & Goals</h5>
                      </div>
                      <div className="card-body">
                        <ProfileForm
                          initialData={profile}
                          onSubmit={handleProfileSubmit}
                          loading={generating}
                        />
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Nutrition Targets Tab */}
            {activeTab === 'nutrition' && nutritionTargets && (
              <div className="tab-pane fade show active">
                <div className="row">
                  <div className="col-lg-8 mx-auto">
                    <div className="card">
                      <div className="card-header">
                        <h5 className="card-title mb-0">Daily Nutrition Targets</h5>
                      </div>
                      <div className="card-body">
                        <div className="row g-4">
                          <div className="col-md-6">
                            <div className="bg-primary bg-opacity-10 rounded p-3 text-center">
                              <h4 className="text-primary mb-1">{Math.round(nutritionTargets.daily_kcal)}</h4>
                              <small className="text-muted">Daily Calories</small>
                            </div>
                          </div>
                          <div className="col-md-6">
                            <div className="bg-success bg-opacity-10 rounded p-3 text-center">
                              <h4 className="text-success mb-1">{Math.round(nutritionTargets.daily_protein)}g</h4>
                              <small className="text-muted">Protein</small>
                            </div>
                          </div>
                          <div className="col-md-6">
                            <div className="bg-warning bg-opacity-10 rounded p-3 text-center">
                              <h4 className="text-warning mb-1">{Math.round(nutritionTargets.daily_fat)}g</h4>
                              <small className="text-muted">Fat</small>
                            </div>
                          </div>
                          <div className="col-md-6">
                            <div className="bg-info bg-opacity-10 rounded p-3 text-center">
                              <h4 className="text-info mb-1">{Math.round(nutritionTargets.daily_carbs)}g</h4>
                              <small className="text-muted">Carbohydrates</small>
                            </div>
                          </div>
                        </div>

                        <div className="mt-4">
                          <h6 className="mb-3">Calculated Values</h6>
                          <div className="row">
                            <div className="col-md-6">
                              <p className="mb-2">
                                <strong>BMR:</strong> {Math.round(nutritionTargets.bmr)} kcal/day
                              </p>
                              <p className="mb-2">
                                <strong>TDEE:</strong> {Math.round(nutritionTargets.tdee)} kcal/day
                              </p>
                            </div>
                            <div className="col-md-6">
                              <p className="mb-2">
                                <strong>Goal:</strong> {profile?.goal || 'Not specified'}
                              </p>
                              <p className="mb-2">
                                <strong>Activity Level:</strong> {profile?.activity || 'Not specified'}
                              </p>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Meal Plan Tab */}
            {activeTab === 'meal-plan' && mealPlan && (
              <div className="tab-pane fade show active">
                <MealPlan mealPlan={mealPlan} />
              </div>
            )}
          </div>

          {/* Welcome Message */}
          {!profile && (
            <div className="row">
              <div className="col-lg-8 mx-auto">
                <div className="card border-0 bg-primary bg-opacity-10">
                  <div className="card-body text-center py-5">
                    <ChefHat size={64} className="text-primary mb-3" />
                    <h3 className="mb-3">Welcome to HealthyAI!</h3>
                    <p className="lead text-muted mb-4">
                      Start by setting up your profile to get personalized Indian meal recommendations
                      based on your goals and dietary preferences.
                    </p>
                    <button
                      className="btn btn-primary"
                      onClick={() => setActiveTab('profile')}
                    >
                      Set Up Profile
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;