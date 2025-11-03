from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
db = SQLAlchemy()

class Comentario(db.Model):
    __tablename__ = 'Comentario'

    id = db.Column(db.Integer, primary_key=True, nullable=False)
        
    contenido = db.Column(db.Text, nullable=False)

    fecha = db.Column(db.DateTime,  nullable=False, default=datetime.now)

    usuario = db.Column(db.Integer, nullable=False)

    post = db.Column(db.Integer, nullable=False)


    def to_dict(self):
        return {
            'id': self.id,
            'contenido': self.contenido,
            'fecha': self.fecha.isoformat(),
            'usuario': self.usuario,
            'post': self.post
        }

    def __repr__(self):
        return f'<Comentario (ID: {self.id})>'
    
    