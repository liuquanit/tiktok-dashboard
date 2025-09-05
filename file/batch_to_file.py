import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import List, Tuple, Callable


class BatchFileWriter:
    """批次文件写入器，确保每个批次安全写入文件"""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.write_lock = threading.Lock()  # 保证写入操作的线程安全

    def write_batch(self, batch_results: List[str]) -> None:
        """
        写入一个批次的结果到文件

        :param batch_results: 本批次的结果列表
        """
        # 用锁确保同一时间只有一个批次在写入
        with self.write_lock:
            # 以追加模式打开文件，每次写入一个批次的所有结果
            with open(self.file_path, 'a', encoding='utf-8') as f:
                for result in batch_results:
                    f.write(f"{result}\n")  # 每行一条结果


class BatchJobProcessor:
    """批次任务处理器，按批次执行任务并调用写入器保存结果"""

    def __init__(self,
                 max_workers: int = 5,
                 batch_size: int = 1000,
                 file_path: str = "batch_results.txt"):
        self.max_workers = max_workers  # 线程池大小
        self.batch_size = batch_size  # 每批任务数量
        self.writer = BatchFileWriter(file_path)  # 批次写入器

    def process_batches(self, jobs: List[Tuple[Callable, tuple, dict]]) -> List[dict]:
        """
        按批次处理所有任务，并每批写入一次文件

        :param jobs: 所有任务的列表，每个任务为 (函数, 位置参数, 关键字参数)
        """
        total_jobs = len(jobs)
        print(f"总任务数: {total_jobs}，每批处理 {self.batch_size} 个，开始执行...")
        start_time = time.time()
        total_batch_list=[]
        # 按批次拆分任务
        for batch_idx in range(0, total_jobs, self.batch_size):
            # 提取当前批次的任务（最后一批可能不足batch_size）
            batch_jobs = jobs[batch_idx: batch_idx + self.batch_size]
            current_batch_num = batch_idx // self.batch_size + 1
            print(f"\n开始处理第 {current_batch_num} 批任务（{len(batch_jobs)} 个）")

            # 用线程池执行本批次任务
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                # 提交本批次的所有任务
                futures = [
                    executor.submit(job, *args, **kwargs)
                    for job, args, kwargs in batch_jobs
                ]

                # 收集本批次的结果
                batch_results = []
                for future in futures:
                    try:
                        result = future.result()  # 获取任务返回值
                        batch_results.append(str(result))  # 转为字符串便于写入
                    except Exception as e:
                        # 捕获任务中的异常，作为结果记录
                        batch_results.append(f"任务执行失败: {str(e)}")

            # 写入本批次的结果到文件
            self.writer.write_batch(batch_results)
            total_batch_list.extend(batch_results)
            print(f"第 {current_batch_num} 批任务处理完成，已写入文件")

        end_time = time.time()
        print(f"\n所有任务处理完成！总耗时: {end_time - start_time:.2f} 秒")
        print(f"结果已保存到: {self.writer.file_path}")
        return total_batch_list

# ------------------------------
# 示例使用
# ------------------------------
if __name__ == "__main__":
    # 1. 定义一个示例任务函数（返回需要保存的结果）
    def sample_job(job_id: int) -> str:
        """模拟任务：处理后返回结果字符串"""
        # 模拟处理耗时（0.001-0.01秒）
        time.sleep(0.001 + (job_id % 10) * 0.001)
        return f"任务 {job_id} 处理成功（线程: {threading.current_thread().name}）"


    # 2. 生成10000个任务（每个任务为 (函数, 位置参数, 关键字参数)）
    total_jobs = 10000
    all_jobs = [
        (sample_job, (i,), {})
        for i in range(1, total_jobs + 1)
    ]

    # 3. 初始化处理器并执行
    processor = BatchJobProcessor(
        max_workers=8,  # 8个线程并行处理
        batch_size=1000,  # 每1000个任务为一批
        file_path="job_results.txt"  # 结果文件路径
    )
    processor.process_batches(all_jobs)