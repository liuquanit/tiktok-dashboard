import abc
import json
import logging
from typing import TypeVar, Generic, Dict
import requests
from typing import Any, Dict, Optional
import  re

from typing import List

def flatten_nested_list(data: List[Dict], list_field: str) -> List[Dict]:
    """
    通用方法：将列表中每个字典的指定嵌套列表字段展平

    :param data: 原始数据列表，每个元素是包含嵌套列表的字典
    :param list_field: 需要展开的嵌套列表字段名称（如 'address'）
    :return: 展平后的字典列表
    """
    result = []
    for item in data:
        # 提取非列表字段（排除需要展开的list_field）
        base_fields = {k: v for k, v in item.items() if k != list_field}

        # 获取需要展开的列表（如果字段不存在或不是列表，按空列表处理）
        nested_list = item.get(list_field, [])
        if not isinstance(nested_list, list):
            nested_list = [nested_list]  # 若不是列表，包装成单元素列表

        # 遍历嵌套列表，合并基础字段和列表元素
        for nested_item in nested_list:
            # 确保nested_item是字典（如果不是，包装成字典）
            if not isinstance(nested_item, dict):
                nested_item = {'value': nested_item}

            # 合并基础字段和嵌套项字段
            flattened = {**base_fields, **nested_item}
            result.append(flattened)

    return result


def format_fields_from_dict(data_dict: dict) -> str:
    """
    从包含5个元素的字典中按顺序提取值，格式化输出指定格式

    :param data_dict: 包含5个键值对的字典，键必须为：
                     'sql_a_rows', 'sql_b_rows', 'diff_percent', 'sql_a_match_ratio', 'sql_b_match_ratio'
    :return: 格式化后的字符串，包含标题行和数据行
    """
    # 定义字段顺序和对应标题
    field_order = [
        ('table_line_old', 'SQL-A行数'),
        ('table_line_new', 'SQL-B行数'),
        ('line_diff_perc', '行数差值百分比（基于SQL-A）'),
        ('matched_line', '主键匹配上的总行数'),
        ('matched_line_old_perc', 'SQL-A中匹配上的行数占比'),
        ('matched_line_new_perc', 'SQL-B中匹配上的行数占比')
    ]

    # 验证字典键是否完整
    missing_keys = [key for key, _ in field_order if key not in data_dict]
    if missing_keys:
        raise ValueError(f"字典缺少必要的键：{missing_keys}")

    # 按顺序提取值
    values = [str(data_dict[key]) for key, _ in field_order]

    # 处理数据：后三个字段添加百分号
    processed_values = values[:2] + [f"{v}%" for v in values[2:]]

    # 提取标题
    headers = [title for _, title in field_order]

    # 计算每列宽度（标题和数据的最大长度）
    column_widths = [max(len(h), len(v)) for h, v in zip(headers, processed_values)]

    # 格式化标题和数据（左对齐）
    formatted_headers = [h.ljust(w) for h, w in zip(headers, column_widths)]
    formatted_data = [v.ljust(w) for v, w in zip(processed_values, column_widths)]

    # 拼接结果（字段间用两个空格分隔）
    header_line = "  ".join(formatted_headers)
    data_line = "  ".join(formatted_data)

    return f"{header_line}\n{data_line}"


def extract_error_logs(spark_log_str: str) -> str:
    """
    从Spark日志字符串中提取包含error或failed的日志行，返回带换行的拼接字符串

    :param spark_log_str: 字符串类型的Spark日志
    :return: 所有错误日志行拼接的字符串（每行用换行符分隔）
    """
    if not spark_log_str:
        return ""

    # 正则表达式：不区分大小写匹配包含error或failed的行
    # 按行分割并保留换行符，确保原始格式
    lines = spark_log_str.split('\n')

    # 筛选包含关键字的行
    error_lines = []
    pattern = re.compile(r'(error|exception|Caused by)', re.IGNORECASE)
    for line in lines:
        if pattern.search(line):
            error_lines.append(line.rstrip('\r'))  # 移除可能的回车符，避免重复换行

    # 用换行符拼接所有错误行
    return '\n'.join(error_lines)


def extract_errors_with_context(log_str: str, context_lines: int = 10) -> str:
    """
    从Spark日志中提取错误信息（包含ERROR、FATAL、Exception、fail）及前后上下文

    :param log_str: 原始Spark日志字符串
    :param context_lines: 错误前后保留的行数，默认10行
    :return: 包含错误及上下文的拼接字符串，保留换行格式
    """
    # 1. 按行分割日志，保留原始行号（从1开始）
    log_lines = log_str.split('\n')
    total_lines = len(log_lines)
    if total_lines == 0:
        return "日志内容为空"

    # 2. 定义错误关键词模式（不区分大小写）
    error_pattern = re.compile(r'(error|fatal|exception|Caused by)', re.IGNORECASE)

    # 3. 找出所有包含错误关键词的行号
    error_line_numbers = []
    for line_num in range(total_lines):
        if error_pattern.search(log_lines[line_num]):
            error_line_numbers.append(line_num)  # 记录0-based行号

    # 4. 提取每个错误的上下文（去重处理，避免重叠上下文重复提取）
    processed_ranges = []
    error_blocks: List[str] = []

    for error_line in error_line_numbers:
        # 计算上下文范围（确保不越界）
        start_line = max(0, error_line - 1)
        end_line = min(total_lines - 1, error_line + context_lines)

        # 检查是否与已处理范围重叠，避免重复提取
        overlap = False
        for (s, e) in processed_ranges:
            if not (end_line < s or start_line > e):
                overlap = True
                break
        if overlap:
            continue

        # 标记为已处理
        processed_ranges.append((start_line, end_line))

        # 提取上下文并添加行号标识
        block: List[str] = []
        block.append(f"===== 错误位置：原始行号 {error_line + 1} 开始 =====")  # 转换为1-based行号
        for line_num in range(start_line, end_line + 1):
            # 行号+1转换为1-based，方便与原始日志对应
            block.append(f"{line_num + 1}: {log_lines[line_num]}")
        block.append(f"===== 错误位置：原始行号 {error_line + 1} 结束 =====\n")

        error_blocks.append('\n'.join(block))

    # 5. 拼接所有错误块
    if not error_blocks:
        return "未找到错误信息"
    return '\n'.join(error_blocks)


def extract_keys(original_dict, desired_keys):
    """
    从原字典中提取指定的key，组成新字典返回

    :param original_dict: 原字典
    :param desired_keys: 需要提取的key列表
    :return: 包含指定key的新字典
    """
    new_dict = {}
    for key in desired_keys:
        # 检查key是否存在于原字典中，避免KeyError
        if key in original_dict:
            new_dict[key] = original_dict[key]
        # 可选：如果希望不存在的key有默认值，可以添加else分支
        # else:
        #     new_dict[key] = None  # 或其他默认值
    return new_dict


def extract_keys_instance(original_dict, desired_keys):
    """
    从原字典中提取指定的key，组成新字典返回

    :param original_dict: 原字典
    :param desired_keys: 需要提取的key列表
    :return: 包含指定key的新字典
    """
    new_dict = {}
    for key in desired_keys:
        # 检查key是否存在于原字典中，避免KeyError
        if key in original_dict:
            new_dict[key] = original_dict[key]
        # 可选：如果希望不存在的key有默认值，可以添加else分支
        # else:
        #     new_dict[key] = None  # 或其他默认值
    return new_dict


def flatten_dict(
    d: Dict[str, Any],
    max_depth: Optional[int] = None,
    prefix: str = '',
    _depth: int = 1,
    _out: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    将嵌套字典扁平化，键名由各层级 key 用下划线拼接而成。
    - max_depth: 最多展开到第几层（1 表示只取顶层，不展开任何子 dict；None 表示无限制展开）
    - 如果到达 max_depth 且值仍是 dict，则将该 dict 转为字符串存储。
    """
    if _out is None:
        _out = {}

    for key, value in d.items():
        new_key = f"{prefix}{key}" if prefix else key

        # 如果当前值是 dict
        if isinstance(value, dict):
            # 深度未超过 max_depth 则继续递归
            if max_depth is None or _depth < max_depth:
                flatten_dict(
                    value,
                    prefix=f"{new_key}_",
                    max_depth=max_depth,
                    _depth=_depth + 1,
                    _out=_out
                )
            else:
                # 达到 max_depth，将 dict 转为字符串存储
                _out[new_key] = str(value)
        else:
            # 普通类型或字符串：按原逻辑处理
            if isinstance(value, str):
                _out[new_key] = value[:10000]      # 截取前 10000 字符
            elif value is None:
                _out[new_key] = value
            else:
                _out[new_key] = str(value)

    return _out
