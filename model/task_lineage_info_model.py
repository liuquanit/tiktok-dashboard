from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import (
    Column, BigInteger, Integer, Text, Date, String,
    create_engine, func
)
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()

class TaskLineageInfoModel(Base):
    """
    ORM model for the `dim_task_lineage_info` table.
    """
    __tablename__ = 'dim_task_lineage_info'
    __table_args__ = {
        'mysql_charset': 'utf8mb4',
        'mysql_collate': 'utf8mb4_unicode_ci'
    }

    id                         = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键，自增')
    project_id                 = Column(BigInteger, nullable=True, comment='项目 ID')
    task_id                    = Column(BigInteger, nullable=True, comment='任务 ID')
    direct_successor_task_ids  = Column(Text, nullable=True, comment='直接后续任务 ID 列表')
    direct_predecessor_task_ids= Column(Text, nullable=True, comment='直接前置任务 ID 列表')
    level                      = Column(Integer, nullable=True, comment='层级')
    date                       = Column(Date, nullable=True, comment='日期')
    region                     = Column(String(64), nullable=True, comment='区域')

    def __repr__(self):
        return (
            f"<TaskLineageInfoModel(id={self.id}, project_id={self.project_id}, task_id={self.task_id}, level={self.level}, date={self.date}, region='{self.region}')>"
        )

if __name__ == '__main__':
    # 数据库连接配置
    DATABASE_URI = 'mysql+pymysql://root:root*123#ABC@localhost:3306/dashboard?charset=utf8mb4'
    engine = create_engine(DATABASE_URI, echo=True)
    Session = sessionmaker(bind=engine)
    session = Session()

    # 创建表（如果不存在）
    Base.metadata.create_all(engine)

    # --- Create ---
    # 示例 CSV 数据："3377","105585166","[105266084]","[105584989]","1","20250504","va"
    sample_date = datetime.strptime('20250504', '%Y%m%d').date()
    new_record = TaskLineageInfoModel(
        project_id=3377,
        task_id=105585166,
        direct_successor_task_ids='[105266084]',
        direct_predecessor_task_ids='[105584989]',
        level=1,
        date=sample_date,
        region='va'
    )
    session.add(new_record)
    session.commit()
    print(f"Created record id={new_record.id}")

    # --- Read ---
    fetched = session.query(TaskLineageInfoModel).get(new_record.id)
    print("Read record:", fetched)

    # --- Update ---
    fetched.level = 2
    session.commit()
    updated = session.query(TaskLineageInfoModel).get(new_record.id)
    print("Updated record:", updated)

    # --- Delete ---
    session.delete(updated)
    session.commit()
    deleted = session.query(TaskLineageInfoModel).get(new_record.id)
    print("Deleted record (should be None):", deleted)

    session.close()