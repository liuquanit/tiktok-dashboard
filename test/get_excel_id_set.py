import pandas as pd


def get_id_set_from_excel(file_path, sheet_name=None):
    """
    从Excel文件中获取id列的集合

    参数:
        file_path: Excel文件路径
        sheet_name: 工作表名称，默认为第一个工作表

    返回:
        id列的集合，如果没有id列则返回空集合
    """
    try:
        # 读取Excel文件
        df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')

        # 检查是否存在'id'列（不区分大小写）
        id_column = None
        for col in df.columns:
            if str(col).lower() == 'va_task_id':
                id_column = col
                break

        if id_column is None:
            print("Excel中未找到'id'列")
            return set()

        # 提取id列的值并转换为集合（自动去重）
        id_set = set(df[id_column].dropna())  # dropna() 移除空值

        return id_set

    except FileNotFoundError:
        print(f"错误：文件 '{file_path}' 未找到")
        return set()
    except Exception as e:
        print(f"发生错误：{str(e)}")
        return set()


# 使用示例
if __name__ == "__main__":
    excel_path = "data.xlsx"  # 替换为你的Excel文件路径
    ids = get_id_set_from_excel(excel_path,20250922)

    print(f"id列的集合为：{ids}")
    print(f"集合大小：{len(ids)}")
