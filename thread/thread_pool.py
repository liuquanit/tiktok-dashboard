import abc
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Callable, Any, Optional, Dict, Tuple


class AbstractThreadPool(metaclass=abc.ABCMeta):
    """抽象线程池基类，定义线程池的基本接口"""

    @abc.abstractmethod
    def submit_job(self, job: Callable, *args, **kwargs) -> Any:
        """
        提交单个任务到线程池

        :param job: 要执行的任务函数
        :param args: 任务函数的位置参数
        :param kwargs: 任务函数的关键字参数
        :return: 任务的未来对象或结果标识
        """
        pass

    @abc.abstractmethod
    def submit_jobs(self, jobs: List[Tuple[Callable, tuple, dict]]) -> List[Any]:
        """
        提交多个任务到线程池

        :param jobs: 任务列表，每个任务是(函数, 位置参数元组, 关键字参数字典)
        :return: 任务的未来对象或结果标识列表
        """
        pass

    @abc.abstractmethod
    def get_job_result(self, job_id: Any, timeout: Optional[float] = None) -> Any:
        """
        获取任务的执行结果

        :param job_id: 任务标识
        :param timeout: 超时时间，None表示无限等待
        :return: 任务执行结果
        """
        pass

    @abc.abstractmethod
    def shutdown(self, wait: bool = True) -> None:
        """
        关闭线程池

        :param wait: 是否等待所有任务完成后再关闭
        """
        pass

    @abc.abstractmethod
    def is_shutdown(self) -> bool:
        """判断线程池是否已关闭"""
        pass


class ThreadPool(AbstractThreadPool):
    """线程池的具体实现，基于concurrent.futures.ThreadPoolExecutor"""

    def __init__(self, max_workers: Optional[int] = None, thread_name_prefix: str = "thread-pool-"):
        """
        初始化线程池

        :param max_workers: 最大工作线程数，None表示使用默认值
        :param thread_name_prefix: 线程名称前缀
        """
        self._executor = ThreadPoolExecutor(
            max_workers=max_workers,
            thread_name_prefix=thread_name_prefix
        )
        self._job_futures = {}  # 存储任务ID与future对象的映射
        self._job_counter = 0  # 任务计数器，用于生成唯一ID
        self._counter_lock = threading.Lock()  # 确保任务ID生成的线程安全

    def _generate_job_id(self) -> int:
        """生成唯一的任务ID"""
        with self._counter_lock:
            self._job_counter += 1
            return self._job_counter

    def submit_job(self, job: Callable, *args, **kwargs) -> int:
        """提交单个任务，返回任务ID"""
        if self.is_shutdown():
            raise RuntimeError("Cannot submit job to a shutdown thread pool")

        job_id = self._generate_job_id()
        future = self._executor.submit(job, *args, **kwargs)
        self._job_futures[job_id] = future
        return job_id

    def submit_jobs(self, jobs: List[Tuple[Callable, tuple, dict]]) -> List[int]:
        """提交多个任务，返回任务ID列表"""
        if self.is_shutdown():
            raise RuntimeError("Cannot submit jobs to a shutdown thread pool")

        job_ids = []
        for job, args, kwargs in jobs:
            job_id = self._generate_job_id()
            future = self._executor.submit(job, *args, **kwargs)
            self._job_futures[job_id] = future
            job_ids.append(job_id)
        return job_ids

    def get_job_result(self, job_id: int, timeout: Optional[float] = None) -> Any:
        """获取任务结果，如果任务未完成则阻塞等待"""
        if job_id not in self._job_futures:
            raise ValueError(f"Job ID {job_id} does not exist")

        future = self._job_futures[job_id]
        try:
            result = future.result(timeout=timeout)
            # 获取结果后移除引用，释放资源
            del self._job_futures[job_id]
            return result
        except Exception as e:
            # 捕获任务执行过程中抛出的异常并重新抛出
            raise e

    def wait_for_all_jobs(self, timeout: Optional[float] = None) -> Dict[int, Any]:
        """
        等待所有任务完成并返回结果

        :param timeout: 超时时间
        :return: 所有任务的结果字典 {job_id: result}
        """
        results = {}
        if not self._job_futures:
            return results

        # 等待所有future完成
        for future in as_completed(self._job_futures.values(), timeout=timeout):
            # 找到对应的job_id
            job_id = next(id for id, fut in self._job_futures.items() if fut == future)
            try:
                results[job_id] = future.result()
            except Exception as e:
                results[job_id] = e  # 存储异常以便后续处理

        # 清空任务列表
        self._job_futures.clear()
        return results

    def shutdown(self, wait: bool = True) -> None:
        """关闭线程池"""
        self._executor.shutdown(wait=wait)

    def is_shutdown(self) -> bool:
        """判断线程池是否已关闭"""
        return self._executor._shutdown  # 注意：这是访问了私有属性，实际使用中需谨慎


# 使用示例
if __name__ == "__main__":
    import time
    import random


    # 定义示例任务
    def sample_job(task_id: int, sleep_time: float) -> str:
        """示例任务：休眠指定时间后返回结果"""
        thread_name = threading.current_thread().name
        print(f"任务 {task_id} 开始执行，线程: {thread_name}")
        time.sleep(sleep_time)
        result = f"任务 {task_id} 执行完成，耗时 {sleep_time:.2f}秒"
        print(result)
        return result


    # 创建线程池
    thread_pool = ThreadPool(max_workers=3, thread_name_prefix="sample-pool-")

    try:
        # 提交单个任务
        job1_id = thread_pool.submit_job(sample_job, 1, 1.5)
        print(f"提交了任务 1，ID: {job1_id}")

        # 提交多个任务
        jobs = [
            (sample_job, (2, 0.8), {}),
            (sample_job, (3, 2.0), {}),
            (sample_job, (4, 1.2), {})
        ]
        job_ids = thread_pool.submit_jobs(jobs)
        print(f"提交了多个任务，IDs: {job_ids}")

        # 等待所有任务完成并获取结果
        print("\n等待所有任务完成...")
        results = thread_pool.wait_for_all_jobs()

        # 打印所有结果
        print("\n所有任务结果：")
        for job_id, result in results.items():
            print(f"任务 ID {job_id}: {result}")

    finally:
        # 关闭线程池
        thread_pool.shutdown()
        print("\n线程池已关闭")
