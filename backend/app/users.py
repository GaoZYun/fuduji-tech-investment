from flask import Blueprint, request, jsonify
from app import db
from app.models import User, Role
from app.auth import token_required

bp = Blueprint('users', __name__)

def check_admin_permission(user):
    """检查管理员权限"""
    if not user or not user.role:
        return False
    return user.role.can_manage_users

@bp.route('/', methods=['GET'])
@token_required
def get_users():
    try:
        current_user = request.current_user
        
        if not check_admin_permission(current_user):
            return jsonify({'error': '没有用户管理权限'}), 403
        
        # 获取所有用户
        users = User.query.all()
        
        return jsonify([user.to_dict() for user in users]), 200
        
    except Exception as e:
        return jsonify({'error': f'获取用户列表失败: {str(e)}'}), 500

@bp.route('/roles', methods=['GET'])
@token_required
def get_roles():
    try:
        current_user = request.current_user
        
        if not check_admin_permission(current_user):
            return jsonify({'error': '没有用户管理权限'}), 403
        
        # 获取所有角色
        roles = Role.query.all()
        
        return jsonify([role.to_dict() for role in roles]), 200
        
    except Exception as e:
        return jsonify({'error': f'获取角色列表失败: {str(e)}'}), 500

@bp.route('/roles', methods=['POST'])
@token_required
def create_role():
    try:
        current_user = request.current_user
        
        if not check_admin_permission(current_user):
            return jsonify({'error': '没有用户管理权限'}), 403
        
        data = request.get_json()
        if not data or not data.get('name'):
            return jsonify({'error': '角色名称不能为空'}), 400
        
        # 检查角色是否已存在
        if Role.query.filter_by(name=data['name']).first():
            return jsonify({'error': '角色名称已存在'}), 400
        
        # 创建新角色
        role = Role(
            name=data['name'],
            description=data.get('description', ''),
            can_view=data.get('can_view', False),
            can_create=data.get('can_create', False),
            can_edit=data.get('can_edit', False),
            can_delete=data.get('can_delete', False),
            can_export=data.get('can_export', False),
            can_manage_users=data.get('can_manage_users', False)
        )
        
        db.session.add(role)
        db.session.commit()
        
        return jsonify({
            'message': '角色创建成功',
            'role': role.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'创建角色失败: {str(e)}'}), 500

@bp.route('/roles/<int:role_id>', methods=['PUT'])
@token_required
def update_role(role_id):
    try:
        current_user = request.current_user
        
        if not check_admin_permission(current_user):
            return jsonify({'error': '没有用户管理权限'}), 403
        
        role = Role.query.get_or_404(role_id)
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请提供数据'}), 400
        
        # 更新角色信息
        if 'name' in data:
            # 检查名称是否重复
            existing_role = Role.query.filter_by(name=data['name']).first()
            if existing_role and existing_role.id != role_id:
                return jsonify({'error': '角色名称已存在'}), 400
            role.name = data['name']
        
        if 'description' in data:
            role.description = data['description']
        
        # 更新权限
        permission_fields = [
            'can_view', 'can_create', 'can_edit', 
            'can_delete', 'can_export', 'can_manage_users'
        ]
        for field in permission_fields:
            if field in data:
                setattr(role, field, data[field])
        
        db.session.commit()
        
        return jsonify({
            'message': '角色更新成功',
            'role': role.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新角色失败: {str(e)}'}), 500

@bp.route('/<int:user_id>/role', methods=['PUT'])
@token_required
def update_user_role(user_id):
    try:
        current_user = request.current_user
        current_user_id = current_user.id
        
        if not check_admin_permission(current_user):
            return jsonify({'error': '没有用户管理权限'}), 403
        
        user = User.query.get_or_404(user_id)
        data = request.get_json()
        
        if not data or 'role_id' not in data:
            return jsonify({'error': '请提供角色ID'}), 400
        
        # 验证角色是否存在
        role = Role.query.get(data['role_id'])
        if not role:
            return jsonify({'error': '角色不存在'}), 404
        
        # 不能修改自己的角色
        if user_id == current_user_id:
            return jsonify({'error': '不能修改自己的角色'}), 400
        
        user.role_id = data['role_id']
        db.session.commit()
        
        return jsonify({
            'message': '用户角色更新成功',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新用户角色失败: {str(e)}'}), 500

@bp.route('/<int:user_id>/status', methods=['PUT'])
@token_required
def update_user_status(user_id):
    try:
        current_user = request.current_user
        current_user_id = current_user.id
        
        if not check_admin_permission(current_user):
            return jsonify({'error': '没有用户管理权限'}), 403
        
        user = User.query.get_or_404(user_id)
        data = request.get_json()
        
        if not data or 'is_active' not in data:
            return jsonify({'error': '请提供用户状态'}), 400
        
        # 不能禁用自己
        if user_id == current_user_id:
            return jsonify({'error': '不能禁用自己的账户'}), 400
        
        user.is_active = data['is_active']
        db.session.commit()
        
        status_text = '启用' if user.is_active else '禁用'
        return jsonify({
            'message': f'用户已{status_text}',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新用户状态失败: {str(e)}'}), 500

@bp.route('/', methods=['POST'])
@token_required
def create_user():
    try:
        current_user = request.current_user
        
        if not check_admin_permission(current_user):
            return jsonify({'error': '没有用户管理权限'}), 403
        
        data = request.get_json()
        if not data or not data.get('username') or not data.get('password') or not data.get('role_id'):
            return jsonify({'error': '用户名、密码和角色不能为空'}), 400
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': '用户名已存在'}), 400
        
        # 验证角色是否存在
        role = Role.query.get(data['role_id'])
        if not role:
            return jsonify({'error': '角色不存在'}), 404
        
        # 创建新用户
        user = User(
            username=data['username'],
            email=data.get('email'),
            role_id=data['role_id'],
            is_active=data.get('is_active', True)
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': '用户创建成功',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'创建用户失败: {str(e)}'}), 500

@bp.route('/<int:user_id>', methods=['PUT'])
@token_required
def update_user(user_id):
    try:
        current_user = request.current_user
        
        if not check_admin_permission(current_user):
            return jsonify({'error': '没有用户管理权限'}), 403
        
        user = User.query.get_or_404(user_id)
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请提供数据'}), 400
        
        # 更新用户信息
        if 'username' in data:
            # 检查用户名是否重复
            existing_user = User.query.filter_by(username=data['username']).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'error': '用户名已存在'}), 400
            user.username = data['username']
        
        if 'email' in data:
            # 检查邮箱是否重复
            if data['email']:
                existing_user = User.query.filter_by(email=data['email']).first()
                if existing_user and existing_user.id != user_id:
                    return jsonify({'error': '邮箱已存在'}), 400
            user.email = data['email']
        
        if 'password' in data and data['password']:
            user.set_password(data['password'])
        
        if 'role_id' in data:
            # 验证角色是否存在
            role = Role.query.get(data['role_id'])
            if not role:
                return jsonify({'error': '角色不存在'}), 404
            
            # 不能修改自己的角色
            if user_id == current_user.id:
                return jsonify({'error': '不能修改自己的角色'}), 400
            
            user.role_id = data['role_id']
        
        if 'is_active' in data:
            # 不能禁用自己
            if user_id == current_user.id and not data['is_active']:
                return jsonify({'error': '不能禁用自己的账户'}), 400
            
            user.is_active = data['is_active']
        
        db.session.commit()
        
        return jsonify({
            'message': '用户信息更新成功',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新用户失败: {str(e)}'}), 500

@bp.route('/<int:user_id>', methods=['DELETE'])
@token_required
def delete_user(user_id):
    try:
        current_user = request.current_user
        
        if not check_admin_permission(current_user):
            return jsonify({'error': '没有用户管理权限'}), 403
        
        user = User.query.get_or_404(user_id)
        
        # 不能删除自己
        if user_id == current_user.id:
            return jsonify({'error': '不能删除自己的账户'}), 400
        
        # 不能删除admin用户
        if user.username == 'admin':
            return jsonify({'error': '不能删除管理员账户'}), 400
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'message': '用户删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除用户失败: {str(e)}'}), 500