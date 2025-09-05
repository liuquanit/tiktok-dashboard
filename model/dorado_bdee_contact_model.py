from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, BigInteger, Integer, String, DateTime, func, create_engine
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class DoradoBDEEContactModel(Base):
    """
    ORM model for the `dim_dorado_bdee_contact` table.
    """
    __tablename__ = 'dim_dorado_bdee_contact'
    __table_args__ = {
        'mysql_charset': 'utf8mb4',
        'mysql_collate': 'utf8mb4_unicode_ci',
        'comment': 'Dorado BDEE 联系人维表'
    }

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键，自增')
    task_id = Column(Integer, nullable=False, comment='任务id')
    dorado_task_name = Column(String(255), nullable=True, comment='Dorado 任务名称')
    project_id = Column(Integer, nullable=True, comment='项目 id')
    project_name = Column(String(255), nullable=True, comment='项目名称')
    bdee_user = Column(String(100), nullable=True, comment='BDEE 用户')
    bdee_auth_user = Column(String(100), nullable=True, comment='BDEE 授权用户')
    create_time = Column(DateTime, nullable=False, server_default=func.current_timestamp(), comment='创建时间')

    def __repr__(self):
        return (
            f"<DoradoBDEEContactModel(id={self.id}, task_id={self.task_id}, "
            f"project_name='{self.project_name}', bdee_user='{self.bdee_user}')>"
        )

if __name__ == '__main__':
    # 数据库连接及 Session 创建
    DATABASE_URI = 'mysql+pymysql://root:root*123#ABC@localhost:3306/dashboard?charset=utf8mb4'
    engine = create_engine(DATABASE_URI, echo=True)
    Session = sessionmaker(bind=engine)
    session = Session()

    # 创建表（如果不存在）
    Base.metadata.create_all(engine)

    # --- Read ---
    contact = session.query(DoradoBDEEContactModel).filter_by(task_id=104163548).first()
    print("Read record:", contact)

    # # --- Create ---
    # new_contact = DoradoBDEEContactModel(
    #     task_id=104163548,
    #     dorado_task_name='任务XYZ',
    #     project_id=2002,
    #     project_name='项目ABC',
    #     bdee_user='user123',
    #     bdee_auth_user='auth456'
    # )
    # session.add(new_contact)
    # session.commit()
    # print(f"Created record id={new_contact.id}")
    #
    # # --- Update ---
    # contact.project_name = '项目DEF'
    # session.commit()
    # updated = session.query(DoradoBDEEContactModel).get(new_contact.id)
    # print("Updated record:", updated)
    #
    # # --- Delete ---
    # session.delete(updated)
    # session.commit()
    # deleted = session.query(DoradoBDEEContactModel).get(new_contact.id)
    # print("Deleted record (should be None):", deleted)

    session.close()