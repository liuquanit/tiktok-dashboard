from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, BigInteger, String, DateTime, func, create_engine
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class UserOrgMappingModel(Base):
    """
    ORM model for the `dim_user_org_mapping` table.
    """
    __tablename__ = 'dim_user_org_mapping'
    __table_args__ = {
        'mysql_charset': 'utf8mb4',
        'mysql_collate': 'utf8mb4_unicode_ci',
        'comment': '用户与组织映射维表'
    }

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键，自增')
    asset_owner = Column(String(255), nullable=True, comment='资产Owner')
    category_first = Column(String(255), nullable=True, comment='一级分类')
    tl = Column(String(255), nullable=True, comment='TL负责人')
    category_second = Column(String(255), nullable=True, comment='二级分类')
    poc = Column(String(255), nullable=True, comment='POC联系人')
    create_time = Column(DateTime, nullable=False, server_default=func.current_timestamp(), comment='创建时间')

    def __repr__(self):
        return (
            f"<UserOrgMappingModel(id={self.id}, asset_owner='{self.asset_owner}', "
            f"category_first='{self.category_first}', poc='{self.poc}')>"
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
    mapping = session.query(UserOrgMappingModel).filter_by(asset_owner="qimingye.lionel").first()
    print("Read record:", mapping)

    # # --- Create ---
    # new_mapping = UserOrgMappingModel(
    #     asset_owner='ownerA',
    #     category_first='分类1',
    #     tl='tlUser',
    #     category_second='子分类A',
    #     poc='pocUser'
    # )
    # session.add(new_mapping)
    # session.commit()
    # print(f"Created record id={new_mapping.id}")
    #
    # # --- Update ---
    # mapping.category_second = '子分类B'
    # session.commit()
    # updated = session.query(UserOrgMappingModel).get(new_mapping.id)
    # print("Updated record:", updated)
    #
    # # --- Delete ---
    # session.delete(updated)
    # session.commit()
    # deleted = session.query(UserOrgMappingModel).get(new_mapping.id)
    # print("Deleted record (should be None):", deleted)

    session.close()
