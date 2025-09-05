import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor


# 跨平台文件锁实现
class FileLock:
    def __init__(self, file_path):
        self.file_path = file_path
        self.lock_file = f"{file_path}.lock"
        self.lock_fd = None

    def acquire(self):
        # 创建锁文件
        self.lock_fd = os.open(self.lock_file, os.O_CREAT | os.O_WRONLY)

        # 根据操作系统选择锁方式
        if os.name == 'posix':  # Linux/macOS
            import fcntl
            fcntl.flock(self.lock_fd, fcntl.LOCK_EX)  # 排他锁
        elif os.name == 'nt':  # Windows
            import msvcrt
            msvcrt.locking(self.lock_fd, msvcrt.LK_LOCK, 1)  # 锁定1字节

    def release(self):
        if self.lock_fd:
            if os.name == 'posix':
                import fcntl
                fcntl.flock(self.lock_fd, fcntl.LOCK_UN)  # 释放锁
            elif os.name == 'nt':
                import msvcrt
                msvcrt.locking(self.lock_fd, msvcrt.LK_UNLCK, 1)  # 解锁

            os.close(self.lock_fd)
            self.lock_fd = None
            # 删除锁文件
            if os.path.exists(self.lock_file):
                os.remove(self.lock_file)

    def __enter__(self):
        self.acquire()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()


# 线程安全的文件写入函数
def thread_safe_write(file_path, data):
    with FileLock(file_path), open(file_path, 'a', encoding='utf-8') as f:
        f.write(data + '\n')


# 示例任务函数
def process_job(job_id):
    # 模拟任务处理
    time.sleep(0.01)
    result = f"任务 {job_id} 处理完成 (线程: {threading.current_thread().name})"

    # 写入结果到文件
    thread_safe_write('job_results.txt', result)
    return result


if __name__ == "__main__":
    num_jobs = 1000  # 1000个任务
    max_workers = 10  # 10个线程

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # 提交所有任务
        futures = [executor.submit(process_job, i) for i in range(1, num_jobs + 1)]

        # 等待所有任务完成
        for future in futures:
            future.result()

    print(f"所有 {num_jobs} 个任务已完成，结果已保存到 job_results.txt")
