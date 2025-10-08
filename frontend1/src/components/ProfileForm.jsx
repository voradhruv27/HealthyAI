import React from 'react';
import { useForm } from 'react-hook-form';

function ProfileForm({ initialData, onSubmit, loading }) {
  const {
    register,
    handleSubmit,
    formState: { errors }
  } = useForm({
    defaultValues: initialData || {}
  });

  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <div className="row">
        <div className="col-md-6">
          <div className="mb-3">
            <label htmlFor="age" className="form-label">Age</label>
            <input
              type="number"
              className={`form-control ${errors.age ? 'is-invalid' : ''}`}
              id="age"
              {...register('age', {
                required: 'Age is required',
                min: { value: 16, message: 'Age must be at least 16' },
                max: { value: 100, message: 'Age must be less than 100' }
              })}
            />
            {errors.age && (
              <div className="invalid-feedback">{errors.age.message}</div>
            )}
          </div>
        </div>

        <div className="col-md-6">
          <div className="mb-3">
            <label htmlFor="gender" className="form-label">Gender</label>
            <select
              className={`form-select ${errors.gender ? 'is-invalid' : ''}`}
              id="gender"
              {...register('gender', { required: 'Gender is required' })}
            >
              <option value="">Select Gender</option>
              <option value="male">Male</option>
              <option value="female">Female</option>
            </select>
            {errors.gender && (
              <div className="invalid-feedback">{errors.gender.message}</div>
            )}
          </div>
        </div>
      </div>

      <div className="row">
        <div className="col-md-6">
          <div className="mb-3">
            <label htmlFor="weight" className="form-label">Weight (kg)</label>
            <input
              type="number"
              step="0.1"
              className={`form-control ${errors.weight ? 'is-invalid' : ''}`}
              id="weight"
              {...register('weight', {
                required: 'Weight is required',
                min: { value: 20, message: 'Weight must be at least 20 kg' },
                max: { value: 300, message: 'Weight must be less than 300 kg' }
              })}
            />
            {errors.weight && (
              <div className="invalid-feedback">{errors.weight.message}</div>
            )}
          </div>
        </div>

        <div className="col-md-6">
          <div className="mb-3">
            <label htmlFor="height" className="form-label">Height (cm)</label>
            <input
              type="number"
              className={`form-control ${errors.height ? 'is-invalid' : ''}`}
              id="height"
              {...register('height', {
                required: 'Height is required',
                min: { value: 100, message: 'Height must be at least 100 cm' },
                max: { value: 250, message: 'Height must be less than 250 cm' }
              })}
            />
            {errors.height && (
              <div className="invalid-feedback">{errors.height.message}</div>
            )}
          </div>
        </div>
      </div>

      <div className="row">
        <div className="col-md-6">
          <div className="mb-3">
            <label htmlFor="activity" className="form-label">Activity Level</label>
            <select
              className={`form-select ${errors.activity ? 'is-invalid' : ''}`}
              id="activity"
              {...register('activity', { required: 'Activity level is required' })}
            >
              <option value="">Select Activity Level</option>
              {/* <option value="sedentary">Sedentary (little/no exercise)</option> */}
              <option value="light">Light (light exercise 1-3 days/week)</option>
              <option value="moderate">Moderate (moderate exercise 3-5 days/week)</option>
              <option value="active">Active (hard exercise 6-7 days/week)</option>
              {/* <option value="very_active">Very Active (very hard exercise/physical job)</option> */}
            </select>
            {errors.activity && (
              <div className="invalid-feedback">{errors.activity.message}</div>
            )}
          </div>
        </div>

        <div className="col-md-6">
          <div className="mb-3">
            <label htmlFor="goal" className="form-label">Fitness Goal</label>
            <select
              className={`form-select ${errors.goal ? 'is-invalid' : ''}`}
              id="goal"
              {...register('goal', { required: 'Goal is required' })}
            >
              <option value="">Select Goal</option>
              <option value="lose_weight">Lose Weight</option>
              <option value="maintain_weight">Maintain Weight</option>
              <option value="gain_weight">Gain Weight</option>
            </select>
            {errors.goal && (
              <div className="invalid-feedback">{errors.goal.message}</div>
            )}
          </div>
        </div>
      </div>

      <div className="row">
        <div className="col-md-6">
          <div className="mb-3">
            <label htmlFor="diet_type" className="form-label">Diet Type</label>
            <select
              className={`form-select ${errors.diet_type ? 'is-invalid' : ''}`}
              id="diet_type"
              {...register('diet_type', { required: 'Diet type is required' })}
            >
              <option value="">Select Diet Type</option>
              <option value="vegetarian">Vegetarian</option>
              <option value="non_vegetarian">Non-Vegetarian</option>
            </select>
            {errors.diet_type && (
              <div className="invalid-feedback">{errors.diet_type.message}</div>
            )}
          </div>
        </div>

        <div className="col-md-6">
          <div className="mb-3">
            <label htmlFor="allergy" className="form-label">Allergies/Restrictions</label>
            <select
              className="form-select"
              id="allergy"
              {...register('allergy')}
            >
              <option value="None">None</option>
              <option value="gluten">Gluten Intolerance</option>
              <option value="dairy">Dairy/Lactose Intolerance</option>
              <option value="nuts">Nut Allergy</option>
              <option value="gluten,dairy">Gluten & Dairy</option>
              <option value="gluten,nuts">Gluten & Nuts</option>
              <option value="dairy,nuts">Dairy & Nuts</option>
              <option value="gluten,dairy,nuts">All (Gluten, Dairy & Nuts)</option>
            </select>
          </div>
        </div>
      </div>

      <div className="d-grid">
        <button
          type="submit"
          className="btn btn-primary btn-lg"
          disabled={loading}
        >
          {loading ? (
            <>
              <span className="spinner-border spinner-border-sm me-2" role="status">
                <span className="visually-hidden">Loading...</span>
              </span>
              Generating Meal Plan...
            </>
          ) : (
            'Generate Meal Plan'
          )}
        </button>
      </div>
    </form>
  );
}

export default ProfileForm;