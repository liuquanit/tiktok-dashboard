db_config = {
    'host': 'localhost',
    'database': 'your_database',
    'user': 'root',
    'password': 'Zzkroot123',
    'port': 3306  # 可选，默认3306
}


def insert_dict_list_to_mysql( table_name, dict_list):
    """
    将包含字典的列表按照字典键的字母顺序插入到MySQL表中

    参数:
    db_config: 数据库配置字典，包含host, database, user, password等
    table_name: 目标数据表名
    dict_list: 包含字典的列表，每个字典代表一行数据
    """
    if not dict_list:
        print("数据列表为空，无需插入")
        return False

    # 获取第一个字典的键并按字母顺序排序
    sorted_keys = sorted(dict_list[0].keys())

    # 构建SQL插入语句
    columns = ", ".join([f"`{key}`" for key in sorted_keys])  # 使用反引号处理特殊字符
    placeholders = ", ".join(["%s"] * len(sorted_keys))
    sql = f"INSERT INTO `{table_name}` ({columns}) VALUES ({placeholders})"

    # 准备要插入的数据，确保顺序与排序后的键一致
    values = []
    for item in dict_list:
        # 确保每个字典都包含所有必要的键
        row = [item.get(key) for key in sorted_keys]
        values.append(row)

    connection = None
    try:
        # 建立数据库连接
        connection = mysql.connector.connect(**db_config)
        if connection.is_connected():
            cursor = connection.cursor()

            # 执行批量插入
            cursor.executemany(sql, values)
            connection.commit()
            print(f"成功插入 {cursor.rowcount} 条记录到表 {table_name}")
            return True

    except Error as e:
        print(f"数据库操作错误: {e}")
        if connection:
            connection.rollback()
        return False
    finally:
        # 关闭数据库连接
        if connection and connection.is_connected():
            cursor.close()
            connection.close()


# 使用示例
if __name__ == "__main__":
    # 数据库配置

    # 示例数据 - 字典键顺序不一致
    data = [
        {'age': 30, 'name': 'Alice', 'email': 'alice@example.com'},
        {'email': 'bob@example.com', 'name': 'Bob', 'age': 25},
        {'name': 'Charlie', 'age': 35, 'email': 'charlie@example.com'}
    ]

    # 插入数据到users表
    insert_dict_list_to_mysql('users', data)
