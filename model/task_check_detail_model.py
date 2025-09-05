from flask import Flask
from flask_sqlalchemy import SQLAlchemy
# from sqlalchemy import SQLAlchemy

from common.extensions import db

class TaskCheckDetailModel(db.Model):
    __tablename__ = 'task_check_detail'
    __table_args__ = (
        {'comment':'任务及处理表',
         'mysql_charset':'utf8mb4',
         'mysql_collate':'utf8mb4_unicode_ci'}
    )

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True, comment='主键，自增')
    task_id = db.Column(db.Integer, nullable=False, comment='任务ID')
    task_name = db.Column(db.String(255), nullable=False, comment='任务名称')
    target_task_id = db.Column(db.Integer, comment='目标机房任务ID')
    is_locked = db.Column(db.Integer, comment='任务锁定状态:1-锁定,0-未锁定')
    is_pushed_owner = db.Column(db.Integer, comment='是否转交owner:1-已转交,0-未转交')
    acceptance_status = db.Column(db.String(64), comment='验收状态')
    father_task_status = db.Column(db.String(128), comment='父节点任务状态')
    father_task_detail = db.Column(db.Text, comment='上游依赖任务详情')
    reason_explanation = db.Column(db.String(256), comment='原因说明')
    detailed_reason = db.Column(db.Text, comment='详细原因')
    downstream_count = db.Column(db.Integer, comment='下游影响数')
    owner_name = db.Column(db.String(100), comment='任务owner名称')
    owner_team = db.Column(db.String(100), comment='任务owner所在team')
    fission_progress = db.Column(db.String(64), comment='fission迁移进度')
    fission_status = db.Column(db.String(64), comment='fission迁移状态')
    fission_exception = db.Column(db.String(64), comment='fission无法搬迁异常场景')
    fission_level = db.Column(db.Integer, comment='依赖层级')
    manta_last_instance_id = db.Column(db.Integer, comment='manta对比实例ID')
    manta_compare_progress = db.Column(db.String(64), comment='Manta比对进度')
    acceptance_priority = db.Column(db.String(8), comment='验收优先级')
    task_priority = db.Column(db.String(8), comment='任务优先级')
    task_type = db.Column(db.String(64), comment='任务类型')
    extend_flag = db.Column(db.String(128), comment='扩展标记')
    completion_time = db.Column(db.DateTime, comment='验收完成时间')
    assigned_user = db.Column(db.String(64), comment='当前处理人')
    assigned_user_type = db.Column(db.String(64), comment='处理人分类：BPO,Owner,Coordinator,Other')
    user_locked= db.Column(db.Integer, comment='用户锁定状态:1-锁定,0-待锁定认领')
    assigned_time = db.Column(db.DateTime, comment='指派时间')
    last_operator = db.Column(db.String(64), comment='最后操作人')
    operate_time = db.Column(db.DateTime, comment='记录最后一次操作时间')
    operator_desc = db.Column(db.Text, comment='操作说明')
    update_time = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp(),
        server_onupdate=db.func.current_timestamp(),
        comment='数据更新时间'
    )

# 如果需要在独立脚本中创建表，取消下面注释并执行此脚本
# if __name__ == '__main__':
#     with app.app_context():
#         db.create_all()
#         print('数据库表已创建（如不存在）')
