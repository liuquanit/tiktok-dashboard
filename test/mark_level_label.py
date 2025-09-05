import concurrent
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from impl.core import HttpClient
from impl.handlers import FissionApiV2SetTagHandler
from impl.core import BaseApiHandler, HttpClient
from impl.registry import get_handler

class MarkLevel:
    def __init__(self):
        self.http= HttpClient()

    def get_task_level_mapping(self,file_path, sheet_name=None):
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
            required_columns = ["task_id", "new_level"]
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

    def handle_set_method(self,item):
        level = "层级-"+str(item['new_level'])
        tag_input = {"name": level, "assetId": item['task_id'],
                             "sourceRegion": "US_EAST",
                             "targetRegion": "SINGAPORE_CENTRAL",
                             "businessLineId": 4}
        tag_result = get_handler("fission_api_v2_set_tag", http=self.http).process(tag_input)
        if tag_result['message'] == 'success':
            print("success")
        else:
            print(tag_result['message'])


    def handle_delete_set_method(self,item):
        level = "层级-" + str(item['new_level'])
        tag_input = {"name": level, "assetId": str(item['task_id']),
                     "sourceRegion": "US_EAST",
                     "targetRegion": "SINGAPORE_CENTRAL",
                     "businessLineId": 4}
        tag_list = get_handler("fission_api_v2_tag_list", http=self.http).process(tag_input)
        if tag_list and len(tag_list) > 0:
            print("tag 存在")
            exists = any(tag['name'] == level for tag in tag_list)
            if exists:
                print("存在，不需要操作 最好检查下有没有以前的标签")
                for tag in tag_list:
                    if tag['name'] in ('层级-0','层级-1','层级-2','层级-3','层级-4','层级-5','层级-6','层级-7','层级-8','层级-9') and tag['name'] != level:
                        # 做删除操作
                        print("deleting ")
                        delete_item = {'assetId': tag['task_id'], 'id': tag['id']}
                        del_status = get_handler("fission_api_v2_del_tag", http=self.http).process(delete_item)
                        print(del_status)
            else:
                print("不存在")
                # 需要检查下 fission 的标签是否存在，如果存在需要删除的
                for tag in tag_list:
                    if tag['name'] in ('层级-0','层级-1','层级-2','层级-3','层级-4','层级-5','层级-6','层级-7','层级-8','层级-9'):
                        # 做删除操作
                        print("deleting ")
                        delete_item = {'assetId': item['task_id'], 'id': tag['id']}
                        del_status = get_handler("fission_api_v2_del_tag", http=self.http).process(delete_item)
                        print(del_status)
                # 不存在要检查存在的删除后，做insert
                tag_result = get_handler("fission_api_v2_set_tag", http=self.http).process(tag_input)
                if tag_result['message'] == 'success':
                    print("success")
                else:
                    print(tag_result['message'])
                    # exit(-1)
        else:
            print("tag 不存在 可以直接插入 inserting")
            tag_result = get_handler("fission_api_v2_set_tag", http=self.http).process(tag_input)
            if tag_result['message'] == 'success':
                print("success")
            else:
                print(tag_result['message'])


def multi_thread_handle(task_level_list, max_workers=5):
    """
    多线程处理任务列表

    参数:
        task_level_list: 任务列表
        max_workers: 最大线程数，根据任务量和系统性能调整
    """
    # 方法1：使用线程池（推荐，更易控制线程数量）
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # 为每个item提交一个处理任务
        executor.map(M.handle_delete_set_method, task_level_list)

    # 方法2：手动创建线程（适用于简单场景）
    # threads = []
    # for item in task_level_list:
    #     # 创建线程，指定要执行的函数和参数
    #     thread = threading.Thread(target=M.handle_delete_set_method, args=(item,))
    #     threads.append(thread)
    #     thread.start()  # 启动线程
    #
    # # 等待所有线程执行完毕
    # for thread in threads:
    #     thread.join()
# 使用示例
if __name__ == "__main__":

    M=MarkLevel()
    excel_file = "C:\\work\\debug_error_list\\fission_level_label.xlsx"  # 替换为你的Excel文件路径
    sheet_name = "level2"  # 可选：指定工作表名称

    # 获取映射列表
    task_level_list = M.get_task_level_mapping(excel_file, sheet_name)

    multi_thread_handle(task_level_list, max_workers=10)



    #
    # print("task_id与level的映射列表：")
    # for item in task_level_list:
    #     M.handle_delete_set_method(item)
    #
    # print(f"\n总记录数：{len(task_level_list)}")
    #
    #
    # with ThreadPoolExecutor(max_workers=20) as executor:
    #     # 为每个item提交一个处理任务
    #     executor.map(M.handle_delete_set_method, task_level_list)