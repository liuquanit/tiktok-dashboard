import logging
from asyncio import all_tasks
from dataclasses import dataclass
from datetime import datetime, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional, List, Dict

from sqlalchemy import text

from common.db_pool import remove_db_session
from common.db_pool import get_db_session
from constant import VA_TASK_LIST_ALL
from impl.client import ApiClient
from model.task_check_detail_model import TaskCheckDetailModel

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
)

@dataclass
class TaskRunInfo:
    runId: str
    totalCount: int
    fetchCount: int
    failCount: int
    failList:[]
    beginTime: datetime
    finishTime: Optional[datetime] = None
    success: bool = False
    msg: str = ''

class TaskRunner:
    """
    批量执行任务的多线程运行器。
    run 方法返回每个 runId 的执行结果汇总 TaskRunInfo 列表。
    """
    def __init__(self, client: ApiClient, max_workers: int = 6):
        self.client = client
        self.max_workers = max_workers
        self.infos: List[TaskRunInfo] = []

    def run(self, task_batches: Dict[str, List[int]], source) -> List[TaskRunInfo]:
        """
        并发执行多个 runId 对应的任务列表。
        :param task_batches: { runId: [taskId, ...], ... }
        :return: List[TaskRunInfo]
        """
        self.infos.clear()
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_map = {
                executor.submit(self._run_one_batch, runId, task_ids, source): runId
                for runId, task_ids in task_batches.items()
            }
            for future in as_completed(future_map):
                runId = future_map[future]
                try:
                    info = future.result()
                except Exception as err:
                    # 捕获 _run_one 内未捕获的异常
                    info = TaskRunInfo(
                        runId=runId,
                        totalCount=len(task_batches.get(runId, [])),
                        fetchCount=0,
                        failCount=len(task_batches.get(runId, [])),
                        failList=task_batches.get(runId, []),
                        beginTime=datetime.now(),
                        finishTime=datetime.now(),
                        success=False,
                        msg=f'运行失败,并发生未知异常: {err}'
                    )
                    logging.exception(f'RunId {runId} execution failed')
                self.infos.append(info)
        return self.infos

    def _run_one_batch(self, runId: str, task_ids: List[int], source) -> TaskRunInfo:
        info = TaskRunInfo(
            runId=runId,
            totalCount=len(task_ids),
            fetchCount=0,
            failCount=0,
            failList=[],
            beginTime=datetime.now(),
            finishTime=None,
            success=False,
            msg=''
        )
        try:
            for task_id in task_ids:
                last_success, last_msg, last_task = self.client.execute_by_taskid(task_id, source)
                info.msg = last_msg if not last_success else last_msg
                if last_success and last_task:
                    info.fetchCount += 1
                else:
                    info.failCount += 1
                    info.failList.append(task_id)
            info.success = True
        except Exception as exc:
            info.success = False
            info.msg = str(exc)
            logging.exception(f'RunId {runId} encountered exception')
        finally:
            info.finishTime = datetime.now()
            duration = (info.finishTime - info.beginTime).total_seconds()
            logging.info(f'RunId {runId} finished: success={info.success}, totalCount={info.totalCount}, failCount={info.failCount}, fetchCount={info.fetchCount},duration={duration:.2f}s')
            return info

# 示例用法
if __name__ == '__main__':
    source = 0
    RUNNING = True
    batch_size = 100
    max_run_times = 10
    expire_time_seconds = 60*60
    sleep_seconds = 10*60

    client = ApiClient()
    runner = TaskRunner(client, max_workers=10)
    all_tasks = VA_TASK_LIST_ALL
    run_times = 1

    try:
        while RUNNING:
            session = get_db_session()
            query = text("SELECT task_id, max(update_time) as update_time FROM task_check_detail group by task_id")
            rows = session.execute(query).fetchall()
            finished_tasks = [r[0] for r in rows if r and datetime.now().timestamp() - r[1].timestamp() < expire_time_seconds*1.0]
            task_to_run_list = [t for t in all_tasks if t not in finished_tasks]
            task_batches = {}
            print(f"待执行任务数:{len(task_to_run_list)}")
            for i in range(0, len(task_to_run_list), batch_size):
                batch = task_to_run_list[i:i + batch_size]
                idx = i // batch_size + 1
                task_batches[idx] = batch
                if source:
                    result = client.get_all_tasks(batch)
                    runner.run(task_batches, source)
            if not source:
                runner.run(task_batches, source)
            remove_db_session()
            if run_times > max_run_times:
                RUNNING = False
            if not task_to_run_list:
                time.sleep(sleep_seconds)
            run_times += 1
    except Exception as exc:
        print(exc)

    # #tasks = VA_TASK_LIST_ALL[0:10000]
    # #tasks = VA_TASK_LIST_ALL[10000:15000]
    # tasks = VA_TASK_LIST_ALL[15000:25000]
    # size = 100
    # task_batches = {}
    # for i in range(0, len(tasks), size):
    #     part = tasks[i:i + size]
    #     idx = i // size + 1
    #     task_batches[idx] = part
    #     result = []
    #     if source:
    #         #result = client.get_all_tasks(part)
    #         now_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    #         print(f"{now_time}#{i}#{len(result)}")
    #
    # # 执行并获取结果
    # results = runner.run(task_batches, source)
    # for info in results:
    #     now_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    #     print(f"{now_time}##{info}")


    # # 构建任务字典示例
    # plan_ids = [71,70,69,255,173,509,275,274,288,802,666,650,660,1005,343,656,659,663,664,318,406,461,455,654,667,403,405,249,244,102,633,404,313,564,328,407,333,73,73,107,106,109,105,74,456,76,75,135,78,94,79,81,113,116,112,119,117,118,121,120,645,578,519,410,362,410,364,364,68,67,66,61,56,58]
    # plan_ids.sort()
    # task_batches: Dict[str, List[int]] = {}
    # for plan in plan_ids:
    #     tasks = [int(i.asset_id) for i in client.get_tasks_by_plan(plan)]
    #     task_batches[str(plan)] = tasks
    #     logging.info(f'Plan {plan} has {len(tasks)} tasks')
