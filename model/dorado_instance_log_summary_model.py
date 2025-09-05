from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import (
    Column, BigInteger, Integer, String, Text, DateTime, func, create_engine
)
from sqlalchemy.orm import sessionmaker
from typing import Any, Dict, Optional

# 原始数据入口
from project_dashboard.data.sample import dorado_sg_api_instance_log_summary_xxxx

Base = declarative_base()

def flatten_dict(
    d: Dict[str, Any],
    prefix: str = '',
    max_depth: int = 3,
    _depth: int = 1,
    _out: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    将嵌套字典扁平化至指定层级：
    - max_depth: 最多展开到第几层，超过深度的 dict 转为字符串存储
    """
    if _out is None:
        _out = {}
    for key, value in d.items():
        new_key = f"{prefix}{key}" if prefix else key
        if isinstance(value, dict) and _depth < max_depth:
            flatten_dict(value, f"{new_key}_", max_depth, _depth + 1, _out)
        else:
            if isinstance(value, dict):
                _out[new_key] = str(value)
            elif isinstance(value, str):
                _out[new_key] = value[:100]
            else:
                _out[new_key] = str(value)
    return _out

class DoradoInstanceLogSummaryModel(Base):
    __tablename__ = 'ods_dorado_instance_log_summary'
    __table_args__ = {
        'mysql_charset': 'utf8mb4',
        'mysql_collate': 'utf8mb4_unicode_ci'
    }

    autoid                    = Column(BigInteger, primary_key=True, autoincrement=True)
    exception             = Column(Text)
    mantaDetail           = Column(Text)
    trackingUrls          = Column(Text)
    trackingErrorMessage  = Column(String(255))
    trackingUrlsWithType  = Column(Text)
    instanceDTSInfo       = Column(String(255))
    offlineSuggestion     = Column(String(255))
    slowDiagnosis         = Column(String(255))
    description           = Column(String(255))
    pendingQueueOrQuotaDesc = Column(String(255))
    id                    = Column(BigInteger)
    statusDescCode        = Column(Integer)
    instanceStatusProgressVO = Column(String(255))
    notice                = Column(String(255))
    update_time           = Column(
                              DateTime,
                              nullable=False,
                              server_default=func.current_timestamp(),
                              server_onupdate=func.current_timestamp()
                            )

    @classmethod
    def from_dict(cls, item: Dict[str, Any], max_depth: int = 1) -> 'DoradoInstanceLogSummaryModel':
        """
        扁平化单条记录并生成模型实例
        """
        # 解析 data 字段内的字典
        data_dict = item.get('data', {})
        flat = flatten_dict(data_dict, max_depth=max_depth)
        return cls(**flat)

if __name__ == '__main__':
    # 数据库连接串
    DATABASE_URI = 'mysql+pymysql://root:root*123#ABC@localhost:3306/dashboard?charset=utf8mb4'
    engine = create_engine(DATABASE_URI, echo=True)
    Session = sessionmaker(bind=engine)
    session = Session()

    # 创建表
    Base.metadata.create_all(engine)

    # 读取 API 字典数据
    items = dorado_sg_api_instance_log_summary_xxxx.get('data', {})
    if not items:
        print("没有可插入的数据")

    # 单条写入测试
    model_obj = DoradoInstanceLogSummaryModel.from_dict(dorado_sg_api_instance_log_summary_xxxx)
    session.add(model_obj)
    session.commit()
    print(f"已插入 1 条记录到 ods_dorado_instance_log_summary，主键 id={model_obj.id}")
