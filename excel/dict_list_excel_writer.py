import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Callable
import openpyxl
from datetime import datetime


class ExcelDictBatchWriter:
    """批量写入字典数据到Excel的工具类，支持按批次次写入"""

    def __init__(self, file_path: str, include_timestamp: bool = False):
        self.file_path = file_path
        self.include_timestamp = include_timestamp  # 是否包含时间戳列
        self.write_lock = threading.Lock()  # 线程安全锁
        self.wb = openpyxl.Workbook()
        self.ws = self.wb.active  # 使用单个sheet
        self.ws.title = "数据汇总"
        self.headers = None  # 表头信息，从第一个字典中获取
        self.current_row = 1  # 当前写入的行号

    def _initialize_headers(self, data_dict: Dict):
        """初始化表头信息"""
        # 表头为字典的键，如果需要可以添加时间戳列
        self.headers = list(data_dict.keys())
        if self.include_timestamp:
            self.headers.append("写入时间")

        # 写入表头
        for col, header in enumerate(self.headers, 1):
            self.ws.cell(row=self.current_row, column=col, value=header)
        self.current_row += 1

    def write_batch(self, batch_data: List[Dict]) -> None:
        """
        批量写入数据到Excel

        :param batch_data: 字典列表，每个字典代表一行数据
        """
        if not batch_data:
            return

        with self.write_lock:
            # 如果是第一次写入，初始化表头
            if self.headers is None:
                self._initialize_headers(batch_data[0])

            # 写入批次数据
            for data_dict in batch_data:
                # 检查数据字典的键是否与表头一致（排除时间戳列）
                data_keys = set(data_dict.keys())
                header_keys = set(self.headers)
                if self.include_timestamp:
                    header_keys.remove("写入时间")

                if data_keys != header_keys:
                    missing = header_keys - data_keys
                    extra = data_keys - header_keys
                    error_msg = f"数据字典的键与表头不一致: 缺少{missing}，多出{extra}"
                    raise ValueError(error_msg)

                # 填充数据
                for col, key in enumerate(self.headers, 1):
                    # 如果是时间戳列单独处理
                    if key == "写入时间" and self.include_timestamp:
                        self.ws.cell(
                            row=self.current_row,
                            column=col,
                            value=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        )
                    else:
                        # 处理嵌套字典的情况
                        value = data_dict.get(key)
                        if isinstance(value, dict):
                            # 将嵌套字典转换为字符串
                            value = str(value)
                        self.ws.cell(row=self.current_row, column=col, value=value)

                self.current_row += 1

            # 保存文件
            self.wb.save(self.file_path)


class DictDataProcessor:
    """字典数据处理器，多线程处理数据并批量写入Excel"""

    def __init__(self,
                 file_path: str,
                 max_workers: int = 5,
                 batch_size: int = 200,
                 include_timestamp: bool = False):
        self.max_workers = max_workers  # 线程池大小
        self.batch_size = batch_size  # 每批处理的数量
        self.writer = ExcelDictBatchWriter(
            file_path=file_path,
            include_timestamp=include_timestamp
        )

    def process_data(self, data_list: List[Dict], process_func: Callable = None) -> None:
        """
        处理数据列表并写入Excel

        :param data_list: 要处理的字典列表
        :param process_func: 可选的处理函数，用于在写入前处理每个字典
        """
        total_data = len(data_list)
        print(f"总数据量: {total_data}，每批处理 {self.batch_size} 个，开始执行...")
        start_time = time.time()

        # 按批次拆分数据
        for batch_idx in range(0, total_data, self.batch_size):
            # 提取当前批次的数据
            batch_data = data_list[batch_idx: batch_idx + self.batch_size]
            current_batch_num = batch_idx // self.batch_size + 1
            print(f"\n开始处理第 {current_batch_num} 批数据（{len(batch_data)} 个）")

            # 如果有处理函数，使用线程池并行处理本批次数据
            if process_func:
                with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                    # 提交本批次的所有处理任务
                    futures = [executor.submit(process_func, item) for item in batch_data]

                    # 收集处理结果
                    processed_batch = []
                    for future in futures:
                        try:
                            result = future.result()
                            processed_batch.append(result)
                        except Exception as e:
                            print(f"处理数据时出错: {str(e)}")
            else:
                # 没有处理函数，直接使用原始数据
                processed_batch = batch_data

            # 写入本批次的结果到Excel
            self.writer.write_batch(processed_batch)
            print(f"第 {current_batch_num} 批数据已写入Excel")

        end_time = time.time()
        print(f"\n所有数据处理完成！总耗时: {end_time - start_time:.2f} 秒")
        print(f"结果已保存到: {self.writer.file_path}")


# ------------------------------
# 示例使用
# ------------------------------
if __name__ == "__main__":
    # 假设这是你的10000个字典的列表（这里使用你提供的部分数据作为示例）
    # 实际使用时替换为你的完整数据列表

    sample_data={'id': 1870754875, 'name': 'spark-db2hive-logistic_dp__ldp_mst_eta', 'taskId': 105676043, 'version': 1, 'flow': False, 'virtual': False, 'flowId': -1, 'flowTaskId': -1, 'schedule': '2025-08-01 16:00:00', 'taskTimeFormat': '2025-08-01 16:00', 'statusAlias': 'failed', 'status': 5, 'statusDesc': '执行失败', 'statusDescCode': 31, 'submitTime': '2025-08-01 17:23:12', 'startTime': '2025-08-01 17:23:13', 'endTime': '2025-08-01 17:26:02', 'scheduleRunTime': '2025-08-01 17:23:11', 'priority': 'super_high', 'type': 'spark', 'cronExpression': '0 0,17 * * *', 'owner': 'quedi.fakhrusy', 'ownerDisplayName': 'quedi.fakhrusy', 'frequency': 'hourly', 'frequencyName': '小时级', 'runTypeAlias': 'system', 'runType': 1, 'region': 'va', 'dc': None, 'clusterName': 'vyodel01', 'queue': 'root.toko_de_dw', 'consumeTime': '2m 50s ', 'avgConsumeTime': None, 'scheduleIp': '2', 'parentRelationNodes': None, 'relationId': 1707886256, 'projectId': 3377, 'workId': '36', 'workName': None, 'createTime': '2025-08-01 17:18:12.000', 'earliestBackfillTime': None, 'sourceType': None, 'roles': None, 'triggerId': 21626911, 'retryCount': 3, 'businessId': None, 'runCount': 4, 'loopCount': 1, 'dependencyType': 'depend_upstream_all', 'projectName': None, 'distanceToBaseIns': None, 'level': None, 'location': 'i18n', 'hasAuth': None, 'adminUserOrDepartmentNames': None, 'isBinlogDump': None, 'lookbackNoteType': 'allow', 'cautionConfirmType': 'default', 'lookbackNotes': None, 'inputParams': [{'order': None, 'taskId': None, 'flowTaskId': None, 'isFlow': None, 'taskName': None, 'projectId': None, 'projectName': None, 'name': 'task_name', 'value': 'task_name', 'paramId': None, 'paramValue': 'ldp_mst_eta', 'type': 'task_custom', 'typeString': None, 'description': None, 'hasAuth': None, 'debugVal': None}, {'order': None, 'taskId': None, 'flowTaskId': None, 'isFlow': None, 'taskName': None, 'projectId': None, 'projectName': None, 'name': 'db_name', 'value': 'db_name', 'paramId': None, 'paramValue': 'tokopedia-logistic-data-platform', 'type': 'task_custom', 'typeString': None, 'description': None, 'hasAuth': None, 'debugVal': None}, {'order': None, 'taskId': None, 'flowTaskId': None, 'isFlow': None, 'taskName': None, 'projectId': None, 'projectName': None, 'name': 'query', 'value': 'query', 'paramId': None, 'paramValue': 'select * from public.ldp_mst_eta', 'type': 'task_custom', 'typeString': None, 'description': None, 'hasAuth': None, 'debugVal': None}, {'order': None, 'taskId': None, 'flowTaskId': None, 'isFlow': None, 'taskName': None, 'projectId': None, 'projectName': None, 'name': 'hive_table_name', 'value': 'hive_table_name', 'paramId': None, 'paramValue': 'toko_de.tokopedia_logistic_dp__ldp_mst_eta_hf', 'type': 'task_custom', 'typeString': None, 'description': None, 'hasAuth': None, 'debugVal': None}], 'tags': [], 'slaOffset': None, 'slaTime': None, 'crossRegion': None, 'crossRedirectTaskUrl': None, 'computeUnit': None, 'engineId': 0, 'engineType': 'DEFAULT', 'engineName': '', 'trackingUrlsWithType': None, 'extensionPoint': None, 'dumpConf': None, 'binlogSourceType': None, 'taskPlatformType': 'DORADO', 'dbusSrc': None, 'dbusDst': None, 'mirrorSrc': None, 'mirrorDst': None, 'dbusTaskParams': None, 'mirrorTaskParams': None, 'log_summary': {'exception': None, 'trackingUrls': ['https://cloud-i18n.bytedance.net/megatron/jobs/application_1753835792995_4204340/va?region=va']}, 'log_diagnostics': {'diagnostics': {'instanceId': 1870754875, 'status': 'FAILED', 'statusAlias': 'FAILED_RETRY', 'statusAliasStr': '', 'runningTime': 170, 'runningTimeFormatStr': '2m 50s ', 'rateThanLast': -85.5, 'rateThanAvg': -85.4, 'diagnoseResult': None}}, 'log_details': '2025-08-01T17:18:11.535 INFO  Instance 1870754875 for retry created.\n2025-08-01T17:18:11.537 INFO  S'}
    # 1. 如果你需要在写入前处理每个字典，可以定义处理函数
    def process_dict(item: Dict) -> Dict:
        """示例处理函数：可以在这里对字典进行清洗、转换等操作"""
        # 模拟处理耗时
        time.sleep(0.001)

        # 示例：添加一个新字段
        if 'status' in item:
            status_map = {5: '失败', 1: '成功', 2: '运行中'}
            item['status_text'] = status_map.get(item['status'], '未知')

        return item


    # 2. 初始化处理器
    processor = DictDataProcessor(
        file_path="dict_data_results.xlsx",
        max_workers=2,  # 8个线程并行处理
        batch_size=200,  # 每200个字典为一批
        include_timestamp=True  # 包含写入时间戳
    )

    # 3. 处理并写入数据（如果不需要处理，第二个参数可以省略）
    processor.process_data(
        data_list=sample_data,  # 替换为你的完整数据列表
        process_func=process_dict  # 可选的处理函数
    )
