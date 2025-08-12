from flask import Blueprint, request, jsonify, make_response
from app.auth import token_required
from sqlalchemy import or_
from io import BytesIO
import openpyxl
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import os

from app import db
from app.models import User, ProjectData

bp = Blueprint('export', __name__)

def check_export_permission(user):
    """检查导出权限"""
    if not user or not user.role:
        return False
    return user.role.can_export

@bp.route('/excel', methods=['GET'])
@token_required
def export_excel():
    try:
        user = request.current_user
        
        if not check_export_permission(user):
            return jsonify({'error': '没有导出权限'}), 403
        
        # 获取查询参数
        search = request.args.get('search', '', type=str)
        
        # 构建查询
        query = ProjectData.query
        
        # 应用搜索过滤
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
        
        # 获取数据
        data = query.order_by(ProjectData.created_at.desc()).all()
        
        # 创建Excel工作簿
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "项目数据"
        
        # 设置表头
        headers = [
            '编号', '品牌', '代理商', '农户', '手机号码', '地址',
            '业务员', '踏勘状态', '组件数', '备注', '创建人', '创建时间'
        ]
        sheet.append(headers)
        
        # 设置表头样式
        for col_num, header in enumerate(headers, 1):
            cell = sheet.cell(row=1, column=col_num)
            cell.font = openpyxl.styles.Font(bold=True)
            cell.fill = openpyxl.styles.PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        
        # 添加数据行
        for record in data:
            row = [
                record.id,
                record.brand or '',
                record.agent or '',
                record.farmer or '',
                record.phone or '',
                record.address or '',
                record.salesperson or '',
                record.survey_status or '',
                record.component_count or 0,
                record.notes or '',
                record.creator.username if record.creator else '',
                record.created_at.strftime('%Y-%m-%d %H:%M:%S') if record.created_at else ''
            ]
            sheet.append(row)
        
        # 调整列宽
        for column in sheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            sheet.column_dimensions[column_letter].width = adjusted_width
        
        # 保存到内存
        output = BytesIO()
        workbook.save(output)
        output.seek(0)
        
        # 创建响应
        response = make_response(output.read())
        response.headers['Content-Disposition'] = 'attachment; filename=project_data.xlsx'
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        
        return response
        
    except Exception as e:
        return jsonify({'error': f'导出Excel失败: {str(e)}'}), 500

def register_chinese_fonts():
    """注册中文字体"""
    try:
        # 注册内置的Unicode CID字体
        pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
        return 'STSong-Light'
    except:
        try:
            # 尝试注册系统字体
            from reportlab.pdfbase.ttfonts import TTFont
            import platform
            
            system = platform.system()
            font_path = None
            
            # macOS
            if system == 'Darwin':
                font_paths = [
                    '/System/Library/Fonts/PingFang.ttc',
                    '/System/Library/Fonts/Helvetica.ttc',
                    '/Library/Fonts/Arial Unicode.ttf'
                ]
            # Windows
            elif system == 'Windows':
                font_paths = [
                    'C:/Windows/Fonts/simsun.ttc',
                    'C:/Windows/Fonts/msyh.ttc',
                    'C:/Windows/Fonts/arial.ttf'
                ]
            # Linux
            else:
                font_paths = [
                    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                    '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
                ]
            
            for path in font_paths:
                if os.path.exists(path):
                    pdfmetrics.registerFont(TTFont('ChineseFont', path))
                    return 'ChineseFont'
                    
        except Exception as e:
            print(f"字体注册失败: {e}")
            
        # 如果都失败了，使用默认字体
        return 'Helvetica'

@bp.route('/pdf', methods=['GET'])
@token_required
def export_pdf():
    try:
        user = request.current_user
        
        if not check_export_permission(user):
            return jsonify({'error': '没有导出权限'}), 403
        
        # 注册中文字体
        font_name = register_chinese_fonts()
        
        # 获取查询参数
        search = request.args.get('search', '', type=str)
        
        # 构建查询
        query = ProjectData.query
        
        # 应用搜索过滤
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
        
        # 获取数据
        data = query.order_by(ProjectData.created_at.desc()).all()
        
        # 创建PDF
        output = BytesIO()
        doc = SimpleDocTemplate(
            output, 
            pagesize=A4,
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=18
        )
        
        # 创建样式
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'ChineseTitle',
            parent=styles['Title'],
            fontName=font_name,
            fontSize=16,
            alignment=1,  # 居中
            spaceAfter=20
        )
        
        # 标题
        elements = []
        title = Paragraph("光伏项目数据报表", title_style)
        elements.append(title)
        elements.append(Spacer(1, 12))
        
        # 准备表格数据
        table_data = []
        
        # 表头
        headers = [
            '编号', '品牌', '代理商', '农户', '手机号', 
            '业务员', '踏勘状态', '组件数', '创建时间'
        ]
        table_data.append(headers)
        
        # 数据行
        for record in data:
            row = [
                str(record.id),
                record.brand or '-',
                record.agent or '-',
                record.farmer or '-',
                record.phone or '-',
                record.salesperson or '-',
                record.survey_status or '-',
                str(record.component_count or 0),
                record.created_at.strftime('%Y-%m-%d') if record.created_at else '-'
            ]
            table_data.append(row)
        
        # 创建表格
        table = Table(table_data, colWidths=[40, 60, 60, 60, 70, 50, 60, 50, 70])
        
        # 设置表格样式
        style = TableStyle([
            # 表头样式
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), font_name),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            
            # 数据行样式
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('FONTNAME', (0, 1), (-1, -1), font_name),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 3),
            ('RIGHTPADDING', (0, 0), (-1, -1), 3),
            ('TOPPADDING', (0, 1), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
            
            # 交替行颜色
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8F9FA')]),
        ])
        
        table.setStyle(style)
        elements.append(table)
        
        # 构建PDF
        doc.build(elements)
        output.seek(0)
        
        # 创建响应
        response = make_response(output.read())
        response.headers['Content-Disposition'] = 'attachment; filename=project_data.pdf'
        response.headers['Content-Type'] = 'application/pdf'
        
        return response
        
    except Exception as e:
        return jsonify({'error': f'导出PDF失败: {str(e)}'}), 500