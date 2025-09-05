from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import (
    Column,
    BigInteger,
    Integer,
    String,
    Text,
    create_engine
)
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class TaskMetadataModel(Base):
    """
    ORM model for the `dim_task_metadata` table.
    """
    __tablename__ = 'dim_task_metadata'
    __table_args__ = {
        'mysql_charset': 'utf8mb4',
        'mysql_collate': 'utf8mb4_unicode_ci'
    }

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    dorado_task_id = Column(BigInteger)
    project_id = Column(Integer)
    project_name = Column(String(255))
    dorado_task_id0 = Column(BigInteger)
    dorado_task_name = Column(String(255))
    task_url = Column(String(512))
    task_status = Column(Integer)
    task_status_name = Column(String(64))
    task_owner = Column(String(255))
    task_type_name = Column(String(64))
    task_priority_name = Column(String(32))
    task_schedule_status = Column(String(64))
    queue_region = Column(String(32))
    queue_dc = Column(String(32))
    queue_name = Column(String(255))
    queue = Column(String(255))
    schedule_type_name = Column(String(64))
    task_level = Column(String(64))
    table_owner = Column(String(255))
    table_owner_org_name_20 = Column(String(255))
    table_owner_org_name_30 = Column(String(255))
    table_fullname_list = Column(Text)
    reader_store_region = Column(String(64))
    reader_cluster = Column(String(255))
    reader_topic = Column(String(255))
    writer_db = Column(String(255))
    writer_tbl = Column(String(255))

    def __repr__(self):
        return (
            f"<TaskMetadataModel(id={self.id}, dorado_task_id={self.dorado_task_id}, "
            f"project_name='{self.project_name}')>"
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
    new_meta = TaskMetadataModel(
        dorado_task_id=105426723,
        project_id=521,
        project_name='#VALUE!',
        dorado_task_id0=105426723,
        dorado_task_name='dwd_prm_point_user_multapp_df',
        task_url='https://dataleap-va.tiktok-row.net/dorado/development/node/105426723?groupName=i18n&project=i18n_521',
        task_status=2,
        task_status_name='上线且开启',
        task_owner='mengfansheng.start',
        task_type_name='hsql',
        task_priority_name='D2',
        task_schedule_status='正常调度',
        queue_region='va',
        queue_dc='virtual',
        queue_name='root.virtual_data_ecom_dw_all',
        queue='root.virtual_data_ecom_dw_all',
        schedule_type_name='周期调度',
        task_level='DWD层',
        table_owner='mengfansheng.start',
        table_owner_org_name_20='基建数仓｜Infrastructure',
        table_owner_org_name_30='基建数仓｜Infrastructure>营销域｜',
        table_fullname_list='["ecom.dwd_prm_point_user_multapp_df"]',
        reader_store_region=None,
        reader_cluster=None,
        reader_topic=None,
        writer_db=None,
        writer_tbl=None
    )
    session.add(new_meta)
    session.commit()
    print(f"Created id={new_meta.id}")

    # --- Read ---
    fetched = session.query(TaskMetadataModel).get(new_meta.id)
    print("Read record:", fetched)

    # --- Update ---
    fetched.project_name = 'new_project'
    session.commit()
    updated = session.query(TaskMetadataModel).get(new_meta.id)
    print("Updated record:", updated)

    # --- Delete ---
    session.delete(updated)
    session.commit()
    deleted = session.query(TaskMetadataModel).get(new_meta.id)
    print("Deleted record (should be None):", deleted)

    session.close()