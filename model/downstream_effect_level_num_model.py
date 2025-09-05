from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, BigInteger, Integer, String, DateTime, func, create_engine
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class DownstreamEffectLevelNumModel(Base):
    """
    ORM model for the `dim_downstream_effect_level_num` table.
    """
    __tablename__ = 'dim_downstream_effect_level_num'
    __table_args__ = {
        'mysql_charset': 'utf8mb4',
        'mysql_collate': 'utf8mb4_unicode_ci',
        'comment': '下游影响层级数表'
    }

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键，自增')
    asset_id = Column(BigInteger, nullable=True, comment='资产ID')
    asset_sub_type_name = Column(String(255), nullable=True, comment='资产子类型名称')
    level = Column(Integer, nullable=True, comment='影响层级')
    effect_num = Column(Integer, nullable=True, comment='影响数量')
    create_time = Column(DateTime, nullable=False, server_default=func.current_timestamp(), comment='创建时间')

    def __repr__(self):
        return (
            f"<DownstreamEffectLevelNumModel(id={self.id}, asset_id={self.asset_id}, "
            f"level={self.level}, effect_num={self.effect_num})>"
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
    record = session.query(DownstreamEffectLevelNumModel).filter_by(asset_id=100339275).first()
    print("Read record:", record)

    #
    # # --- Create ---
    # new_record = DownstreamEffectLevelNumModel(
    #     asset_id=5001,
    #     asset_sub_type_name='类型A',
    #     level=2,
    #     effect_num=123
    # )
    # session.add(new_record)
    # session.commit()
    # print(f"Created record id={new_record.id}")
    #
    # # --- Update ---
    # record.effect_num = 456
    # session.commit()
    # updated = session.query(DownstreamEffectLevelNumModel).get(new_record.id)
    # print("Updated record:", updated)
    #
    # # --- Delete ---
    # session.delete(updated)
    # session.commit()
    # deleted = session.query(DownstreamEffectLevelNumModel).get(new_record.id)
    # print("Deleted record (should be None):", deleted)

    session.close()