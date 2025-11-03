from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
db = SQLAlchemy()

class Post(db.Model):
    __tablename__ = 'Post'

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    
    titulo = db.Column(db.String(20), nullable=False)
    
    contenido = db.Column(db.String(256), nullable=False)

    fecha = db.Column(db.DateTime,  nullable=False, default=datetime.now)

    usuario = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'titulo': self.titulo,
            'contenido': self.contenido,
            'fecha': self.fecha.isoformat(),
            'usuario': self.usuario
        }

    def __repr__(self):
        return f'<Post {self.titulo} (ID: {self.id})>'