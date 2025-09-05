def format_sql_fields(raw_line: str) -> str:
    """
    将原始的5个字段字符串格式化为带标题和百分比的指定格式

    :param raw_line: 包含5个字段的原始字符串（字段间用任意空格分隔）
    :return: 格式化后的字符串，包含标题行和数据行
    """
    # 1. 解析原始字符串，提取5个字段
    import re
    # 用正则表达式分割任意数量的空格，获取5个字段
    fields = re.split(r'\s+', raw_line.strip())
    if len(fields) != 5:
        raise ValueError("原始字符串必须包含5个字段")

    # 2. 定义标题
    headers = [
        "SQL-A行数",
        "SQL-B行数",
        "行数差值百分比（基于SQL-A）",
        "SQL-A中匹配上的行数占比",
        "SQL-B中匹配上的行数占比"
    ]

    # 3. 处理数据字段：后三个添加百分号
    data_fields = fields[:2] + [f"{f}%" for f in fields[2:]]

    # 4. 定义各列的固定宽度（根据标题和内容长度优化）
    # 可根据实际需求调整宽度数值
    column_widths = [12, 12, 28, 26, 26]

    # 5. 格式化标题行和数据行（左对齐，填充空格）
    formatted_headers = [header.ljust(width) for header, width in zip(headers, column_widths)]
    formatted_data = [data.ljust(width) for data, width in zip(data_fields, column_widths)]

    # 6. 拼接成最终字符串
    header_line = "".join(formatted_headers)
    data_line = "".join(formatted_data)

    return f"{header_line}\n{data_line}"


# 示例用法
if __name__ == "__main__":
    # 原始输入字符串
    raw_input = "187,182      187,182       0.0000                   100.0000               100.0000"

    # 格式化输出
    result = format_sql_fields(raw_input)
    print(result)
    # 输出：
    # SQL-A行数    SQL-B行数    行数差值百分比（基于SQL-A）      SQL-A中匹配上的行数占比        SQL-B中匹配上的行数占比
    # 187,182      187,182      0.0000%                       100.0000%                    100.0000%
