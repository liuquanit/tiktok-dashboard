from sqlalchemy import SQLAlchemy
from datetime import datetime
from common.extensions import db

class TaskOperatorLogModel(db.Model):
    """
    对应 MySQL 表 `task_operator_log`
    """
    __tablename__ = 'task_operator_log'
    __table_args__ = {
        'mysql_charset': 'utf8mb4',
        'mysql_collate': 'utf8mb4_0900_ai_ci',
        'comment': '任务操作流转表'
    }

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, comment='自增主键')
    task_id = db.Column(db.Integer, nullable=True, comment='任务id')
    task_name = db.Column(db.String(255), nullable=True, comment='任务名称')
    task_stage = db.Column(db.String(255), nullable=True, comment='任务所属阶段')
    assigned_user = db.Column(db.String(255), nullable=True, comment='当前处理人')
    assigned_time = db.Column(db.DateTime, nullable=True, comment='任务指派时间')
    finish_time = db.Column(db.DateTime, nullable=True, comment='当前指派任务完成时间')
    update_time = db.Column(db.DateTime, nullable=False, server_default=db.func.current_timestamp(), server_onupdate=db.func.current_timestamp(), comment='记录最后更新时间')

    def __repr__(self):
        return (
            f"<TaskOperatorLogModel(id={self.id}, task_id={self.task_id}, "
            f"task_stage='{self.task_stage}')>"
        )


# 示例：模型文件末尾可以加入简单测试
if __name__ == '__main__':
    # 初始化 Flask 应用并绑定 db
    from flask import Flask

    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = \
        'mysql+pymysql://root:root*123#ABC@localhost:3306/dashboard?charset=utf8mb4'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    with app.app_context():
        # 创建表
        db.create_all()
        # 插入示例数据
        log = TaskOperatorLogModel(
            task_id=123,
            task_name='示例任务',
            task_stage='阶段A',
            assigned_user='userX',
            assigned_time=datetime.utcnow(),
            finish_time=datetime.utcnow()
        )
        db.session.add(log)
        db.session.commit()
        print(f'Inserted id={log.id}')
