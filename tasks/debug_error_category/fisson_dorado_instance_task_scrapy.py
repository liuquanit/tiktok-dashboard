import time
import random

from impl.core import HttpClient
from impl.registry import get_handler
import impl.handlers
import threading
from queue import Queue


class InstanceTask:

    def __init__(self):
        self.http = HttpClient()

    # 获取全部实例任务
    def get_all_instance_task(self):
        start_day = "2025-08-25"
        end_day = "2025-08-25"
        start_hours = " 00:00"
        end_hours = " 23:59"
        start_time = start_day + start_hours
        end_time = end_day + end_hours
        instance_list = ['id', 'name', 'taskId', 'startTime', 'statusDesc']
        json_data = {"pageNo": 1, "pageSize": 10, "searchType": "content", "keyword": "", "taskType": "default",
                     "insStatus": "failed", "insSecondaryStatus": "31", "onlyQuerySelf": False, "insType": "default",
                     "frequency": "default", "nodeType": "task_flow", "priority": "all", "folderId": None,
                     "enableSearchByUserId": "", "startTaskTime": start_time, "endTaskTime": end_time,
                     "scheduleRunEndTime": "2025-08-28 23:59", "tagIds": []}

        fission_stak_id_list = get_handler("dorado_api_v2_get_all_instance_task", http=self.http).process(json_data)
        for va_task_info in fission_stak_id_list['data']['list']:
            result = {key: va_task_info[key] for key in instance_list}
            print(result)

    # 单实例任务置成功 --未测试
    def fission_dorado_instance_task_set_success(self, task_id, start_time, end_time):
        json_data = {"method": "succeed", "projectId": "150000521",
                     "nodes": [{"id": 775356177, "projectId": 150000521}]}

        fission_stak_id_list = get_handler("dorado_api_v2_get_instance_task_trace", http=self.http).process(json_data)
        print(fission_stak_id_list)

    # 运维任务指定查询
    def fission_dorado_operations_task(self):
        json_data = {"pageNo": 1, "pageSize": 30, "projectId": "521", "taskStatus": "runnable", "keyword": "104464190",
                     "onlyQuerySelf": False, "taskAlarmRuleType": 0, "searchType": "content", "tagIds": [131],
                     "priority": "normal", "frequency": "daily", "enableSearchByUserId": False, "nodeType": "task",
                     "taskType": "default", "scheduleType": "default", "sortColumns": "update_time",
                     "sortOrders": "desc"}

        fission_stak_id_list = get_handler("dorado_api_v2_get_all_operations_task", http=self.http).process(
            json_data)
        print(fission_stak_id_list)

    # 全部运维任务作业数
    def fission_dorado_all_operations_task_num(self):
        json_data = {"pageNo": 2, "pageSize": 100, "projectId": "150000521", "taskStatus": "default",
                     "onlyQuerySelf": False, "taskAlarmRuleType": 0, "searchType": "content", "tagIds": [],
                     "priority": "all", "frequency": "default", "enableSearchByUserId": False, "nodeType": "task_flow",
                     "taskType": "default", "scheduleType": "default", "sortColumns": "update_time",
                     "sortOrders": "desc"}

        fission_stak_id_list = get_handler("dorado_api_v2_get_all_operations_task", http=self.http).process(
            json_data)
        total_size = fission_stak_id_list['data']['total']
        return total_size

    # 全部运维任务查询
    def fission_dorado_all_operations_task(self, i: int):
        json_data = {"pageNo": i, "pageSize": 100, "projectId": "150000521", "taskStatus": "default",
                     "onlyQuerySelf": False, "taskAlarmRuleType": 0, "searchType": "content", "tagIds": [],
                     "priority": "all", "frequency": "default", "enableSearchByUserId": False, "nodeType": "task_flow",
                     "taskType": "default", "scheduleType": "default", "sortColumns": "update_time",
                     "sortOrders": "desc"}
        print(f"读取第{i}页数据的100条数据导入文件开始：fission_dorado_all_operations_task.txt")
        fission_stak_id_list = get_handler("dorado_api_v2_get_all_operations_task", http=self.http).process(
            json_data)
        type_file = 'w' if i == 1 else 'a'
        file = open("fission_dorado_all_operations_task.txt", type_file, encoding='utf-8')

        need_list = {'id', 'name', 'owner', 'parentRelation'}

        for out_list in fission_stak_id_list['data']['list']:
            out_list = {key: out_list[key] for key in need_list}
            file.writelines(str(out_list) + "\n")

        print(f"读取第{i}页数据的100条数据导入文件结束！！！")
        file.close()

    # 回溯实例1：回溯时间请求发送D级
    def fission_dorado_trace_operations_task1(self, startBizDay, endBizDay, TaskId: [], TaskName):
        json_data = {"backfillCheckType": "reviewPolicy", "triggerType": "rerun", "backfillScope": "single_task_rerun",
                     "startBizDay": startBizDay, "endBizDay": endBizDay, "crossRegionBackfill": False,
                     "rootTaskIds": [TaskId], "name": TaskName,
                     "insOpType": "succeed",
                     "skipCheck": False, "tablePartitionCheck": False, "rerunPriority": 1,
                     "excludeSelfDependency": False,
                     "backfillAuditType": "task_backfill_permission_approval ", "maxParallelism": 1,
                     "noticeConf": {"enabled": False}, "reviewUserName": "", "message": "脚本回溯实例",
                     "backfillProgressSubscribeConf": {}, "isLookBackEntry": True}

        trace_operations_task1 = get_handler("dorado_api_v2_get_instance_task_trace1", http=self.http).process(
            json_data)

        print(trace_operations_task1)
        print("请求编号", trace_operations_task1["traceId"], trace_operations_task1["data"])
        return trace_operations_task1["data"]

    # 回溯实例2：确认请求人等基本信息
    def fission_dorado_trace_operations_task2(self, data):
        json_data = {"data": data}
        trace_operations_task2_1 = get_handler("dorado_api_v2_get_instance_task_trace2_1", http=self.http).process(
            json_data)
        trace_operations_task2_2 = get_handler("dorado_api_v2_get_instance_task_trace2_2", http=self.http).process(
            json_data)
        print(trace_operations_task2_2)
        print("请求编号2_1", trace_operations_task2_1["traceId"], trace_operations_task2_1["data"])
        print("请求编号2_2", trace_operations_task2_2["traceId"], trace_operations_task2_2["data"])

    # 回溯实例3：确认启动回溯实例
    def fission_dorado_trace_operations_task3(self, data):
        json_data = {"isLookBackEntry": True, "data": data}

        trace_operations_task3 = get_handler("dorado_api_v2_get_instance_task_trace3", http=self.http).process(
            json_data)
        print(trace_operations_task3)
        print("请求编号", trace_operations_task3["traceId"], trace_operations_task3["data"])

    # 启动一个实际回溯案例：将回溯任务汇总
    def fission_dorado_trace_operations_task_start(self, startBizDay, endBizDay, TaskId: [], TaskName):

        data = self.fission_dorado_trace_operations_task1(startBizDay, endBizDay, TaskId, TaskName)
        self.fission_dorado_trace_operations_task2(data)
        self.fission_dorado_trace_operations_task3(data)

    # 多并行启动的任务
    def worker(self, queue: Queue):
        """工作线程函数，从队列获取参数并执行目标函数"""
        while True:
            # 从队列获取参数，阻塞等待直到有可用任务
            task_id = queue.get()
            # 收到退出信号则终止线程
            if task_id is None: break
            try:
                # 多并行执行的目标函数，将数字转换为字符串参数
                # self.fission_dorado_all_operations_task(task_id)
                print(task_id, "任务启动")
                time.sleep(2)
            finally:
                # 通知队列当前任务已完成
                queue.task_done()

    # 并行任务的流程与参数
    def multitherad_run_concurrent_tasks(self, threads_num):
        """启动并发任务控制"""
        # threads_num = 10  # 创建{threads_num}个线程
        total_num = int(self.fission_dorado_all_operations_task_num() / 100) + 1  # 总大线程数
        # 创建任务队列
        task_queue = Queue()

        # 向队列添加1-max的任务参数

        for i in range(1, total_num):
            task_queue.put(i)

        # 创建10个工作线程
        threads = []
        for _ in range(threads_num):
            thread = threading.Thread(target=self.worker, args=(task_queue,))
            thread.daemon = True  # 设为守护线程，主程序退出时自动结束
            thread.start()
            threads.append(thread)

        # 等待所有任务完成
        task_queue.join()
        print("所有任务执行完毕")

        # 向队列发送退出信号（每个线程一个）
        for _ in range(10):
            task_queue.put(None)

        # 等待所有线程安全退出
        for thread in threads:
            thread.join()


if __name__ == '__main__':
    client = InstanceTask()
    # 启动一个回溯实例任务，指定时间范围
    # client.fission_dorado_trace_operations_task_start('2025-01-06', '2025-01-07', '304426939',
    #                                                   'dm_gvn_rap_shop_label_metric_df_global')
    # 多线程并行，拉去全部的task信息
    client.multitherad_run_concurrent_tasks(10)


