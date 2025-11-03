import os
import requests
from flask import Flask, request, jsonify, Response

app = Flask(__name__)

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://localhost:5001")
POSTS_SERVICE_URL = os.environ.get("POSTS_SERVICE_URL", "http://localhost:5002")
COMMENTS_SERVICE_URL = os.environ.get("COMMENTS_SERVICE_URL", "http://localhost:5003")


def forward_request(service_url, path):
    target_url = f"{service_url}{path}"
    headers = {key: value for (key, value) in request.headers if key != 'Host'}

    data = request.get_data()
    
    params = request.args

    try:
        resp = requests.request(
            method=request.method,
            url=target_url,
            headers=headers,
            data=data,
            params=params,
            allow_redirects=False 
        )
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        response_headers = [
            (name, value) for (name, value) in resp.raw.headers.items()
            if name.lower() not in excluded_headers
        ]
        return Response(resp.content, resp.status_code, response_headers)

    except requests.exceptions.ConnectionError:
        return jsonify({"error": f"Servicio en {service_url} no disponible"}), 503 
    except Exception as e:
        return jsonify({"error": "Error interno del API Gateway", "detalle": str(e)}), 500

@app.route('/api/auth/register', methods=['POST'])
def register():
    return forward_request(AUTH_SERVICE_URL, '/auth/register')

@app.route('/api/auth/login', methods=['POST'])
def login():
    return forward_request(AUTH_SERVICE_URL, '/auth/login')

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    return forward_request(AUTH_SERVICE_URL, f'/users/{user_id}')


@app.route('/api/posts', methods=['GET', 'POST'])
def handle_posts():
    return forward_request(POSTS_SERVICE_URL, '/posts')

@app.route('/api/posts/<int:post_id>', methods=['GET', 'DELETE'])
def handle_post_detail(post_id):
    return forward_request(POSTS_SERVICE_URL, f'/posts/{post_id}')

@app.route('/api/comments', methods=['POST'])
def handle_comments():
    return forward_request(COMMENTS_SERVICE_URL, '/comments')

@app.route('/api/comments/post/<int:post_id>', methods=['GET'])
def handle_comments_for_post(post_id):
    return forward_request(COMMENTS_SERVICE_URL, f'/comments/post/{post_id}')

@app.route('/api/comments/<int:comment_id>', methods=['DELETE'])
def handle_comment_detail(comment_id):
    return forward_request(COMMENTS_SERVICE_URL, f'/comments/{comment_id}')
