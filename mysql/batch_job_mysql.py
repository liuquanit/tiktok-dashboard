import time
import threading
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Callable, Any, Tuple, Optional
import pymysql
from dbutils.pooled_db import PooledDB
from excel.save_to_excel import save_dict_list_to_excel_strict_order, save_dict_to_excel_strict_order

# MySQL配置 - 请根据实际环境修改
MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'Zzkroot123',
    'database': 'tiktok',
    'charset': 'utf8mb4',
    'maxconnections': 20,  # 连接池最大连接数
    'cursorclass': pymysql.cursors.DictCursor
}


class MySQLBatchWriter:
    """MySQL批量写入工具"""

    def __init__(self, db_config: dict):
        # 创建数据库连接池
        self.pool = PooledDB(
            creator=pymysql,
            **db_config
        )


    def get_connection(self):
        """从连接池获取连接"""
        return self.pool.connection()

    def truncate_table(self, table: str) -> None:
        """
        清空表中所有内容（截断表）

        :param table: 要清空的表名
        """
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            # 使用TRUNCATE TABLE清空表，比DELETE更快
            cursor.execute(f"TRUNCATE TABLE {table}")
            conn.commit()
            print(f"表 {table} 已成功清空")

        except Exception as e:
            if conn:
                conn.rollback()
            print(f"清空表 {table} 失败: {str(e)}")
            raise
        finally:
            if conn:
                conn.close()  # 归还连接到连接池

    def batch_insert(self, table: str, data_list: List[dict], batch_size: int = 1000) -> int:
        """
        批量插入数据

        :param table: 目标表名
        :param data_list: 要插入的数据列表，每个元素是一个字典
        :param batch_size: 每批插入的记录数
        :return: 成功插入的总记录数
        """
        if not data_list:
            return 0
        # for data in data_list:
        #     print(data)
        # return len(data_list)
        #获取字段名
        fields = list(data_list[0].keys())
        placeholders = ', '.join(['%s'] * len(fields))
        sql = f"INSERT INTO {table} ({', '.join(fields)}) VALUES ({placeholders})"

        total_inserted = 0
        conn = None

        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            # 分批执行插入
            for i in range(0, len(data_list), batch_size):
                batch = data_list[i:i + batch_size]
                # 转换数据格式为元组列表
                values = [tuple(item[field] for field in fields) for item in batch]

                affected = cursor.executemany(sql, values)
                total_inserted += affected

            conn.commit()
            return total_inserted

        except Exception as e:
            if conn:
                conn.rollback()
            print(f"批量插入失败: {str(e)}")
            raise  # 重新抛出异常以便上层处理
        finally:
            if conn:
                conn.close()  # 归还连接到连接池


class BatchJobExecutor:
    """带MySQL批量写入功能的任务执行器"""

    def __init__(self,
                 max_workers: Optional[int] = None,
                 batch_size: int = 1000,
                 db_writer: MySQLBatchWriter = None):
        self._executor = ThreadPoolExecutor(max_workers=max_workers or os.cpu_count() * 2)
        self._batch_size = batch_size
        self._db_writer = db_writer or MySQLBatchWriter(MYSQL_CONFIG)
        self._completed_jobs = 0
        self._total_jobs = 0
        self._lock = threading.Lock()

    def _update_progress(self):
        """更新任务进度"""
        with self._lock:
            self._completed_jobs += 1
            if self._completed_jobs % (max(1, self._total_jobs // 10)) == 0:
                progress = (self._completed_jobs / self._total_jobs) * 100
                print(f"任务进度: {progress:.1f}% ({self._completed_jobs}/{self._total_jobs})")

    def execute_and_save(self,
                         jobs: List[Tuple[Callable, tuple, dict]],
                         result_table: str,
                         truncate_before_insert: bool = False,
                         timeout: Optional[float] = None) -> int:
        """
        执行任务并将结果批量保存到MySQL

        :param jobs: 任务列表
        :param result_table: 保存结果的数据库表名
        :param timeout: 超时时间
        :return: 成功保存的记录数
        """
        self._total_jobs = len(jobs)
        self._completed_jobs = 0
        total_saved = 0

        self.all_result_list=[]

        print(f"开始执行 {self._total_jobs} 个任务，结果将保存到表 {result_table}")
        start_time = time.time()

        try:
            if truncate_before_insert:
                self._db_writer.truncate_table(result_table)
            # 按批次处理任务
            for i in range(0, self._total_jobs, self._batch_size):
                batch_jobs = jobs[i:i + self._batch_size]
                futures = []

                # 提交当前批次任务
                for job, args, kwargs in batch_jobs:
                    future = self._executor.submit(job, *args, **kwargs)
                    future.add_done_callback(lambda _: self._update_progress())
                    futures.append(future)

                # 收集当前批次结果
                batch_results = []
                for future in as_completed(futures, timeout=timeout):
                    try:
                        result = future.result()
                        # 确保结果是字典格式（便于插入数据库）
                        if isinstance(result, dict) and len(result) > 0:
                            batch_results.append(result)
                        elif isinstance(result, list):
                            batch_results.extend(result)
                        else:
                            print("======not matched reason======{}".format(result))

                        #     # print("dict 格式不正确，请检查======start=======")
                        #     # print(result)
                        #     # print("dict 格式不正确，请检查======end=======")

                    except Exception as e:
                        print("异步查询失败错误原因如下:{}".format(result))
                        print(e)
                        # exit(-1)


                # 将当前批次结果写入数据库
                if batch_results:
                    # print("insert into db ")
                    # print(batch_results)
                    saved = self._db_writer.batch_insert(result_table, batch_results)
                    total_saved += saved
                    print(f"批次 {i // self._batch_size + 1} 写入完成，保存 {saved} 条记录")
                    self.all_result_list.extend(batch_results)

        finally:
            self._executor.shutdown(wait=True)

        end_time = time.time()
        print(f"所有任务执行完成！总耗时: {end_time - start_time:.2f}秒")
        print(f"成功保存 {total_saved} 条记录到数据库")

        print(f"开始保存数据到excel")
        save_dict_to_excel_strict_order(
            sheet_name="20250822_17点",
            data_str_list=self.all_result_list,
            excel_path="D://work//fission_0822.xlsx"
        )
        return total_saved


# 示例任务函数 - 返回字典格式结果（便于直接写入数据库）
def process_job(job_id: int) -> dict:
    """模拟任务处理，返回字典格式结果"""
    try:
        # 模拟处理时间
        time.sleep(0.001 + (job_id % 10) * 0.001)

        # 模拟处理结果
        result = {
            'job_id': job_id,
            'status': 'completed',
            'processing_time': 0.001 + (job_id % 10) * 0.001,
            'thread_name': threading.current_thread().name,
            'created_at': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        return result
    except Exception as e:
        return {
            'job_id': job_id,
            'status': 'failed',
            'error_message': str(e),
            'created_at': time.strftime('%Y-%m-%d %H:%M:%S')
        }


if __name__ == "__main__":
    # 1. 准备数据库表（实际使用时应提前创建）
    # 创建结果表的SQL示例：
    # CREATE TABLE IF NOT EXISTS job_results (
    #     id INT AUTO_INCREMENT PRIMARY KEY,
    #     job_id INT NOT NULL,
    #     status VARCHAR(20) NOT NULL,
    #     processing_time FLOAT,
    #     thread_name VARCHAR(100),
    #     error_message TEXT,
    #     created_at DATETIME NOT NULL
    # ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

    # 2. 创建10000个任务
    num_jobs = 10000
    jobs = [
        (process_job, (i,), {})
        for i in range(1, num_jobs + 1)
    ]

    # 3. 执行任务并保存结果
    executor = BatchJobExecutor(
        max_workers=10,  # 对于IO密集型任务可适当增大
        batch_size=1000  # 每1000个任务为一批
    )

    try:
        # 执行任务并将结果写入数据库表
        executor.execute_and_save(
            jobs=jobs,
            result_table='job_results'  # 目标表名
        )
    except Exception as e:
        print(f"执行过程中发生错误: {str(e)}")
