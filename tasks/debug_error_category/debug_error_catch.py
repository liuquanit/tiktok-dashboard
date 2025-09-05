from constant import VA_TASK_LIST_ALL
from impl.core import BaseApiHandler, HttpClient
from impl.registry import get_handler
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from constant import REQEST_HEADER
from impl.handlers import DoradoApiV2DebugErrorHistoryHandler
from impl.handlers import DoradoApiV2DebugErrorHistorySummaryHandler
from impl.handlers import DoradoApiV2DebugErrorHistorySummaryHeaderHandler
from log_extract.ExtractUtil import error_class
from mysql.batch_job_mysql import BatchJobExecutor

from impl.handlers import FISSIONApiV2GetAllListHandler
from mysql.mysql_query import MySQLClient


class DebugErrorCatch:
    def __init__(self):
        self.http= HttpClient()

    def get_fission_list(self):


        total_list=[]
        json_data = {"pageNo":1,"pageSize":200,"businessLineId":4,"filterByMyWorkItems":'false',"doradoTaskName":""}
        fission_list=get_handler("fission_api_v2_get_all_list_query",http=self.http).process(json_data)
        # fission_list=self.getfission_post(json_data)
        for va_sg_task in fission_list['data']['list']:
            total_list.append(va_sg_task['asset'])
        total_size=fission_list['data']['total']
        while int(json_data['pageNo']) * int(json_data['pageSize']) < int(total_size):
            print(json_data['pageNo'])
            json_data['pageNo']=json_data['pageNo'] +1
            # fission_list = self.getfission_post(json_data)
            fission_list = get_handler("fission_api_v2_get_all_list_query", http=self.http).process(json_data)
            for va_sg_task in fission_list['data']['list']:
                total_list.append(va_sg_task['asset'])

        print(len(total_list))
        # print(total_list)
        return total_list
    def getfission_post(self,json_data:dict):
        url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/workbench/fixTab/list"
        headers = REQEST_HEADER
        json_data = json_data

        # 2. 配置会话和重试策略
        session = requests.Session()
        retries = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
        session.mount("https://", HTTPAdapter(max_retries=retries))

        # 3. 发送请求
        try:
            response = session.post(url, json=json_data, headers=headers, timeout=100)
            response.raise_for_status()
            data = response.json()
            print("请求成功：", data)
            return data
        except requests.exceptions.HTTPError as e:
            print(f"HTTP 错误：{e}")
            print("响应内容：", e.response.text)
            return {}
        except requests.exceptions.RequestException as e:
            print(f"请求异常：{e}")
            return {}



    def catch_error_by_id(self, task_dic:dict):
        return_list=[]
        json_data = {'projectId':task_dic['sg_task_id']}
        single_id_results=get_handler("dorado_api_v2_debug_error_history_query",http=self.http).process(json_data)
        # print(single_id_results)
        print(len(single_id_results))
        for single_id_result in single_id_results[:1]:
            need_dic={}
            if single_id_result['statusAlias']=='failed':
                json_data = {'id':single_id_result['id']}
                need_dic['task_id'] = task_dic['sg_task_id']
                need_dic['task_name'] = task_dic['name']
                need_dic['name']=single_id_result['name']
                summary_detail = get_handler("dorado_api_v2_debug_error_history_summary_query", http=self.http).process(json_data)
                print(summary_detail)
                need_dic['exception_reason']=summary_detail['exception']['reason']
                need_dic['exception_solution']=summary_detail['exception']['solution']
                summary_header=get_handler("dorado_api_v2_debug_error_history_summary_header_query",http=self.http).process(json_data)
                need_dic['summary_header']=str(summary_header)
                log_detail=get_handler("dorado_api_v2_debug_error_history_log_query",http=self.http).process(json_data)
                need_dic['log_detail']=log_detail
                need_dic['log_result'],need_dic['log_label']=error_class(summary_detail['exception']['reason'],log_detail,summary_detail['exception']['solution'])


                print(need_dic)
                return_list.append(need_dic)
        return return_list

if __name__ == '__main__':
    # client = DebugErrorCatch()
    #
    # client.get_fission_list()


    ##CREATE TABLE debug_error_analysis (
    #   id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT  PRIMARY KEY COMMENT '自增主键',
    #   task_id VARCHAR(20),
    #   task_name VARCHAR(200),
    #   name  VARCHAR(200),
    #   exception_reason VARCHAR(2000),
    #   exception_solution VARCHAR(2000),
    #   summary_header VARCHAR(1000),
    #   log_detail MEDIUMTEXT COMMENT '错误堆栈信息（多行堆栈跟踪）',
    #   log_result MEDIUMTEXT,
    #   log_label  VARCHAR(1000)
    # ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT 'Spark任务错误日志记录表';

    # mysql_client = MySQLClient()
    try:
        # 示例1: 执行查询
        print("=== 查询示例 ===")
        #and sg_task_id='304601258'  and sg_task_id='304599368'
        # sql = "SELECT distinct name,sg_task_id FROM sg_id_name_mapping WHERE sg_task_id is not null "
    #     mapping_list = mysql_client.query(sql)
    #     if mapping_list:
    #         print(f"查询到 {len(mapping_list)} 条记录")
    #         print("第一条记录:", mapping_list[0] if mapping_list else None)
    except Exception as e:
        print(f"操作失败: {str(e)}")

    client = DebugErrorCatch()


    jobs = [
        # (client.catch_error_by_id, (i,), {})
        # for i in mapping_list
        # for i in ['304527318']
    ]
    #
    # for task_id in mapping_list:
    #     client.catch_error_by_id(task_id)
    executor = BatchJobExecutor(
        max_workers=15,  # 对于IO密集型任务可适当增大
        batch_size=200  # 每1000个任务为一批
    )

    try:
        # 执行任务并将结果写入数据库表
        executor.execute_and_save(
            jobs=jobs,
            result_table='fission_dorado_error_details_test3', # 目标表名
            truncate_before_insert = True
        )
    except Exception as e:
        print(f"执行过程中发生错误: {str(e)}")




    # task_id='304527318'
    # client = DebugErrorCatch()
    # client.get_fission_list()



    #
    # for task_id in VA_TASK_LIST_ALL[:1000]:
    #     client.catch_error_by_id(task_id)



    # # 多线程执行
    # jobs = [
    #     (client.catch_error_by_id, (i,), {})
    #     for i in VA_TASK_LIST_ALL[:1000]
    #     # for i in ['304527318']
    # ]
    #
    # # 初始化执行器，设置最大工作线程数为CPU核心数的2倍
    # # 对于IO密集型任务，可以设置更高的值
    # executor = BatchJobExecutor(
    #     max_workers=15,  # 对于IO密集型任务可适当增大
    #     batch_size=100  # 每1000个任务为一批
    # )
    #
    # try:
    #     # 执行任务并将结果写入数据库表
    #     executor.execute_and_save(
    #         jobs=jobs,
    #         result_table='spark_error_logs'  # 目标表名
    #     )
    # except Exception as e:
    #     print(f"执行过程中发生错误: {str(e)}")
