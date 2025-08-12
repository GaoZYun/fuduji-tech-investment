from flask import Blueprint, request, jsonify, session
from app import db
from app.models import User, Role
import secrets
import hashlib
from functools import wraps

bp = Blueprint('auth', __name__)

# 简单的token存储（生产环境应使用Redis等）
active_tokens = {}

def generate_token(user_id):
    """生成访问令牌"""
    token = secrets.token_urlsafe(32)
    active_tokens[token] = user_id
    return token

def verify_token(token):
    """验证访问令牌"""
    return active_tokens.get(token)

def token_required(f):
    """需要token的装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if token and token.startswith('Bearer '):
            token = token.split(' ')[1]
            user_id = verify_token(token)
            if user_id:
                user = User.query.get(user_id)
                if user and user.is_active:
                    request.current_user = user
                    return f(*args, **kwargs)
        
        return jsonify({'error': '需要身份验证'}), 401
    return decorated

@bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'error': '用户名和密码不能为空'}), 400
        
        # 检查用户是否已存在
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': '用户名已存在'}), 400
        
        # 获取或创建默认角色
        default_role = Role.query.filter_by(name='普通用户').first()
        if not default_role:
            default_role = Role(
                name='普通用户',
                description='默认用户角色',
                can_view=True,
                can_create=True,
                can_edit=True
            )
            db.session.add(default_role)
            db.session.commit()
        
        # 创建新用户
        user = User(
            username=data['username'],
            email=data.get('email'),
            role_id=default_role.id
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'message': '注册成功', 'user': user.to_dict()}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'注册失败: {str(e)}'}), 500

@bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'error': '用户名和密码不能为空'}), 400
        
        user = User.query.filter_by(username=data['username']).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({'error': '用户名或密码错误'}), 401
        
        if not user.is_active:
            return jsonify({'error': '账户已被禁用'}), 401
        
        # 创建访问令牌
        access_token = generate_token(user.id)
        
        return jsonify({
            'message': '登录成功',
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'登录失败: {str(e)}'}), 500

@bp.route('/user', methods=['GET'])
@token_required
def get_user():
    try:
        user = request.current_user
        user_data = user.to_dict()
        
        # 添加权限信息
        if user.role:
            user_data['permissions'] = {
                'can_view': user.role.can_view,
                'can_create': user.role.can_create,
                'can_edit': user.role.can_edit,
                'can_delete': user.role.can_delete,
                'can_export': user.role.can_export,
                'can_manage_users': user.role.can_manage_users
            }
        else:
            user_data['permissions'] = {}
            
        return jsonify(user_data), 200
    except Exception as e:
        return jsonify({'error': f'获取用户信息失败: {str(e)}'}), 500

@bp.route('/profile', methods=['GET'])
@token_required
def get_profile():
    try:
        return jsonify({'user': request.current_user.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': f'获取用户信息失败: {str(e)}'}), 500

@bp.route('/change-password', methods=['PUT'])
@token_required
def change_password():
    try:
        user = request.current_user
        data = request.get_json()
        
        if not data.get('old_password') or not data.get('new_password'):
            return jsonify({'error': '原密码和新密码不能为空'}), 400
        
        if not user.check_password(data['old_password']):
            return jsonify({'error': '原密码错误'}), 400
        
        user.set_password(data['new_password'])
        db.session.commit()
        
        return jsonify({'message': '密码修改成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'密码修改失败: {str(e)}'}), 500

@bp.route('/logout', methods=['POST'])
@token_required
def logout():
    try:
        # 移除token
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if token in active_tokens:
            del active_tokens[token]
        
        return jsonify({'message': '退出登录成功'}), 200
    except Exception as e:
        return jsonify({'error': f'退出登录失败: {str(e)}'}), 500