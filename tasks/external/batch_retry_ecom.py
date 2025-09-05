from constant import REQEST_HEADER
from http_util import post_with_retry
import concurrent.futures


def reset(flow_id, step_id, header):
    try:
        reset_host = "https://dataleap-fission.tiktok-row.net/fission/api/v2/workflows/" \
                     + flow_id + "/tasks/" + step_id + "/actions"
        reset_body = {"action": "reset"}
        response = post_with_retry(reset_host, reset_body, header)
        if response:
            print(f"资产 （flow_id: {flow_id}, step_id: {step_id} 重试成功")
        else:
            print(f"资产 （flow_id: {flow_id}, step_id: {step_id}）重试失败，达到最大重试次数")
    except KeyError as ke:
        print(f"（flow_id: {flow_id}, step_id: {step_id}） 数据格式有误，缺少必要键值: {ke}")
    except Exception as ex:
        print(f" （flow_id: {flow_id}, step_id: {step_id}）重置时出现其他错误: {ex}")


# 定义搜索主机和请求体
search_host = "https://dataleap-fission.tiktok-row.net/fission/api/v2/asset/list?businessLineId=4"
search_body = {"pageNo": 1, "pageSize": 2000,
               "assetType": "doradoTask", "sourceRegion": "US_EAST", "targetRegion": "SINGAPORE_CENTRAL",
               "businessLineId": 4
    , "planIdList": [8436, 8430, 8431, 8432, 8435, 8437, 8438, 8439], "stepStatusList": [4]}

# 发送请求并获取响应数据
search = post_with_retry(search_host, search_body, REQEST_HEADER)
data = search.json().get('data', {})
asset_list = data.get('list', [])

print(len(asset_list))
# 检查是否有结果
if not asset_list:
    print("no result")
else:
    # 定义一个辅助函数，用于并行执行的操作
    def process_asset(asset):
        flow_id = asset['flowId']
        step_id = asset['stepId']
        # if asset['stepAlias'] == '数据迁移-前置检查':
        #     # 特定条件下再次调用 reset 函数
        #     success(flow_id, step_id, header)
        reset(flow_id, step_id, REQEST_HEADER)


    # 使用线程池并行处理资产列表
    with concurrent.futures.ThreadPoolExecutor() as executor:
        # 提交任务到线程池
        executor.map(process_asset, asset_list)

