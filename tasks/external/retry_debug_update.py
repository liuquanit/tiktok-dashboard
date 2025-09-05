import pandas as pd
import time
from concurrent.futures import ThreadPoolExecutor

from constant import BROWSER_COOKIE, REQEST_HEADER
from http_util import get_with_retry
from http_util import post_with_retry
from tasks.debug_error_category.fission_dorado_error_scrapy import DebugErrorCatch


def execute(flow_id, step_id, header):
    try:
        reset_host = "https://dataleap-fission.tiktok-row.net/fission/api/v2/workflows/" \
                     + flow_id + "/tasks/" + step_id + "/execute"
        response = post_with_retry(reset_host, None, header)
        if response:
            print(response.json())
            print(f"资产 （flow_id: {flow_id}, step_id: {step_id} 重试成功")
        else:
            print(f"资产 （flow_id: {flow_id}, step_id: {step_id}）重试失败，达到最大重试次数")
    except KeyError as ke:
        print(f"（flow_id: {flow_id}, step_id: {step_id}） 数据格式有误，缺少必要键值: {ke}")
    except Exception as ex:
        print(f" （flow_id: {flow_id}, step_id: {step_id}）重置时出现其他错误: {ex}")

# titan = "xxxxx"
# header = {"content-type": "application/json",
#           "Cookie":titan}

def execute_self():
    # 定义要保存的文件名
    read_file = "VA-_SG_All migration assets for business line_All migration assets for businessline_zhongzhenkai.bvqh_20250818153027 - Sheet1.csv"
    # file_name = 'ecom' + "_step_id_list_0312.csv"
    search_host = "https://dataleap-fission.tiktok-row.net/fission/api/v2/asset/detail/progress"
    params = {
        "pageNo": 1,
        "pageSize": 2000,
        "assetType": "doradoTask",
        "sourceRegion": "US_EAST",
        "targetRegion": "SINGAPORE_CENTRAL",
        "businessLineId": 4
    }
    client = DebugErrorCatch()
    fission_list = client.get_fission_list()
    # fission_list=[{'id':'106134340','migrationPlanId':'8430'}]
    # df = pd.read_csv(read_file)


    flow_list = []
    step_id_list = []

    def process_task(task, plan_id):
        local_params = params.copy()
        local_params['assetId'] = int(task)
        local_params['migrationPlanId'] = int(plan_id)
        search = get_with_retry(search_host, local_params, REQEST_HEADER)
        try:
            data = search.json()['data']
            if data['list'] is None or len(data) == 0:
                print("no result")
            else:
                print("get result ", task)
                for stage in data['list']:
                    if stage['stage'] == '任务调试':
                        flow_id = ''
                        step_id = ''
                        for step in stage['steps']:
                            if step['stepAlias'] == '发起任务调试':
                                flow_id = step['flowId']
                                step_id = step['stepId']
                            if step['stepAlias'] == '检查任务调试结果' and step['stepStatusAlias'] == '执行失败':
                                flow_list.append(flow_id)
                                step_id_list.append(step_id)
                                print("add flow id and step id (assetId) ", task)
                                execute(flow_id, step_id, REQEST_HEADER)
        except Exception as e:
            print(f"Error processing task {task}: {e}")

    # for row in fission_list:
        # task = row['id']
        # plan_id = row['migrationPlanId']
        # process_task(task,plan_id)
    # 使用线程池并行处理任务
    with ThreadPoolExecutor() as executor:
        futures = []
        for row in fission_list:
            task = row['id']
            plan_id = row['migrationPlanId']
            future = executor.submit(process_task, task, plan_id)
            futures.append(future)

        # 等待所有任务完成
        for future in futures:
            future.result()

    now = time.time()
    df_result = pd.DataFrame()
    df_result['flow_id'] = flow_list
    df_result['step_id'] = step_id_list
    # df_result.to_csv(file_name, index=False)

if __name__ == '__main__':
    execute_self()