import os
import ast
from typing import Any, Optional, List, Dict



class JsonFileUtil:
    """JSON 文件追加写入工具类（按文本格式追加，非标准JSON数组格式）"""

@staticmethod
def append_to_json_file(
        file_path: str,
        data: Any,
        encoding: str = "utf-8"
) -> Optional[bool]:
    """
    追加数据到指定 JSON 文件（文本格式追加，非标准JSON结构）

    Args:
        file_path: 文件完整路径（如 "../../file/va_sg_task.json"）
        data: 待写入的数据（支持任意可转为字符串的类型，如列表、字典等）
        encoding: 文件编码，默认 "utf-8"

    Returns:
        成功返回 True，失败返回 None
    """
    try:
        # 检查文件是否存在
        file_exists = os.path.exists(file_path)

        # 检查父目录是否存在，不存在则创建
        parent_dir = os.path.dirname(file_path)
        if not os.path.exists(parent_dir):
            os.makedirs(parent_dir, exist_ok=True)
            print(f"已自动创建父目录：{parent_dir}")

        # 以追加模式打开文件并写入数据
        with open(file_path, "a", encoding=encoding) as f:
            if not file_exists:
                print("无此文件，将创建新文件并写入数据\n")
            # 将数据转为字符串后写入
            f.write(str(data))
            # 可选：每条数据后换行，提升可读性（根据需求决定是否保留）
            # f.write(str(data) + "\n")

        print(f"数据已成功追加到文件：{file_path}")
        return True

    except PermissionError:
        print(f"错误：无权限操作文件 {file_path}，请检查文件权限")
    except UnicodeEncodeError:
        print(f"错误：编码 {encoding} 无法处理数据中的特殊字符")
    except Exception as e:
        print(f"写入文件时发生未知错误：{str(e)}")

    return None

@staticmethod
def read_file(
        file_path: str,
        encoding: str = "utf-8",
        strip_lines: bool = True
) -> Optional[List[str]]:
    """
    读取文件内容

    Args:
        file_path: 文件完整路径
        encoding: 文件编码，默认 "utf-8"
        strip_lines: 是否去除每行首尾空白，默认True

    Returns:
        成功返回字符串
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(file_path):
            print(f"文件不存在：{file_path}")
            return None

        # 读取文件内容
        with open(file_path, "r", encoding=encoding) as f:
            lines = f.readlines()
        return lines
    except Exception as e:
        print(f"读取文件错误：{str(e)}")
        return None

@staticmethod
def read_as_dicts(
        file_path: str,
        encoding: str = "utf-8"
) -> Optional[List[Dict]]:
    """
    读取文件内容并解析为字典列表

    Args:
        file_path: 文件完整路径
        encoding: 文件编码，默认 "utf-8"

    Returns:
        成功返回字典列表，失败返回 None
    """
    try:
        # 先读取文本内容
        lines = read_file(file_path, encoding=encoding)
        if not lines:
            return None

        # 解析每行内容为字典
        dicts_list = {}

        for line_num, line in enumerate(lines, 1):
            if not line:  # 跳过空行
                continue

            try:
                # 使用ast.literal_eval安全解析字符串为Python对象

                data = ast.literal_eval(line)

                if isinstance(data, (dict, list)):
                    dicts_list.append(data)
                else:
                    print(f"第 {line_num} 行不是字典或列表类型，已跳过")
            except (SyntaxError, ValueError) as e:
                print(f"解析第 {line_num} 行失败：{str(e)}，已跳过")

        print(f"成功解析 {len(dicts_list)} 条数据为字典/列表")
        return dicts_list

    except Exception as e:
        print(f"解析为字典列表时出错：{str(e)}")
        return None

# ------------------- 使用示例 -------------------
if __name__ == "__main__":
    # 1. 定义文件路径和测试数据
    test_file_path = "../../file/va_sg_task.json"
    test_fission_list = [
        {"id": 1, "task": "数据收集", "status": "未完成"},
        {"id": 2, "task": "模型训练", "status": "进行中"}
    ]

    # 2. 调用工具类写入数据
    JsonFileUtil.append_to_json_file(
        file_path=test_file_path,
        data=test_fission_list
    )