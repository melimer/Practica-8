import os
from flask import Flask, request, jsonify
from models import db, User
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required, JWTManager

app = Flask(__name__)

# config db
base_dir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'db_usuarios.sqlite')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# config jwt
app.config['JWT_SECRET_KEY'] = 'mi-clave' 

db.init_app(app)
jwt = JWTManager(app)

@app.route('/auth/register', methods=['POST'])
def register_user():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password') or not data.get('nombre'):
        return jsonify({"error": "Faltan campos (nombre, email, password)"}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({"error": "El email ya está registrado"}), 409 # 409 Conflict
    if User.query.filter_by(nombre=data['nombre']).first():
        return jsonify({"error": "El nombre de usuario ya está en uso"}), 409

    new_user = User(
        nombre=data['nombre'],
        email=data['email'],
        password=data['password']
    )

    try:
        db.session.add(new_user)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Error al guardar en la base de datos", "detalle": str(e)}), 500

    return jsonify(new_user.to_dict()), 201 


@app.route('/auth/login', methods=['POST'])
def login_user():
    """
    Devuelve un token JWT si las credenciales son correctas.
    """
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({"error": "Faltan campos (email, password)"}), 400

    user = User.query.filter_by(email=data['email']).first()

    if not user or not user.check_password(data['password']):
        return jsonify({"error": "Credenciales inválidas"}), 401 

    access_token = create_access_token(identity=str(user.id))
    
    return jsonify(access_token=access_token)

@app.route('/users/<int:user_id>', methods=['GET'])
def get_user_info(user_id):
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404
    
    return jsonify(user.to_dict())


@app.route('/auth/validate', methods=['GET'])
@jwt_required()
def validate_token():
    current_user_id = get_jwt_identity()
    return jsonify(user_id=current_user_id, valid=True)

with app.app_context():
    db.create_all()
