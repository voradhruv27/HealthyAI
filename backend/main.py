from app import app
from flask_jwt_extended import JWTManager
# from dotenv import load_dotenv

# load_dotenv()
app.config['JWT_SECRET_KEY'] = 'your-very-secret-key-123'
app.config['JWT_TOKEN_LOCATION'] = ['headers']
app.config['JWT_HEADER_NAME'] = 'Authorization'
app.config['JWT_HEADER_TYPE'] = 'Bearer'

jwt = JWTManager(app)


if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)
