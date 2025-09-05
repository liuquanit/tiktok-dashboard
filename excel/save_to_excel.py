import ast

import openpyxl
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from typing import List, Dict, Optional


def str_to_dict(s: str) -> Optional[Dict]:
    """将字典字符串安全转换为 Python 字典"""
    try:
        return ast.literal_eval(s)
    except (SyntaxError, ValueError) as e:
        print(f"解析失败: {s[:50]}... 错误: {e}")
        return None


def save_dict_list_to_excel_strict_order(
        sheet_name: str,
        data_str_list: List[str],
        excel_path: str
) -> None:
    """
    严格按字典原始键顺序保存数据到 Excel，表头和数据顺序与原字典一致

    :param sheet_name: 工作表名称
    :param data_str_list: 包含字典字符串的列表
    :param excel_path: 保存路径
    """
    # 1. 解析字典字符串列表，过滤无效数据
    data_list = [d for d in (str_to_dict(s) for s in data_str_list) if d is not None]
    if not data_list:
        print("无有效数据可保存")
        return

    # 2. 获取表头（使用第一个有效字典的键顺序作为标准）
    headers = list(data_list[0].keys())
    print(f"表头顺序: {headers}")

    # 3. 创建 Excel 工作簿和工作表
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name

    # 4. 写入表头并设置样式
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")

    # 5. 写入数据行（严格按表头顺序填充，缺失字段留空）
    for row_idx, data in enumerate(data_list, 2):  # 从第2行开始
        for col_idx, header in enumerate(headers, 1):
            value = data.get(header)
            # 处理嵌套字典（格式化显示）
            if isinstance(value, dict):
                cell_value = str(value).replace("{", "{\n").replace("}", "\n}").replace(", ", ",\n")
            else:
                cell_value = value
            ws.cell(row=row_idx, column=col_idx).value = cell_value
    # 设置固定行高（包括表头行和数据行）
    total_rows = len(data_list) + 1  # 表头行 + 数据行数
    for row in range(1, total_rows + 1):
        ws.row_dimensions[row].height = 20
    # 6. 调整列宽（根据表头长度自适应）
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[chr(64 + col)].width = max(15, len(headers[col - 1]) * 1.5)  # 最小15

    # 7. 保存文件
    wb.save(excel_path)
    print(f"数据已按原始顺序保存到 {excel_path}，工作表: {sheet_name}")




def save_dict_to_excel_strict_order(
        sheet_name: str,
        data_str_list: List[dict],
        excel_path: str
) -> None:
    """
    严格按字典原始键顺序保存数据到 Excel，表头和数据顺序与原字典一致

    :param sheet_name: 工作表名称
    :param data_str_list: 包含字典字符串的列表
    :param excel_path: 保存路径
    """
    # 1. 解析字典字符串列表，过滤无效数据
    if not data_str_list:
        print("无有效数据可保存")
        return

    # 2. 获取表头（使用第一个有效字典的键顺序作为标准）
    headers = list(data_str_list[0].keys())
    print(f"表头顺序: {headers}")

    try:
        # 尝试打开现有文件
        wb = openpyxl.load_workbook(excel_path)
    except FileNotFoundError:
        # 如果文件不存在，创建新工作簿
        wb = openpyxl.Workbook()

    # 如果sheet已存在则删除，准备写入新数据
    if sheet_name in wb.sheetnames:
        del wb[sheet_name]

    # 创建新的sheet
    ws = wb.create_sheet(title=sheet_name)

    # 3. 创建 Excel 工作簿和工作表
    # wb = Workbook()
    # ws = wb.active
    # ws.title = sheet_name

    # 4. 写入表头并设置样式
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")

    # 5. 写入数据行（严格按表头顺序填充，缺失字段留空）
    for row_idx, data in enumerate(data_str_list, 2):  # 从第2行开始
        for col_idx, header in enumerate(headers, 1):
            value = data.get(header)
            # 处理嵌套字典（格式化显示）
            if isinstance(value, dict):
                cell_value = str(value).replace("{", "{\n").replace("}", "\n}").replace(", ", ",\n")
            else:
                cell_value = value
            ws.cell(row=row_idx, column=col_idx).value = cell_value
    # 设置固定行高（包括表头行和数据行）
    total_rows = len(data_str_list) + 1  # 表头行 + 数据行数
    for row in range(1, total_rows + 1):
        ws.row_dimensions[row].height = 20
    # 6. 调整列宽（根据表头长度自适应）
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[chr(64 + col)].width = max(15, len(headers[col - 1]) * 1.5)  # 最小15

    # 7. 保存文件
    wb.save(excel_path)
    print(f"数据已按原始顺序保存到 {excel_path}，工作表: {sheet_name}")


def get_column_as_set(file_path, column_name, sheet_name=None):
    """
    读取Excel文件中指定工作表的特定列，返回该列值的集合（自动去重）

    参数:
        file_path: Excel文件路径
        column_name: 要提取的列名
        sheet_name: 工作表名称，默认为第一个工作表

    返回:
        包含列值的集合，如果列不存在或发生错误则返回空集合
    """
    try:
        # 读取Excel文件
        df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')

        # 检查指定列是否存在
        if column_name not in df.columns:
            print(f"错误：工作表中不存在 '{column_name}' 列")
            return set()

        # 提取列值，去除空值，转换为集合（自动去重）
        column_values = df[column_name].dropna().tolist()
        value_set = set(column_values)

        return value_set

    except FileNotFoundError:
        print(f"错误：文件 '{file_path}' 未找到")
        return set()
    except Exception as e:
        print(f"发生错误：{str(e)}")
        return set()

# ------------------------------
# 示例使用
# ------------------------------
if __name__ == "__main__":
    # 原始数据列表（字典字符串）
    data_str_list = [
        "{'id': 1870754875, 'taskTimeFormat': '2025-08-01 16:00', 'name': 'spark-db2hive-logistic_dp__ldp_mst_eta', 'statusAlias': 'failed', 'status': 5}",
        "{'id': 1870755096, 'taskTimeFormat': '2025-08-01 16:00', 'name': 'spark-db2hive-logistic_dp__ldp_mst_eta_premium', 'statusAlias': 'failed', 'status': 5}",
        # ... 你的完整数据列表
    ]

    # 调用方法保存（严格按字典顺序）
    save_dict_list_to_excel_strict_order(
        sheet_name="任务日志_原始顺序",
        data_str_list=data_str_list,
        excel_path="task_logs_strict_order.xlsx"
    )