from flask import Blueprint, request, jsonify
from sqlalchemy import or_, and_
from app import db
from app.models import User, ProjectData
from app.auth import token_required

bp = Blueprint('data', __name__)

def check_permission(user, permission):
    """检查用户权限"""
    if not user or not user.role:
        return False
    return getattr(user.role, permission, False)

@bp.route('/', methods=['GET'])
@token_required
def get_data():
    try:
        user = request.current_user
        
        if not check_permission(user, 'can_view'):
            return jsonify({'error': '没有查看权限'}), 403
        
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '', type=str)
        
        # 构建查询
        query = ProjectData.query
        
        # 搜索功能
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    ProjectData.brand.ilike(search_term),
                    ProjectData.agent.ilike(search_term),
                    ProjectData.farmer.ilike(search_term),
                    ProjectData.phone.ilike(search_term),
                    ProjectData.address.ilike(search_term),
                    ProjectData.salesperson.ilike(search_term),
                    ProjectData.survey_status.ilike(search_term),
                    ProjectData.notes.ilike(search_term)
                )
            )
        
        # 排序
        query = query.order_by(ProjectData.created_at.desc())
        
        # 分页
        pagination = query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'data': [item.to_dict() for item in pagination.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取数据失败: {str(e)}'}), 500

@bp.route('/', methods=['POST'])
@token_required
def create_data():
    try:
        user = request.current_user
        
        if not check_permission(user, 'can_create'):
            return jsonify({'error': '没有创建权限'}), 403
        
        data = request.get_json()
        if not data:
            return jsonify({'error': '请提供数据'}), 400
        
        # 创建新记录
        new_record = ProjectData(
            brand=data.get('brand'),
            agent=data.get('agent'),
            farmer=data.get('farmer'),
            phone=data.get('phone'),
            address=data.get('address'),
            salesperson=data.get('salesperson'),
            survey_status=data.get('survey_status'),
            component_count=data.get('component_count'),
            notes=data.get('notes'),
            created_by=user.id
        )
        
        db.session.add(new_record)
        db.session.commit()
        
        return jsonify({
            'message': '数据创建成功',
            'data': new_record.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'创建数据失败: {str(e)}'}), 500

@bp.route('/<int:data_id>', methods=['PUT'])
@token_required
def update_data(data_id):
    try:
        user = request.current_user
        
        if not check_permission(user, 'can_edit'):
            return jsonify({'error': '没有编辑权限'}), 403
        
        record = ProjectData.query.get_or_404(data_id)
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请提供数据'}), 400
        
        # 更新字段
        fields_to_update = [
            'brand', 'agent', 'farmer', 'phone', 'address',
            'salesperson', 'survey_status', 'component_count', 'notes'
        ]
        
        for field in fields_to_update:
            if field in data:
                setattr(record, field, data[field])
        
        db.session.commit()
        
        return jsonify({
            'message': '数据更新成功',
            'data': record.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新数据失败: {str(e)}'}), 500

@bp.route('/<int:data_id>', methods=['DELETE'])
@token_required
def delete_data(data_id):
    try:
        user = request.current_user
        
        if not check_permission(user, 'can_delete'):
            return jsonify({'error': '没有删除权限'}), 403
        
        record = ProjectData.query.get_or_404(data_id)
        
        db.session.delete(record)
        db.session.commit()
        
        return jsonify({'message': '数据删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除数据失败: {str(e)}'}), 500

@bp.route('/<int:data_id>', methods=['GET'])
@token_required
def get_data_by_id(data_id):
    try:
        user = request.current_user
        
        if not check_permission(user, 'can_view'):
            return jsonify({'error': '没有查看权限'}), 403
        
        record = ProjectData.query.get_or_404(data_id)
        
        return jsonify({'data': record.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': f'获取数据失败: {str(e)}'}), 500