from typing import List, Dict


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


# 示例用法
if __name__ == "__main__":
    # 示例1：原始数据（name、age、address字段）
    data1 = [
        {
            'name': 'zhong',
            'age': 33,
            'address': [
                {'pos': 'china', 'location': 'shanghai'},
                {'pos': 'US', 'location': 'NEWYORK'}
            ]
        },
        {
            'name': 'messi',
            'age': 44,
            'address': [
                {'pos': 'agentina', 'location': 'SFC'},
                {'pos': 'US', 'location': 'MAIAMI'}
            ]
        }
    ]
    # 展开address字段
    print("示例1结果：")
    for item in flatten_nested_list(data1, 'address'):
        print(item)

    # 示例2：不同字段（如user、score、hobbies）
    data2 = [
        {
            'user': 'alice',
            'score': 90,
            'hobbies': [{'type': 'sports', 'name': 'tennis'}, {'type': 'art', 'name': 'painting'}]
        }
    ]
    # 展开hobbies字段
    print("\n示例2结果：")
    for item in flatten_nested_list(data2, 'hobbies'):
        print(item)
