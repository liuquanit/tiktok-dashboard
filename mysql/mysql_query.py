import pymysql
from pymysql.cursors import DictCursor
import traceback
from typing import List, Dict, Tuple, Optional, Union


class MySQLClient:
    """通用MySQL查询接口类（不依赖DBUtils）"""

    def __init__(self):
        """
        初始化数据库配置

        参数:
            db_config: 数据库配置字典，包含host, user, password, database等
        """
        db_config = {
            "host": "localhost",
            "user": "root",
            "password": "Zzkroot123",
            "database": "tiktok",
            "port": 3306,
            "charset": "utf8mb4",
            "connect_timeout": 10
        }
        self.db_config = db_config
        # 测试数据库连接
        self._test_connection()

    def _test_connection(self) -> bool:
        """测试数据库连接是否有效"""
        conn = None
        try:
            conn = self._create_connection()
            return True
        except Exception as e:
            print(f"数据库连接测试失败: {str(e)}")
            traceback.print_exc()
            return False
        finally:
            if conn:
                conn.close()

    def _create_connection(self) -> pymysql.connections.Connection:
        """创建新的数据库连接"""
        return pymysql.connect(
            cursorclass=DictCursor,
            **self.db_config
        )

    def query(self, sql: str, params: Optional[Tuple] = None, fetch_all: bool = True) -> Union[List[Dict], Dict, None]:
        """
        执行查询语句（SELECT）

        参数:
            sql: SQL查询语句
            params: SQL参数，用于参数化查询，防止SQL注入
            fetch_all: 是否返回所有结果，False则只返回第一条

        返回:
            查询结果列表或单条记录，发生错误时返回None
        """
        conn = None
        cursor = None
        try:
            conn = self._create_connection()
            cursor = conn.cursor()
            cursor.execute(sql, params or ())

            if fetch_all:
                result = cursor.fetchall()
            else:
                result = cursor.fetchone()

            return result

        except Exception as e:
            print(f"查询错误: {str(e)}")
            print(f"SQL: {sql}")
            print(f"参数: {params}")
            traceback.print_exc()
            return None

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def execute(self, sql: str, params: Optional[Tuple] = None) -> Tuple[bool, int]:
        """
        执行非查询语句（INSERT, UPDATE, DELETE等）

        参数:
            sql: SQL语句
            params: SQL参数

        返回:
            元组 (是否成功, 影响的行数)
        """
        conn = None
        cursor = None
        try:
            conn = self._create_connection()
            cursor = conn.cursor()
            affected_rows = cursor.execute(sql, params or ())
            conn.commit()
            return True, affected_rows

        except Exception as e:
            if conn:
                conn.rollback()
            print(f"执行错误: {str(e)}")
            print(f"SQL: {sql}")
            print(f"参数: {params}")
            traceback.print_exc()
            return False, 0

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def batch_execute(self, sql: str, params_list: List[Tuple]) -> Tuple[bool, int]:
        """
        批量执行非查询语句

        参数:
            sql: SQL语句
            params_list: 参数列表，每个元素是一个参数元组

        返回:
            元组 (是否成功, 影响的行数)
        """
        conn = None
        cursor = None
        try:
            conn = self._create_connection()
            cursor = conn.cursor()
            affected_rows = cursor.executemany(sql, params_list)
            conn.commit()
            return True, affected_rows

        except Exception as e:
            if conn:
                conn.rollback()
            print(f"批量执行错误: {str(e)}")
            print(f"SQL: {sql}")
            print(f"参数数量: {len(params_list)}")
            traceback.print_exc()
            return False, 0

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def get_table_columns(self, db_name: str, table_name: str) -> List[Dict]:
        """
        获取表的列信息

        参数:
            db_name: 数据库名
            table_name: 表名

        返回:
            包含列信息的列表
        """
        sql = """
              SELECT COLUMN_NAME    AS column_name, \
                     DATA_TYPE      AS data_type, \
                     IS_NULLABLE    AS is_nullable, \
                     COLUMN_DEFAULT AS column_default, \
                     COLUMN_COMMENT AS column_comment
              FROM INFORMATION_SCHEMA.COLUMNS
              WHERE TABLE_SCHEMA = %s \
                AND TABLE_NAME = %s
              ORDER BY ORDINAL_POSITION \
              """
        return self.query(sql, (db_name, table_name))


# 使用示例
if __name__ == "__main__":
    # 数据库配置


    # 创建客户端实例
    mysql_client = MySQLClient()

    try:
        # 示例1: 执行查询
        print("=== 查询示例 ===")
        sql = "SELECT * FROM sg_id_name_mapping WHERE sg_task_id is not null"
        result = mysql_client.query(sql)
        if result:
            print(f"查询到 {len(result)} 条记录")
            print("第一条记录:", result[0] if result else None)

        # # 示例2: 执行插入
        # print("\n=== 插入示例 ===")
        # insert_sql = "INSERT INTO users (name, age, email) VALUES (%s, %s, %s)"
        # success, rows = mysql_client.execute(insert_sql, ("张三", 30, "zhangsan@example.com"))
        # print(f"插入{'成功' if success else '失败'}, 影响行数: {rows}")
        #
        # # 示例3: 批量插入
        # print("\n=== 批量插入示例 ===")
        # batch_data = [
        #     ("李四", 28, "lisi@example.com"),
        #     ("王五", 35, "wangwu@example.com")
        # ]
        # success, rows = mysql_client.batch_execute(insert_sql, batch_data)
        # print(f"批量插入{'成功' if success else '失败'}, 影响行数: {rows}")
        #
        # # 示例4: 获取表结构
        # print("\n=== 表结构示例 ===")
        # columns = mysql_client.get_table_columns("your_database", "users")
        # if columns:
        #     print(f"users表包含 {len(columns)} 个字段:")
        #     for col in columns:
        #         print(f"{col['column_name']} ({col['data_type']}) - {col['column_comment']}")

    except Exception as e:
        print(f"操作失败: {str(e)}")
