from impl.core import HttpClient, BaseApiHandler
from impl.registry import get_handler
import os
import ast

from impl.handlers import FISSIONApiV2GetAllListHandler
from impl.handlers import DoradoApiV2GetPendingAcceptanceHandler
from utils.send_email_fsopen import LarkOffice


# 对比文件数据差异
def get_new_acceptance_task(scr_file, dst_file):
    if scr_file or dst_file is None:
        file_path = "fission_taskid_acceptance_pending"
        scr_file = file_path + "_new.txt"
        dst_file = file_path + ".txt"
    with open(scr_file, 'r', encoding='utf-8') as file_a:
        lines_a = {line.strip() for line in file_a if line.strip()}
    with open(dst_file, 'r', encoding='utf-8') as file_b:
        lines_b = {line.strip() for line in file_b if line.strip()}  # 排除空行
    only_in_a = lines_a - lines_b  # 仅在a中存在的行
    # only_in_b = lines_b - lines_a  # 仅在b中存在的行
    return only_in_a


# 删除历史记录
def file_remove_rename(file_path):
    scr_file = file_path + "_new.txt"
    dst_file = file_path + ".txt"
    if os.path.exists(file_path):
        # 删除文件
        os.remove(file_path)
        os.rename(scr_file, dst_file)
        print(f"文件 '{file_path}' 已成功删除")
    else:
        print(f"文件 '{file_path}' 不存在")

# 遍历数据且去重
def owner_data_distinct(only_in_a):
    result = []
    for va_task_info in sorted(only_in_a):
        va_task_info_json = ast.literal_eval(va_task_info)
        owner = va_task_info_json['asset']['owner']
        if owner not in result:
            result.append(owner)
    return result




# 验收类
class Acceptance:
    def __init__(self):
        self.http = HttpClient()

    # 已验收任务id
    def get_fission_taskid_acceptance_yes(self):
        used_list = ['id', 'migrationPlanId', 'migrationPlanName', 'name', 'owner']
        total_list = []
        json_data = {"pageNo": 1, "pageSize": 2, "businessLineId": 4, "filterByMyWorkItems": 'false',
                     "doradoTaskName": ""}
        fission_list = get_handler("fission_api_v2_get_all_list_query", http=self.http).process(json_data)

        for va_task_info in fission_list['data']['list']:
            result = {key: va_task_info[key] for key in ['asset']}
            print(result["asset"])

    # 待验收任务id
    def get_fission_taskid_acceptance_pending(self):
        used_list = ['id', 'migrationPlanId', 'migrationPlanName', 'name', 'owner']
        total_list = []
        migrationPlanIdList = [8429, 9634, 8430, 8431, 8432, 8435, 8436, 8437, 9567, 9485, 9404, 8439, 8438, 9220, 9783,
                               9782, 9570, 9546, 9461, 9455, 9785, 9601, 9569, 9472, 9788, 9789, 9577, 9575]
        # 数据的请求体
        json_data = {"pageNo": 1, "pageSize": 300, "businessLineId": 4, "filterByMyWorkItems": False,
                     "filterByNoCurrentAssignee": False,
                     "filterByNotClaimed": False, "verificationStatusList": [0],
                     "migrationPlanIdList": migrationPlanIdList}
        # 扫描为验收的作业
        fission_list = get_handler("dorado_api_v2_get_pending_acceptance_task", http=self.http).process(json_data)
        # 打开文件
        file = open("fission_taskid_acceptance_pending_new.txt", 'w', encoding='utf-8')
        # 扫描字典数据的list
        for va_task_info in fission_list['data']['list']:
            result = {key: va_task_info[key] for key in ['asset']}
            file.writelines(str(result) + "\n")
        # 数据总条数

        total_size = fission_list['data']['total']
        # 单次数千条页面超时吃不消，按照页面分页处理
        while int(json_data['pageNo']) * int(json_data['pageSize']) < int(total_size):
            json_data['pageNo'] = json_data['pageNo'] + 1
            print(json_data['pageNo'])
            # 扫描为验收的作业
            fission_list = get_handler("dorado_api_v2_get_pending_acceptance_task", http=self.http).process(json_data)
            for va_task_info in fission_list['data']['list']:
                result = {key: va_task_info[key] for key in ['asset']}
                file.writelines(str(result) + "\n")
        file.close()


if __name__ == '__main__':
    Acceptance = Acceptance()
    # Acceptance.get_fission_taskid_acceptance_pending()
    get_new_acceptance_task(None, None)
