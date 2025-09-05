import re
from typing import List, Dict


def extract_all_permission_errors(log_text: str) -> List[Dict[str, str]]:
    """
    从日志文本中提取所有类型的权限错误信息，包括IAM、Kafka、Hive和Doris

    参数:
        log_text: 包含各种权限错误的日志文本

    返回:
        字典列表，包含提取的任务和权限信息
    """
    # 正则表达式模式：同时匹配所有提供的权限错误格式
    pattern = r'''
        (?:online\s+(?:stream\s+)?task):(\d+)\s+failed,
        \s+(?:msg:任务:\s*([\w\[\]_]+(?:\s*[\w\[\]_]+)*)\s*|message\[([\w.]+)\])
        (?:用户\[([\w.]+)\]|)\s*
        (?:没有读\[([\w_]+)\]的iam权限|
        无kafka\s+cluster\[([\w_]+)\],topic\[([\w_]+)\]的读权限|
        无([A-Za-z]+)表写权限,?(?:\s*集群\[([\w_]+)\],)?\s*库\[([\w_]+)\],\s*表\[([\w_]+)\])
    '''
    # 使用VERBOSE标志忽略正则中的空格和注释，增强可读性
    matches = re.findall(pattern, log_text, re.VERBOSE)

    # 转换为结构化数据
    result = []
    for match in matches:
        # 解析匹配结果
        task_id = match[0]
        task_name = match[1] if match[1] else None
        user = match[2] if match[2] else match[3]  # 处理两种用户格式
        error_type = None
        details = {}

        # 判断错误类型并提取对应信息
        if match[4]:  # IAM权限错误
            error_type = "IAM权限"
            details = {"resource": match[4], "permission": "读"}
        elif match[5] and match[6]:  # Kafka权限错误
            error_type = "Kafka权限"
            details = {"cluster": match[5], "topic": match[6], "permission": "读"}
        elif match[7]:  # Hive/Doris权限错误
            error_type = f"{match[7]}表权限"
            details = {
                "cluster": match[8] or None,
                "database": match[9],
                "table": match[10],
                "permission": "写"
            }

        result.append({
            "task_id": task_id,
            "task_name": task_name,
            "user": user,
            "error_type": error_type,
            "details": details
        })

    return result


# 使用示例
if __name__ == "__main__":
    log_data = """online task:304601002 failed, msg:任务: app_cc_video_insp_hashtag_ranking[hive2doris] Ignore reader Hive check in SQL mode;用户[zhangbaijia.35]无Doris表写权限, 集群[doris_ecom_dw_ext1_my], 库[ecom], 表[app_cc_video_insp_hashtag_ranking], 请申请写权限后再上线"""

    errors = extract_all_permission_errors(log_data)

    print("所有权限错误详情：")
    for i, error in enumerate(errors, 1):
        print(f"\n错误 {i}:")
        print(f"任务ID: {error['task_id']}")
        if error['task_name']:
            print(f"任务名称: {error['task_name']}")
        print(f"用户: {error['user']}")
        print(f"错误类型: {error['error_type']}")
        print("详细信息:")
        for key, value in error['details'].items():
            if value is not None:
                print(f"  - {key}: {value}")
