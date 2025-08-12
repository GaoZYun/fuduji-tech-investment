from app import db, login
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

@login.user_loader
def load_user(id):
    return User.query.get(int(id))

class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    users = db.relationship('User', backref='role', lazy='dynamic')
    # Permissions
    can_view = db.Column(db.Boolean, default=False)
    can_edit = db.Column(db.Boolean, default=False)
    can_delete = db.Column(db.Boolean, default=False)
    can_export = db.Column(db.Boolean, default=False)
    can_manage_users = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<Role {self.name}>'

class ProjectData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    brand = db.Column(db.String(128))
    agent = db.Column(db.String(128))
    farmer = db.Column(db.String(128))
    phone_number = db.Column(db.String(20))
    address = db.Column(db.String(256))
    salesperson = db.Column(db.String(128))
    survey_status = db.Column(db.String(64))
    component_count = db.Column(db.Integer)
    notes = db.Column(db.Text)

    def to_dict(self):
        return {
            'id': self.id,
            'brand': self.brand,
            'agent': self.agent,
            'farmer': self.farmer,
            'phone_number': self.phone_number,
            'address': self.address,
            'salesperson': self.salesperson,
            'survey_status': self.survey_status,
            'component_count': self.component_count,
            'notes': self.notes
        }

    def __repr__(self):
        return f'<ProjectData {self.id}>'
