import os
import requests
from flask import Flask, request, jsonify
from models import db, Post

app = Flask(__name__)

base_dir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'db_posts.sqlite') 
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://localhost:5001")
COMMENTS_SERVICE_URL = os.environ.get("COMMENTS_SERVICE_URL", "http://localhost:5003")

db.init_app(app)


def validate_token(auth_header):
    if not auth_header:
        return None, ({"error": "Token no proporcionado"}, 401)
    
    try:
        headers = {'Authorization': auth_header}
        response = requests.get(f"{AUTH_SERVICE_URL}/auth/validate", headers=headers)
        
        if response.status_code == 200:
            return response.json().get('user_id'), None
        else:
            return None, (response.json(), response.status_code)
            
    except requests.exceptions.RequestException as e:
        return None, ({"error": "No se pudo contactar al servicio de autenticación", "detalle": str(e)}, 503)


@app.route('/posts', methods=['POST'])
def create_post():
    auth_header = request.headers.get('Authorization')
    user_id, error = validate_token(auth_header)
    
    if error:
        return jsonify(error[0]), error[1]

    data = request.get_json()
    if not data or not data.get('titulo') or not data.get('contenido'):
        return jsonify({"error": "Faltan campos (titulo, contenido)"}), 400

    new_post = Post(
        titulo=data['titulo'],
        contenido=data['contenido'],
        usuario=user_id  
    )

    try:
        db.session.add(new_post)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Error al guardar en la base de datos", "detalle": str(e)}), 500
        
    return jsonify(new_post.to_dict()), 201


@app.route('/posts', methods=['GET'])
def get_all_posts():
    posts = Post.query.order_by(Post.fecha.desc()).all()
    posts_list = [post.to_dict() for post in posts]
    return jsonify(posts_list)


@app.route('/posts/<int:post_id>', methods=['GET'])
def get_post_detail(post_id):
    post = Post.query.get(post_id)
    if not post:
        return jsonify({"error": "Post no encontrado"}), 404

    post_data = post.to_dict()

    try:
        user_response = requests.get(f"{AUTH_SERVICE_URL}/users/{post.usuario}")
        if user_response.status_code == 200:
            post_data['autor'] = user_response.json()
        else:
            post_data['autor'] = {"nombre": "Usuario Desconocido"}
    except requests.exceptions.RequestException:
        post_data['autor'] = {"nombre": "Error al contactar servicio de usuarios"}

    try:
        comments_response = requests.get(f"{COMMENTS_SERVICE_URL}/comments/post/{post_id}")
        if comments_response.status_code == 200:
            post_data['comentarios'] = comments_response.json()
        else:
            post_data['comentarios'] = []
    except requests.exceptions.RequestException:
        post_data['comentarios'] = [{"error": "Error al contactar servicio de comentarios"}]

    return jsonify(post_data)

@app.route('/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    auth_header = request.headers.get('Authorization')
    user_id, error = validate_token(auth_header)
    
    if error:
        return jsonify(error[0]), error[1]

    post = Post.query.get(post_id)
    if not post:
        return jsonify({"error": "Post no encontrado"}), 404

    if post.usuario != user_id:
        return jsonify({"error": "No autorizado. No eres el autor de este post."}), 403

    try:
        db.session.delete(post)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Error al eliminar de la base de datos", "detalle": str(e)}), 500

    return jsonify({"mensaje": "Post eliminado correctamente"}), 200

with app.app_context():
    db.create_all()