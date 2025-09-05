from constant import sg_task_name
from file.batch_to_file import BatchJobProcessor
from impl.core import HttpClient

from impl.handlers import DoradoApiV2GetQueryTaskIDHandler
from impl.handlers import DoradoApiV2GetQueryRealTaskIDHandler
from impl.handlers import DoradoApiV2GetQueryTaskIDVaHandler
from impl.handlers import DoradoApiV2GetQueryRealTaskIDVaHandler
from impl.registry import get_handler
from mysql.batch_job_mysql import BatchJobExecutor


class GetAllSGLIST:
    def __init__(self):
        self.http= HttpClient()


    def get_fission_list(self,keyword:str):
        json_data={"searchScope":["owner","name","uid"],"keyword":keyword,"scheme":"task","owner":[],"runnableStatus":[],"updateStatus":[],"authority":""}
        result=get_handler("dorado_api_v2_get_taskid_query",http=self.http).process(json_data)
        json_data={"queryType":"node","resType":"task","ids":["NiwnkjwfG"]}
        for single_dic in result['data']:
            if single_dic['name']==keyword and single_dic['type'] !='dir':
                json_data['ids']=[single_dic['uid']]
                print(json_data)
                real_sg_id = get_handler("dorado_api_v2_get_taskid_mapping_query", http=self.http).process(json_data)
                print(real_sg_id['data'][0])
                json_data = {"searchScope": ["owner", "name", "uid"], "keyword": keyword, "scheme": "task", "owner": [],
                             "runnableStatus": [], "updateStatus": [], "authority": ""}

                va_id_result= get_handler("dorado_api_v2_get_taskid_va_query",http=self.http).process(json_data)
                if va_id_result !='':

                    json_data = {"queryType": "node", "resType": "task", "ids": [va_id_result]}
                    real_va_id= get_handler("dorado_api_v2_get_taskid_mapping_va_query",http=self.http).process(json_data)

                    return {'name':keyword,'sg_task_id': real_sg_id['data'][0],'va_task_id': real_va_id['data'][0]}

        # print(json_data)
        return {'name':keyword,'sg_task_id': None,'va_task_id': None}




if __name__ == '__main__':
    get_all = GetAllSGLIST()
    # test
    # keyword="app_sc_overview_sales_source_app_local_day"
    # print(get_all.get_fission_list(keyword))

    ###########################sink to file ################################################
    jobs = [
            (get_all.get_fission_list, (i,), {})
            for i in sg_task_name
        ]

    # processor = BatchJobProcessor(
    #     max_workers=20,  # 8个线程并行处理
    #     batch_size=30,  # 每1000个任务为一批
    #     file_path="task_ids.txt"  # 结果文件路径
    # )
    # processor.process_batches(jobs)

###########################sink to db ################################################




        # 初始化执行器，设置最大工作线程数为CPU核心数的2倍
        # 对于IO密集型任务，可以设置更高的值
    executor = BatchJobExecutor(
        max_workers=10,  # 对于IO密集型任务可适当增大
        batch_size=300  # 每1000个任务为一批
    )

    try:
        # 执行任务并将结果写入数据库表
        executor.execute_and_save(
            jobs=jobs,
            result_table='sg_id_name_mapping',  # 目标表名
            truncate_before_insert = True
        )
    except Exception as e:
        print(f"执行过程中发生错误: {str(e)}")