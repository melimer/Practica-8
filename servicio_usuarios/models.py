from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
   
    __tablename__ = 'Usuarios'

    id = db.Column(db.Integer, primary_key=True, nullable=False, autoincrement=True)
    
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    
    email = db.Column(db.String(50), unique=True, nullable=False)
    
    password = db.Column(db.String(50), nullable=False)

    def check_password(self, password):
        return (self.password == password)

    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'email': self.email,
        }

    def __repr__(self):
        return f'<User {self.nombre} (ID: {self.id})>'