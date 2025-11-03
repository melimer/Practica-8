import os
import requests
from flask import Flask, request, jsonify
from models import db, Comentario

app = Flask(__name__)

base_dir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'db_comentarios.sqlite')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://localhost:5001")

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


@app.route('/comments', methods=['POST'])
def create_comment():
    auth_header = request.headers.get('Authorization')
    user_id, error = validate_token(auth_header)
    
    if error:
        return jsonify(error[0]), error[1]

    data = request.get_json()
    if not data or not data.get('contenido') or not data.get('post_id'):
        return jsonify({"error": "Faltan campos (contenido, post_id)"}), 400

    new_comment = Comentario(
        contenido=data['contenido'],
        post=data['post_id'],
        usuario=user_id  
    )

    try:
        db.session.add(new_comment)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Error al guardar en la base de datos", "detalle": str(e)}), 500
        
    return jsonify(new_comment.to_dict()), 201


@app.route('/comments/post/<int:post_id>', methods=['GET'])
def get_comments_for_post(post_id):
    comments = Comentario.query.filter_by(post=post_id).order_by(Comentario.fecha.asc()).all()
    comments_list = [comment.to_dict() for comment in comments]
    return jsonify(comments_list)


@app.route('/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    auth_header = request.headers.get('Authorization')
    user_id, error = validate_token(auth_header)
    
    if error:
        return jsonify(error[0]), error[1]

    comment = Comentario.query.get(comment_id)
    if not comment:
        return jsonify({"error": "Comentario no encontrado"}), 404

    if comment.usuario != user_id:
        return jsonify({"error": "No autorizado. No eres el autor de este comentario."}), 403

    try:
        db.session.delete(comment)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Error al eliminar de la base de datos", "detalle": str(e)}), 500

    return jsonify({"mensaje": "Comentario eliminado correctamente"}), 200

with app.app_context():
    db.create_all()
