from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.orm import relationship

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联
    role = relationship('Role', back_populates='users')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role.name if self.role else None,
            'role_id': self.role_id,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<User {self.username}>'

class Role(db.Model):
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))
    
    # 权限字段
    can_view = db.Column(db.Boolean, default=False, nullable=False)
    can_create = db.Column(db.Boolean, default=False, nullable=False)
    can_edit = db.Column(db.Boolean, default=False, nullable=False)
    can_delete = db.Column(db.Boolean, default=False, nullable=False)
    can_export = db.Column(db.Boolean, default=False, nullable=False)
    can_manage_users = db.Column(db.Boolean, default=False, nullable=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联
    users = relationship('User', back_populates='role')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'permissions': {
                'can_view': self.can_view,
                'can_create': self.can_create,
                'can_edit': self.can_edit,
                'can_delete': self.can_delete,
                'can_export': self.can_export,
                'can_manage_users': self.can_manage_users
            }
        }
    
    def __repr__(self):
        return f'<Role {self.name}>'

class ProjectData(db.Model):
    __tablename__ = 'project_data'
    
    id = db.Column(db.Integer, primary_key=True)
    brand = db.Column(db.String(100), nullable=True, index=True)  # 品牌
    agent = db.Column(db.String(100), nullable=True, index=True)  # 代理商
    farmer = db.Column(db.String(100), nullable=True, index=True)  # 农户
    phone = db.Column(db.String(20), nullable=True, index=True)  # 手机号码
    address = db.Column(db.Text, nullable=True)  # 地址
    salesperson = db.Column(db.String(100), nullable=True, index=True)  # 业务员
    survey_status = db.Column(db.String(50), nullable=True, index=True)  # 踏勘状态
    component_count = db.Column(db.Integer, nullable=True)  # 组件数
    notes = db.Column(db.Text, nullable=True)  # 备注
    
    # 系统字段
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联
    creator = relationship('User', foreign_keys=[created_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'brand': self.brand,
            'agent': self.agent,
            'farmer': self.farmer,
            'phone': self.phone,
            'address': self.address,
            'salesperson': self.salesperson,
            'survey_status': self.survey_status,
            'component_count': self.component_count,
            'notes': self.notes,
            'created_by': self.creator.username if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<ProjectData {self.id}: {self.farmer}>'