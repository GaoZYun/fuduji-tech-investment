from app import create_app, db
from app.models import User, Role, ProjectData
from flask_migrate import upgrade
import os

app = create_app()

def init_database():
    """初始化数据库和基础数据"""
    with app.app_context():
        # 创建表
        db.create_all()
        
        # 创建默认角色
        if not Role.query.first():
            # 管理员角色
            admin_role = Role(
                name='管理员',
                description='系统管理员，拥有所有权限',
                can_view=True,
                can_create=True,
                can_edit=True,
                can_delete=True,
                can_export=True,
                can_manage_users=True
            )
            
            # 普通用户角色
            user_role = Role(
                name='普通用户',
                description='普通用户，可以查看和编辑数据',
                can_view=True,
                can_create=True,
                can_edit=True,
                can_delete=False,
                can_export=True,
                can_manage_users=False
            )
            
            # 只读用户角色
            readonly_role = Role(
                name='只读用户',
                description='只能查看数据',
                can_view=True,
                can_create=False,
                can_edit=False,
                can_delete=False,
                can_export=False,
                can_manage_users=False
            )
            
            db.session.add_all([admin_role, user_role, readonly_role])
            db.session.commit()
            
            # 创建默认管理员用户
            admin_user = User(
                username='admin',
                email='admin@example.com',
                role_id=admin_role.id
            )
            admin_user.set_password('admin123')
            
            db.session.add(admin_user)
            db.session.commit()
            
            print("数据库初始化完成！")
            print("默认管理员账户: admin / admin123")
        else:
            print("数据库已存在，跳过初始化")

if __name__ == '__main__':
    # 检查是否需要初始化数据库
    if not os.path.exists('app.db'):
        print("初始化数据库...")
        init_database()
    
    app.run(debug=True, host='127.0.0.1', port=5000)