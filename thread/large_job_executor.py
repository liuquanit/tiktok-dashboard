import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Callable, Any, Tuple


class LargeScaleJobExecutor:
    """大规模任务执行器，优化处理大量任务场景"""

    def __init__(self, max_workers: int = None, batch_size: int = 1000):
        """
        初始化执行器

        :param max_workers: 最大工作线程数，None则使用系统默认
        :param batch_size: 批量处理大小，控制内存使用
        """
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._batch_size = batch_size
        self._completed_jobs = 0
        self._total_jobs = 0
        self._lock = threading.Lock()  # 用于计数线程安全

    def _update_progress(self):
        """更新任务进度（线程安全）"""
        with self._lock:
            self._completed_jobs += 1
            # 每完成10%的任务打印一次进度
            if self._completed_jobs % (max(1, self._total_jobs // 10)) == 0:
                progress = (self._completed_jobs / self._total_jobs) * 100
                print(f"进度: {progress:.1f}% ({self._completed_jobs}/{self._total_jobs})")

    def execute_jobs(self, jobs: List[Tuple[Callable, tuple, dict]], timeout: float = None) -> List[Any]:
        """
        执行大量任务

        :param jobs: 任务列表，每个任务是(函数, 位置参数, 关键字参数)
        :param timeout: 超时时间
        :return: 任务结果列表
        """
        self._total_jobs = len(jobs)
        self._completed_jobs = 0
        results = []

        print(f"开始执行 {self._total_jobs} 个任务...")
        start_time = time.time()

        # 按批次处理任务，避免一次性提交过多任务导致内存问题
        for i in range(0, self._total_jobs, self._batch_size):
            batch = jobs[i:i + self._batch_size]
            futures = []

            # 提交当前批次的任务
            for job, args, kwargs in batch:
                future = self._executor.submit(job, *args, **kwargs)
                # 绑定回调函数，用于跟踪进度
                future.add_done_callback(lambda _: self._update_progress())
                futures.append(future)

            # 等待当前批次完成并收集结果
            for future in as_completed(futures, timeout=timeout):
                try:
                    results.append(future.result())
                except Exception as e:
                    # 记录异常但不中断整个执行
                    results.append(f"任务执行出错: {str(e)}")

        end_time = time.time()
        print(f"所有任务执行完成！总耗时: {end_time - start_time:.2f}秒")
        return results

    def shutdown(self, wait: bool = True) -> None:
        """关闭线程池"""
        self._executor.shutdown(wait=wait)


# 示例任务函数
def process_job(job_id: int) -> str:
    """模拟任务处理"""
    # 模拟不同任务的处理时间（0.01-0.1秒）
    time.sleep(0.01 + (job_id % 10) * 0.01)
    return f"任务 {job_id} 处理完成 (线程: {threading.current_thread().name})"


if __name__ == "__main__":
    # 创建10000个任务
    num_jobs = 10000
    jobs = [
        (process_job, (i,), {})
        for i in range(1, num_jobs + 1)
    ]

    # 初始化执行器，设置最大工作线程数为CPU核心数的2倍
    # 对于IO密集型任务，可以设置更高的值
    import os

    max_workers = os.cpu_count() * 2
    executor = LargeScaleJobExecutor(max_workers=max_workers, batch_size=2000)

    try:
        # 执行所有任务
        results = executor.execute_jobs(jobs)

        # 可以在这里处理结果
        # print("前10个任务结果:", results[:10])
        # print("后10个任务结果:", results[-10:])

    finally:
        # 确保线程池正确关闭
        executor.shutdown()
