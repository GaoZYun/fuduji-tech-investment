from flask import Blueprint, request, jsonify, make_response
from app import db
from app.models import User, ProjectData, Role
from flask_login import login_user, logout_user, login_required, current_user
from functools import wraps
import openpyxl
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors

bp = Blueprint('main', __name__, url_prefix='/api')

def permission_required(permission):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or not getattr(current_user.role, permission, False):
                return jsonify({'message': 'Permission denied'}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    if 'username' not in data or 'password' not in data:
        return jsonify({'message': 'Must include username and password fields'}), 400
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'User already exists'}), 400

    user = User(username=data['username'])
    user.set_password(data['password'])

    # Assign a default role - assumes a 'User' role with id=1 exists
    # A better approach would be to create default roles on app startup
    default_role = Role.query.filter_by(name='User').first()
    if not default_role:
        default_role = Role(name='User', can_view=True)
        db.session.add(default_role)
        db.session.commit()
    user.role = default_role

    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User registered successfully'}), 201

@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    user = User.query.filter_by(username=data.get('username')).first()
    if user is None or not user.check_password(data.get('password')):
        return jsonify({'message': 'Invalid username or password'}), 401
    login_user(user, remember=True)
    return jsonify({'message': 'Logged in successfully'})

@bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logged out successfully'})

@bp.route('/data', methods=['GET'])
@login_required
@permission_required('can_view')
def get_data():
    query = ProjectData.query
    search = request.args.get('search')
    if search:
        # Simple search across multiple fields
        search_term = f"%{search}%"
        query = query.filter(
            db.or_(
                ProjectData.brand.ilike(search_term),
                ProjectData.agent.ilike(search_term),
                ProjectData.farmer.ilike(search_term),
                ProjectData.phone_number.ilike(search_term),
                ProjectData.address.ilike(search_term),
                ProjectData.salesperson.ilike(search_term),
                ProjectData.survey_status.ilike(search_term)
            )
        )

    data = [item.to_dict() for item in query.all()]
    return jsonify(data)

@bp.route('/data', methods=['POST'])
@login_required
@permission_required('can_edit')
def create_data():
    data = request.get_json() or {}
    new_data = ProjectData(
        brand=data.get('brand'),
        agent=data.get('agent'),
        farmer=data.get('farmer'),
        phone_number=data.get('phone_number'),
        address=data.get('address'),
        salesperson=data.get('salesperson'),
        survey_status=data.get('survey_status'),
        component_count=data.get('component_count'),
        notes=data.get('notes')
    )
    db.session.add(new_data)
    db.session.commit()
    return jsonify(new_data.to_dict()), 201

@bp.route('/data/<int:id>', methods=['PUT'])
@login_required
@permission_required('can_edit')
def update_data(id):
    data_item = ProjectData.query.get_or_404(id)
    data = request.get_json() or {}
    for field in ['brand', 'agent', 'farmer', 'phone_number', 'address', 'salesperson', 'survey_status', 'component_count', 'notes']:
        if field in data:
            setattr(data_item, field, data[field])
    db.session.commit()
    return jsonify(data_item.to_dict())

@bp.route('/data/<int:id>', methods=['DELETE'])
@login_required
@permission_required('can_delete')
def delete_data(id):
    data_item = ProjectData.query.get_or_404(id)
    db.session.delete(data_item)
    db.session.commit()
    return jsonify({'message': 'Data deleted successfully'})

@bp.route('/export/excel')
@login_required
@permission_required('can_export')
def export_excel():
    # This should export the currently filtered data, which requires passing search params
    # For simplicity, this exports all data for now.
    data = ProjectData.query.all()

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Project Data"

    headers = ["ID", "Brand", "Agent", "Farmer", "Phone Number", "Address", "Salesperson", "Survey Status", "Component Count", "Notes"]
    sheet.append(headers)

    for item in data:
        sheet.append([
            item.id, item.brand, item.agent, item.farmer, item.phone_number,
            item.address, item.salesperson, item.survey_status,
            item.component_count, item.notes
        ])

    # In-memory response
    from io import BytesIO
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    response = make_response(output.read())
    response.headers['Content-Disposition'] = 'attachment; filename=project_data.xlsx'
    response.headers['Content-type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    return response

@bp.route('/export/pdf')
@login_required
@permission_required('can_export')
def export_pdf():
    data = ProjectData.query.all()

    from io import BytesIO
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter)

    headers = ["ID", "Brand", "Agent", "Farmer", "Phone", "Address", "Salesperson", "Survey", "Count", "Notes"]
    table_data = [headers]
    for item in data:
        table_data.append([
            str(item.id), item.brand, item.agent, item.farmer, item.phone_number,
            item.address, item.salesperson, item.survey_status,
            str(item.component_count), item.notes
        ])

    table = Table(table_data)
    style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ])
    table.setStyle(style)

    elements = [table]
    doc.build(elements)
    output.seek(0)

    response = make_response(output.read())
    response.headers['Content-Disposition'] = 'attachment; filename=project_data.pdf'
    response.headers['Content-type'] = 'application/pdf'
    return response
