from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from contextlib import contextmanager

class DBPool:
    """
    SQLAlchemy database connection pool utility class.
    """
    def __init__(
        self,
        #uri: str = 'mysql+pymysql://root:root*123#ABC@localhost:3306/dashboard?charset=utf8mb4',
        uri: str = 'mysql+pymysql://root:root*123#ABC@10.37.11.79:3306/dashboard?charset=utf8mb4',
        pool_size: int = 5,
        max_overflow: int = 10,
        pool_recycle: int = 3600,
        pool_pre_ping: bool = True
    ):
        # 创建 engine，含连接池配置
        self.engine = create_engine(
            uri,
            pool_size=pool_size,
            max_overflow=max_overflow,
            pool_recycle=pool_recycle,
            pool_pre_ping=pool_pre_ping,
            echo=False
        )
        # 创建 Session 工厂
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine,
            expire_on_commit = False
        )
        # 使用 scoped_session 保证线程安全
        self.Session = scoped_session(self.SessionLocal)

    def get_session(self):
        """
        获取一个新的 Session 实例。
        调用者需手动关闭或使用 session_scope。
        """
        return self.Session()

    def remove_session(self):
        """
        移除当前线程/协程中的 Session。
        通常在请求结束后调用。
        """
        self.Session.remove()

    @contextmanager
    def session_scope(self):
        """
        提供一个事务性作用域的 Session，用于快速增删改查，
        会自动提交或回滚。
        """
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            self.remove_session()


# 单例模式，方便全局导入
db_pool = DBPool()
get_db_session = db_pool.get_session
session_scope = db_pool.session_scope
remove_db_session = db_pool.remove_session


# ---------------------- 使用示例 ----------------------
# 示例 1：使用 session_scope 自动提交/回滚
# from db_pool import session_scope
#
# with session_scope() as session:
#     # 执行增删改查
#     user = User(name='Alice')
#     session.add(user)
#     # commit 在上下文退出时自动执行

# 示例 2：手动获取和关闭 Session
# from db_pool import get_db_session, remove_db_session
#
# session = get_db_session()
# try:
#     result = session.query(User).filter_by(id=1).first()
#     print(result)
# finally:
#     remove_db_session()

# 示例 3：适配非 ORM 查询
# session = get_db_session()\#
# try:
#     rows = session.execute('SELECT * FROM ods_dorado_instance_log').fetchall()
#     for row in rows:
#         print(row)
# finally:
#     remove_db_session()
