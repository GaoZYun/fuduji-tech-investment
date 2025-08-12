#!/usr/bin/env python3
"""
生成100条光伏项目测试数据
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, ProjectData, Role
import random
from faker import Faker
from faker.providers import BaseProvider

# 创建中文faker
fake = Faker('zh_CN')

# 自定义光伏项目相关数据提供者
class SolarProvider(BaseProvider):
    """光伏项目相关数据提供者"""
    
    # 光伏品牌
    brands = [
        '隆基绿能', '晶科能源', '天合光能', '晶澳科技', '阿特斯',
        '东方日升', '正泰新能', '通威股份', '协鑫科技', '英利绿色',
        '比亚迪', '汉能控股', '中来股份', '爱旭股份', '海泰新能',
        '展宇新能', '尚德电力', '中环股份', '锦浪科技', '固德威'
    ]
    
    # 代理商公司
    agents = [
        '阳光新能源科技有限公司', '绿能光伏工程有限公司', '华能新能源开发公司',
        '中电光伏科技集团', '正泰太阳能有限公司', '晶科能源代理商',
        '天合光能销售公司', '协鑫新能源工程公司', '隆基绿能代理中心',
        '比亚迪新能源销售部', '汉能薄膜发电集团', '英利绿色能源代理',
        '阿特斯阳光电力', '东方日升新能源', '通威太阳能股份',
        '锦浪科技代理商', '固德威技术代理', '海泰新能源销售',
        '展宇光伏科技公司', '尚德电力销售中心'
    ]
    
    # 业务员姓名
    salespeople = [
        '张伟', '李娜', '王强', '刘敏', '陈杰', '杨静', '赵磊', '孙丽',
        '周勇', '吴敏', '郑强', '王芳', '冯伟', '陈静', '褚遂良', '卫青',
        '马超', '黄忠', '赵云', '关羽', '张飞', '诸葛亮', '司马懿', '曹操',
        '刘备', '孙权', '周瑜', '鲁肃', '甘宁', '太史慈', '程普', '黄盖'
    ]
    
    # 踏勘状态
    survey_statuses = ['未踏勘', '已踏勘', '不适用']
    
    def solar_brand(self):
        """随机光伏品牌"""
        return self.random_element(self.brands)
    
    def solar_agent(self):
        """随机代理商"""
        return self.random_element(self.agents)
    
    def solar_salesperson(self):
        """随机业务员"""
        return self.random_element(self.salespeople)
    
    def solar_survey_status(self):
        """随机踏勘状态"""
        return self.random_element(self.survey_statuses)

# 添加自定义提供者
fake.add_provider(SolarProvider)

def generate_test_data():
    """生成测试数据"""
    app = create_app()
    
    with app.app_context():
        print("开始生成测试数据...")
        
        # 获取admin用户
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            print("错误：找不到admin用户")
            return
        
        print(f"使用用户: {admin_user.username}")
        
        # 清空现有数据（可选）
        print("清理现有项目数据...")
        ProjectData.query.delete()
        db.session.commit()
        
        print("生成100条项目数据...")
        
        for i in range(100):
            # 生成随机的光伏项目数据
            project_data = ProjectData(
                brand=fake.solar_brand(),
                agent=fake.solar_agent(),
                farmer=fake.name(),  # 农户姓名
                phone=fake.phone_number(),  # 手机号
                address=f"{fake.city()}{fake.district()}{fake.street_name()}{fake.building_number()}号",
                salesperson=fake.solar_salesperson(),
                survey_status=fake.solar_survey_status(),
                component_count=random.randint(10, 500),  # 组件数量10-500
                notes=fake.text(max_nb_chars=200),  # 备注
                created_by=admin_user.id
            )
            
            db.session.add(project_data)
            
            # 每10条提交一次
            if (i + 1) % 10 == 0:
                db.session.commit()
                print(f"已生成 {i + 1} 条数据...")
        
        # 最终提交
        db.session.commit()
        
        # 统计结果
        total_count = ProjectData.query.count()
        print(f"\n✅ 数据生成完成！")
        print(f"📊 总计生成: {total_count} 条项目数据")
        
        # 显示统计信息
        print("\n📈 数据统计:")
        print(f"品牌数量: {ProjectData.query.distinct(ProjectData.brand).count()}")
        print(f"代理商数量: {ProjectData.query.distinct(ProjectData.agent).count()}")
        print(f"业务员数量: {ProjectData.query.distinct(ProjectData.salesperson).count()}")
        
        # 显示前5条数据样例
        print("\n📋 数据样例 (前5条):")
        sample_data = ProjectData.query.limit(5).all()
        for data in sample_data:
            print(f"  {data.id}: {data.brand} | {data.farmer} | {data.phone} | {data.survey_status}")

if __name__ == '__main__':
    generate_test_data()