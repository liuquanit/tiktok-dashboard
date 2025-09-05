from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import (
    Column, BigInteger, String, Boolean, Text, TIMESTAMP, create_engine, func
)
from sqlalchemy.orm import sessionmaker
from typing import Any, Dict, Optional

# 导入原始数据
from project_dashboard.data.sample import dorado_sg_api_instance_log_xxxx

Base = declarative_base()

def flatten_dict(
    d: Dict[str, Any],
    prefix: str = '',
    max_depth: int = 1,
    _depth: int = 1,
    _out: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    将嵌套字典扁平化至指定层级：
    - max_depth: 最多展开到第几层，超过深度的 dict 转为字符串存储
    - 默认只解析到1层，将 data 中字段提升到顶层
    """
    if _out is None:
        _out = {}
    for key, value in d.items():
        new_key = f"{prefix}{key}" if prefix else key
        if isinstance(value, dict) and _depth < max_depth:
            flatten_dict(value, f"{new_key}_", max_depth, _depth + 1, _out)
        else:
            if isinstance(value, dict):
                # 超过层级，dict 转字符串
                _out[new_key] = str(value)
            elif isinstance(value, str):
                _out[new_key] = value[:100]
            else:
                _out[new_key] = value
    return _out

class DoradoInstanceLogModel(Base):
    __tablename__ = 'ods_dorado_instance_log'
    __table_args__ = {
        'mysql_charset': 'utf8mb4',
        'mysql_collate': 'utf8mb4_unicode_ci'
    }

    autoid     = Column(BigInteger, primary_key=True, autoincrement=True)
    logDeleted = Column(Boolean)
    logEnd     = Column(Boolean)
    logSplit   = Column(Boolean)
    logContent = Column(Text)
    scrollKey = Column(String(255))
    logProfileVO = Column(String(255))
    update_time = Column(
        TIMESTAMP,
        nullable=False,
        server_default=func.current_timestamp(),
        server_onupdate=func.current_timestamp()
    )

    @classmethod
    def from_dict(cls, item: Dict[str, Any], max_depth: int = 1) -> 'DoradoInstanceLogModel':
        """
        将扁平化字典转换为模型实例
        """
        flat = flatten_dict(item, max_depth=max_depth)
        return cls(**flat)

if __name__ == '__main__':
    # 数据库连接
    DATABASE_URI = 'mysql+pymysql://root:root*123#ABC@localhost:3306/dashboard?charset=utf8mb4'
    engine = create_engine(DATABASE_URI, echo=True)
    Session = sessionmaker(bind=engine)
    session = Session()

    # 创建表（如不存在）
    Base.metadata.create_all(engine)

    # 扁平化原始数据到1层
    flat = flatten_dict(dorado_sg_api_instance_log_xxxx.get("data", {}), max_depth=1)

    # 转换为模型并插入
    record = DoradoInstanceLogModel.from_dict(flat)
    session.add(record)
    session.commit()
    print(f"Inserted autoid={record.autoid}")
