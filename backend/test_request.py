# import requests

# url = "http://127.0.0.1:5000/register"

# payload = {
#     "name": "vora",
#     "email": "vora@gmail.com",
#     "password": "vora@123"
# }

# response = requests.post(url, json=payload)

# print("Status Code:", response.status_code)
# print("Response:", response.json())

# import requests

# url = 'http://127.0.0.1:5000/login'
# data = {
#     "email": "voradh@gmail.com",
#     "password": "voradh@123"
# }

# response = requests.post(url, json=data)
# print("Status Code:", response.status_code)
# print("Raw Response:", response.text)  # ← Add this line to debug
# try:
#     print("Response JSON:", response.json())
# except Exception as e:
#     print("JSON Decode Error:", e)

# import requests

# # Replace this with your actual JWT token
# JWT_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ1c2VyX2lkIjoiNjg4NjE3NjgzZmI3Y2QyZGM1YTNiNGExIiwiZXhwIjoxNzUzNzAyNTcxfQ.eljRLr2vQhBBTJTgfs1DtGhYFIZs4CvSpMFnJ99nzYI"

# # Replace with your backend URL
# API_URL = "http://127.0.0.1:5000/user_input"

# # Sample profile data to test
# profile_data = {
#     "gender": "male",
#     "age": 25,
#     "weight": 70,
#     "height": 175,
#     "goal": "maintain",
#     "diet_type": "vegetarian",
#     "activity": "moderate"
# }

# # Send POST request with Bearer token
# headers = {
#     "Authorization": f"Bearer {JWT_TOKEN}",
#     "Content-Type": "application/json"
# }

# response = requests.post(API_URL, json=profile_data, headers=headers)

# # Print the response
# print("Status Code:", response.status_code)
# print("Response JSON:", response.json())


# import requests

# # ✅ Step 1: Login credentials
# login_data = {
#     "email": "dhruv@gmail.com",  # 🔁 Replace with existing user
#     "password": "dddddd"
# }

# # ✅ Step 2: Log in to get JWT token
# login_url = "http://localhost:5000/api/test-login"
# login_response = requests.post(login_url, json=login_data)

# if login_response.status_code == 200:
#     token = login_response.json().get("access_token")
    
#     if token:
#         # ✅ Step 3: Define headers with token
#         headers = {
#             "Authorization": f"Bearer {token}",
#             "Content-Type": "application/json"
#         }

#         # ✅ Step 4: Define the form data to test
#         test_input_data = {
#             "gender": "male",
#             "age": 25,
#             "weight": 70,
#             "height": 175,
#             "activity": "moderate",
#             "diet_type": "vegetarian",
#             "goal": "maintain",
#             "allergies": "none"
#         }

#         # ✅ Step 5: POST to /user_inputs
#         response = requests.post(
#             "http://localhost:5000/api/user_inputs",
#             json=test_input_data,
#             headers=headers
#         )

#         print("✅ Status Code:", response.status_code)
#         print("✅ Response JSON:", response.json())

#     else:
#         print("Login Response:", login_response.text)
#         print("❌ JWT token not found in login response.")
# else:
#     print("❌ Login failed.")
#     print("Status Code:", login_response.status_code)
#     print("Response:", login_response.text)


import requests

BASE_URL = "http://localhost:5000/api"
# 
# # Step 1: Register
# register_payload = {
#     "email": "test@example.com",
#     "password": "password123"
# }
# try:
#     register_res = requests.post(f"{BASE_URL}/register", json=register_payload)
#     print("🔹 Register Response:", register_res.status_code, register_res.json())
# except Exception as e:
#     print("❌ Error during registration:", e)

# Step 2: Login
login_payload = {
    "email": "test@example.com",
    "password": "password123"
}
try:
    login_res = requests.post(f"{BASE_URL}/login", json=login_payload)
    login_data = login_res.json()
    print("🔹 Login Response:", login_res.status_code, login_data)
    token = login_data.get("token")
except Exception as e:
    print("❌ Error during login:", e)
    token = None

# Exit if token missing
if not token:
    print("❌ JWT token not found in login response.")
    exit()

# Step 3: Save User Inputs
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

user_input_payload = {
    "gender": "male",
    "age": 22,
    "weight": 60,
    "height": 165,
    "activity": "moderate",
    "diet_type": "vegetarian",
    "goal": "gain",
    "allergies": "none"
}

try:
    input_res = requests.post(f"{BASE_URL}/user_inputs", json=user_input_payload, headers=headers)
    print("🔹 Save Input Response:", input_res.status_code, input_res.json())
except Exception as e:
    print("❌ Error during saving user inputs:", e)
    print("🔸 Response:", input_res.text)

# # Optional Step: Check if there's a GET route for /user_inputs
# try:
#     get_res = requests.get(f"{BASE_URL}/user_inputs", headers=headers)
#     print("🔹 Get Input Response:", get_res.status_code, get_res.json())
# except Exception as e:
#     print("⚠️ Probably no GET /user_inputs route or response error:", e)
#     print("🔸 Response:", get_res.text)

# # Test /test-login route (optional)
# try:
#     test_login_res = requests.post(f"{BASE_URL}/test-login")
#     print("🔹 Test-Login Token Response:", test_login_res.status_code, test_login_res.json())
# except Exception as e:
#     print("❌ Error testing /test-login route:", e)
