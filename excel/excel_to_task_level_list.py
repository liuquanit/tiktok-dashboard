import pandas as pd


def get_task_level_mapping(file_path, sheet_name=None):
    """
    读取Excel中"task_id"和"level"列，返回包含映射关系的字典列表

    参数:
        file_path: Excel文件路径
        sheet_name: 工作表名称，默认为第一个工作表

    返回:
        字典列表，每个字典格式为 {"task_id": 值, "level": 值}
        若发生错误则返回空列表
    """
    try:
        # 读取Excel文件
        df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')

        # 检查所需列是否存在
        required_columns = ["task_id", "level"]
        missing_columns = [col for col in required_columns if col not in df.columns]

        if missing_columns:
            print(f"错误：工作表中缺少以下列：{', '.join(missing_columns)}")
            return []

        # 移除包含空值的行（确保task_id和level都有值）
        df_clean = df[required_columns].dropna()

        # 转换为字典列表
        result_list = df_clean.to_dict('records')

        return result_list

    except FileNotFoundError:
        print(f"错误：文件 '{file_path}' 未找到")
        return []
    except Exception as e:
        print(f"发生错误：{str(e)}")
        return []


# 使用示例
if __name__ == "__main__":
    excel_file = "D:\\work\\debug_error_list\\fission_level_label.xlsx"  # 替换为你的Excel文件路径
    sheet_name = "level"  # 可选：指定工作表名称

    # 获取映射列表
    task_level_list = get_task_level_mapping(excel_file, sheet_name)

    print("task_id与level的映射列表：")
    for item in task_level_list:
        print(item)



    print(f"\n总记录数：{len(task_level_list)}")
