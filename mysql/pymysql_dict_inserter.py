import pymysql
from pymysql import OperationalError, ProgrammingError

db_config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'Zzkroot123',
    'database': 'tiktok',
    'charset': 'utf8mb4',
}
def insert_dict_list(table_name, data_list):
    """
    将包含字典的列表按字典键的字母顺序插入到指定MySQL表中（使用PyMySQL）

    参数:
        table_name (str): 目标数据表名称
        data_list (list): 包含字典的列表，每个字典代表一条记录
        db_config (dict): 数据库连接配置，包含host、user、password、database等

    返回:
        bool: 插入操作是否成功
    """
    # 验证输入数据
    if not data_list:
        print("警告: 传入的数据集为空，未执行插入操作")
        return True

    if not isinstance(data_list[0], dict):
        print("错误: 数据列表中的元素必须是字典类型")
        return False

    # 对字典的键进行排序，确保插入顺序一致
    sorted_keys = sorted(data_list[0].keys())

    # 构建SQL语句
    columns = ", ".join([f"`{key}`" for key in sorted_keys])  # 处理特殊字段名
    placeholders = ", ".join(["%s"] * len(sorted_keys))
    sql = f"INSERT INTO `{table_name}` ({columns}) VALUES ({placeholders})"

    # 准备数据，确保顺序与排序后的键一致
    insert_data = []
    for item in data_list:
        # 处理可能缺少键的情况，缺失键对应的值为None
        row_data = [item.get(key) for key in sorted_keys]
        insert_data.append(row_data)

    connection = None
    try:
        # 建立数据库连接（PyMySQL的连接方式与mysql-connector略有不同）
        connection = pymysql.connect(**db_config)
        with connection.cursor() as cursor:
            # 执行批量插入
            affected_rows = cursor.executemany(sql, insert_data)
            connection.commit()
            print(f"成功插入 {affected_rows} 条记录到表 {table_name}")
            return True

    except (OperationalError, ProgrammingError) as e:
        print(f"数据库错误: {str(e)}")
        if connection:
            connection.rollback()
        return False
    finally:
        # 确保资源正确释放
        if connection and connection.open:
            connection.close()


# 使用示例
if __name__ == "__main__":
    # 数据库配置（PyMySQL同样适用这些配置项）
    db_config = {
        "host": "localhost",
        "user": "your_username",
        "password": "your_password",
        "database": "your_database",
        "port": 3306,
        "charset": "utf8mb4"  # 建议添加字符集配置，避免中文乱码
    }

    # 示例数据
    sample_data = [
        {"name": "张三", "age": 28, "email": "zhangsan@example.com"},
        {"age": 32, "email": "lisi@example.com", "name": "李四"},
        {"email": "wangwu@example.com", "name": "王五", "age": 45}
    ]

    # 调用方法插入数据到users表
    insert_dict_list("users", sample_data)
