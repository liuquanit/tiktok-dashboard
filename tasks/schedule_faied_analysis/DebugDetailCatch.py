from file.batch_to_file import BatchJobProcessor
from impl.core import HttpClient
from impl.registry import get_handler
from impl.handlers import DoradoApiV2ErrorDetailsHandler
from excel.save_to_excel import save_dict_list_to_excel_strict_order
from common.utils import extract_keys, extract_errors_with_context, extract_error_logs


class DebugDetailCatch:
    def __init__(self):
        self.http = HttpClient(timeout=10)

    def get_task_list(self):
        total_list=[]
        # "insStatus": "failed"
        # "taskType": "spark"
        json_data = {"pageNo": 1, "pageSize": 200, "searchType": "content", "keyword": "", "taskType": "spark",
                     "insStatus": "failed", "onlyQuerySelf": 'false', "insType": "default", "frequency": "default",
                     "nodeType": "task_flow", "priority": "all", "folderId": None, "enableSearchByUserId": "",
                     "startTaskTime": "2025-08-01 00:00", "endTaskTime": "2025-08-01 23:59",
                      "tagIds": []}


        error_list = get_handler("dorado_api_v2_error_details_query", self.http).process(json_data)
        total_list.extend(error_list['data']['list'])
        pages=error_list['data']['pages']
        while json_data['pageNo'] < int(pages):
            json_data['pageNo']=json_data['pageNo'] +1
            error_list = get_handler("dorado_api_v2_error_details_query", self.http).process(json_data)
            total_list.extend(error_list['data']['list'])

        print(len(total_list))
        return total_list

    def get_log(self,task:dict):
        if task['id']:
            json_data = {"task_id": task['id'], 'type': task['type'], 'runTypeAlias': task['runTypeAlias']}
            log_summary = get_handler("dorado_api_v2_error_log_summary_query", self.http).process(json_data)
            # print(log_summary)
            log_diagnostics = get_handler("dorado_api_v2_error_log_diagnostics_query", self.http).process(json_data)
            # print(log_diagnostics)
            log_details = get_handler("dorado_api_v2_error_log_details_query", self.http).process(json_data)
            # print(log_details)
            task['log_summary'] = log_summary
            task['log_diagnostics'] = log_diagnostics
            # task['log_details'] = extract_errors_with_context(log_details["log_detail"], context_lines=1)
            task['log_details'] = extract_error_logs(log_details["log_detail"])

            used_list=['id','taskTimeFormat','name','statusAlias','status','statusDesc','statusDescCode','queue','version',
                       'scheduleRunTime','startTime','endTime','consumeTime','runTypeAlias','type','frequencyName','ownerDisplayName','priority',
                       'log_summary','log_diagnostics','log_details']

            used_dic=extract_keys(task,used_list)
            return used_dic
    def format_sink_details(self,list_s:[]):

        pass

if __name__ == '__main__':

    client =DebugDetailCatch()
    total_list=client.get_task_list()
    # client.get_log(total_list)
    jobs = [
            (client.get_log, (i,), {})
            for i in total_list
        ]

    processor = BatchJobProcessor(
        max_workers=10,  # 8个线程并行处理
        batch_size=200,  # 每1000个任务为一批
        file_path="job_results_debug.txt"  # 结果文件路径
    )
    res=processor.process_batches(jobs)
    print(res[:3])
    # print(len(res))
    save_dict_list_to_excel_strict_order(
        sheet_name="20250801",
        data_str_list=res,
        excel_path="D://work//task_logs3.xlsx"
    )