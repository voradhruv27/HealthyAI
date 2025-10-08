import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../utils/AuthContext";
import { ArrowRight, Target, Users, Utensils, BarChart3 } from "lucide-react";
// import 'bootstrap/dist/css/bootstrap.min.css';

function Landing() {
  const [message, setMessage] = useState('');

  useEffect(() => {
    fetch('http://localhost:5000/api/hello')  // 👈 Flask API
      .then((res) => res.json())
      .then((data) => setMessage(data.message))
      .catch((err) => console.error('API error:', err));
  }, []);

  const { user } = useAuth();

  // return (
  //   <div className="container mt-5">
  //     <h1>Welcome to HealthyAI 🌱</h1>
  //     <p className="lead">{message}</p>
  //   </div>
  // );


  return (
    <div className="min-vh-100">
      {/* Hero Section */}
      <section
        className="py-5 bg-gradient"
        style={{
          background:
            "linear-gradient(135deg, var(--bs-primary) 0%, #0da7f0 100%) !important",
          // background:'rgba(var(--bs-primary-rgb),var(--bs-bg-opacity))!important'
        }}
      >
        <div className="container">
          <div className="row align-items-center py-5">
            <div className="col-lg-6">
              <h1 className="display-4 fw-bold text-white mb-4">
                Personalized Indian Nutrition Planning
              </h1>
              <p className="lead text-white-50 mb-4">
                Get customized meal plans based on your goals, dietary
                preferences, and nutritional needs. Built with authentic Indian
                food data from IFCT 2017.
              </p>
              <div className="d-flex gap-3">
                {user ? (
                  <Link to="/dashboard" className="btn btn-light btn-lg">
                    Go to Dashboard
                    <ArrowRight className="ms-2" size={20} />
                  </Link>
                ) : (
                  <>
                    <Link to="/register" className="btn btn-light btn-lg">
                      Get Started
                      <ArrowRight className="ms-2" size={20} />
                    </Link>
                    <Link to="/login" className="btn btn-outline-light btn-lg">
                      Login
                    </Link>
                  </>
                )}
              </div>
            </div>
            <div className="col-lg-6">
              <div className="text-center">
                <div className="bg-white rounded-3 p-4 mt-2 shadow-lg">
                  <Utensils size={80} className="text-primary mb-3" />
                  <h4 className="text-dark mb-2">Smart Meal Planning</h4>
                  <p className="text-muted mb-0">
                    AI-powered nutrition recommendations tailored for Indian
                    cuisine
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-5">
        <div className="container">
          <div className="row text-center mb-5">
            <div className="col-lg-8 mx-auto">
              <h2 className="display-5 fw-bold mb-3">Why Choose HealthyAI?</h2>
              <p className="lead text-muted">
                Scientific nutrition planning meets traditional Indian cuisine
              </p>
            </div>
          </div>

          <div className="row g-4">
            <div className="col-md-6 col-lg-3">
              <div className="card h-100 border-0 shadow-sm">
                <div className="card-body text-center p-4">
                  <Target className="text-primary mb-3" size={48} />
                  <h5 className="card-title">Personalized Goals</h5>
                  <p className="card-text text-muted">
                    Weight loss, muscle gain, or maintenance - plans tailored to
                    your specific goals
                  </p>
                </div>
              </div>
            </div>

            <div className="col-md-6 col-lg-3">
              <div className="card h-100 border-0 shadow-sm">
                <div className="card-body text-center p-4">
                  <Utensils className="text-primary mb-3" size={48} />
                  <h5 className="card-title">Indian Cuisine Focus</h5>
                  <p className="card-text text-muted">
                    Authentic Indian foods with accurate nutritional data from
                    IFCT 2017
                  </p>
                </div>
              </div>
            </div>

            <div className="col-md-6 col-lg-3">
              <div className="card h-100 border-0 shadow-sm">
                <div className="card-body text-center p-4">
                  <Users className="text-primary mb-3" size={48} />
                  <h5 className="card-title">Dietary Preferences</h5>
                  <p className="card-text text-muted">
                    Vegetarian, non-vegetarian options with allergy and dietary
                    restriction support
                  </p>
                </div>
              </div>
            </div>

            <div className="col-md-6 col-lg-3">
              <div className="card h-100 border-0 shadow-sm">
                <div className="card-body text-center p-4">
                  <BarChart3 className="text-primary mb-3" size={48} />
                  <h5 className="card-title">Scientific Approach</h5>
                  <p className="card-text text-muted">
                    BMR and TDEE calculations for accurate macro and calorie
                    targets
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="py-5 bg-light">
        <div className="container">
          <div className="row text-center mb-5">
            <div className="col-lg-8 mx-auto">
              <h2 className="display-5 fw-bold mb-3">How It Works</h2>
              <p className="lead text-muted">
                Get your personalized meal plan in three simple steps
              </p>
            </div>
          </div>

          <div className="row g-4">
            <div className="col-md-4">
              <div className="text-center">
                <div
                  className="bg-primary text-white rounded-circle d-inline-flex align-items-center justify-content-center mb-3"
                  style={{ width: "60px", height: "60px" }}
                >
                  <span className="fw-bold fs-4">1</span>
                </div>
                <h5 className="fw-bold">Create Profile</h5>
                <p className="text-muted">
                  Enter your age, weight, height, activity level, and dietary
                  preferences
                </p>
              </div>
            </div>

            <div className="col-md-4">
              <div className="text-center">
                <div
                  className="bg-primary text-white rounded-circle d-inline-flex align-items-center justify-content-center mb-3"
                  style={{ width: "60px", height: "60px" }}
                >
                  <span className="fw-bold fs-4">2</span>
                </div>
                <h5 className="fw-bold">Set Goals</h5>
                <p className="text-muted">
                  Choose your fitness goal and any allergies or dietary
                  restrictions
                </p>
              </div>
            </div>

            <div className="col-md-4">
              <div className="text-center">
                <div
                  className="bg-primary text-white rounded-circle d-inline-flex align-items-center justify-content-center mb-3"
                  style={{ width: "60px", height: "60px" }}
                >
                  <span className="fw-bold fs-4">3</span>
                </div>
                <h5 className="fw-bold">Get Meal Plan</h5>
                <p className="text-muted">
                  Receive personalized meal plans with cooking instructions and
                  nutrition info
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section
        className="py-5 bg-primary text-white"
        style={{
          background:
            "linear-gradient(135deg, var(--bs-primary) 0%, #0da7f0 100%) !important",
        }}
      >
        <div className="container text-center">
          <div className="row">
            <div className="col-lg-8 mx-auto">
              <h2 className="display-5 fw-bold mb-3">
                Ready to Transform Your Nutrition?
              </h2>
              <p className="lead mb-4">
                Join thousands of users who are achieving their health goals
                with personalized Indian meal plans
              </p>
              {!user && (
                <Link to="/register" className="btn btn-light btn-lg">
                  Start Your Journey Today
                  <ArrowRight className="ms-2" size={20} />
                </Link>
              )}
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}

export default Landing;
