import re
from typing import List


def extract_errors_with_context(log_str: str, context_lines: int = 10) -> str:
    """
    从Spark日志中提取错误信息（包含ERROR、FATAL、Exception、fail）及前后上下文

    :param log_str: 原始Spark日志字符串
    :param context_lines: 错误前后保留的行数，默认10行
    :return: 包含错误及上下文的拼接字符串，保留换行格式
    """
    # 1. 按行分割日志，保留原始行号（从1开始）
    log_lines = log_str.split('\n')
    total_lines = len(log_lines)
    if total_lines == 0:
        return "日志内容为空"

    # 2. 定义错误关键词模式（不区分大小写）
    error_pattern = re.compile(r'(error|fatal|exception)', re.IGNORECASE)

    # 3. 找出所有包含错误关键词的行号
    error_line_numbers = []
    for line_num in range(total_lines):
        if error_pattern.search(log_lines[line_num]):
            error_line_numbers.append(line_num)  # 记录0-based行号

    # 4. 提取每个错误的上下文（去重处理，避免重叠上下文重复提取）
    processed_ranges = []
    error_blocks: List[str] = []

    for error_line in error_line_numbers:
        # 计算上下文范围（确保不越界）
        start_line = max(0, error_line - 1)
        end_line = min(total_lines - 1, error_line + context_lines)

        # 检查是否与已处理范围重叠，避免重复提取
        overlap = False
        for (s, e) in processed_ranges:
            if not (end_line < s or start_line > e):
                overlap = True
                break
        if overlap:
            continue

        # 标记为已处理
        processed_ranges.append((start_line, end_line))

        # 提取上下文并添加行号标识
        block: List[str] = []
        block.append(f"===== 错误位置：原始行号 {error_line + 1} 开始 =====")  # 转换为1-based行号
        for line_num in range(start_line, end_line + 1):
            # 行号+1转换为1-based，方便与原始日志对应
            block.append(f"{line_num + 1}: {log_lines[line_num]}")
        block.append(f"===== 错误位置：原始行号 {error_line + 1} 结束 =====\n")

        error_blocks.append('\n'.join(block))

    # 5. 拼接所有错误块
    if not error_blocks:
        return "未找到错误信息"
    return '\n'.join(error_blocks)


# 示例用法
if __name__ == "__main__":
    # 示例Spark日志（包含多个错误）
    sample_spark_log = """2025-08-02T00:22:41.832 INFO  Instance 1872091971 for retry created.
2025-08-02T00:22:41.834 INFO  Scheduling next retry for old instance 1872085609, retry time 2025-08-02T00:27:42, new Instance 1872091971
2025-08-02T00:22:41.850 INFO  Will check instance 1872091971 at its schedule run time: 2025-08-02T00:27:42
2025-08-02T00:27:42.007 INFO  skip generate next period instances for 1872091971, cause current attemptId is 3
2025-08-02T00:27:42.007 INFO  Start checking parent for instance: 1872091971
2025-08-02T00:27:42.008 INFO  Starting to get parents of instance 1872091971
2025-08-02T00:27:42.033 INFO  Parents of instance 1872091971: []
2025-08-02T00:27:42.033 INFO  instance 1872091971 has no parents to check
2025-08-02T00:27:42.036 INFO  Instance 1872091971 is ready.
2025-08-02T00:27:42.036 INFO  Starting to check quota of instance 1872091971.
2025-08-02T00:27:42.053 INFO  Instance 1872091971 scheduled by new distributed scheduler, and will by scheduled at 2025-08-02T00:27:42.043
2025-08-02T00:27:42.331 INFO  instance [1872091971] hit rule [52]
2025-08-02T00:27:42.353 INFO  instance [1872091971] hit rule [52]
2025-08-02T00:27:42.354 INFO  instance [1872091971] passed quota-limit, start submitting
2025-08-02T00:27:42.355 INFO  try submit instance: 1872091971 by submitter: com.bytedance.dorado.common.dispatcher.submitter.WorkerSubmitter$$EnhancerByGuice$$c2b02b6f
2025-08-02T00:27:42.359 INFO  Instance 1872091971 submitted to worker DistributedService(id=37, host=10.223.148.31, port=9663, reloaded=true, preReloaded=true, quantityReloaded=true, preQuantityReloaded=true, enableExpired=true, timeoutMills=600000, healthy=true, updateTime=1754094462289).
Instance 1872091971 polled to execute
2025-08-02T00:27:43.518 INFO  instance 1872091971 pass gray rule check, will be processed by tqs processor!
get ins code url by region: https://tosv.byted.org/obj/dp-dorado-va/prod/udf/200043307/2/spark-gec.ini
2025-08-02T00:27:43.552 INFO  using tqs cluster mode
2025-08-02T00:27:43.574 INFO  equipping tqsClientWithBBS using cluster va_priest under region i18n

2025-08-02T00:27:43.580 INFO  instance[1872091971] pre-execute finished
2025-08-02T00:27:43.580 INFO  =================================================================
2025-08-02T00:27:43.668 INFO  tqs job of instance 1872091971 submitted with jobId 754789436 and cluster va_priest
job info: id: "754789436"
type: "SPARK"
status: "SUBMITTING"

2025-08-02T00:27:48.697 INFO  ApplicationId: 754789436, State: 'SUBMITTING'
2025-08-02T00:27:53.710 INFO  ApplicationId: 754789436, State: 'SUBMITTING'
2025-08-02T00:27:58.720 INFO  ApplicationId: 754789436, State: 'SUBMITTING'
2025-08-02T00:28:03.731 INFO  ApplicationId: 754789436, State: 'SUBMITTING'
2025-08-02T00:28:08.755 INFO  ApplicationId: 754789436, State: 'SUBMITTING'
2025-08-02T00:28:13.764 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:28:13.765 INFO  Application ID: application_1753835792995_4652660, Application Tracking URL: https://vyodel01-megarm.tiktok-row.net/proxy/application_1753835792995_4652660/
Start sync ffs launch log from offset 0, from url: https://tqs-i18n-priest-dl.bytedance.net/download/results/20250802/00/dp-547a6dbb88-5f744794f5-dgrxq/754789436_h9f3dDgx5Qw3DgPX.submit.log.
Start to submit spark task, cmd=/opt/tiger/spark_deploy/spark-stable/bin/spark-submit --master yarn --deploy-mode cluster --name dorado_spark_105676735_20250801230000_quedi.fakhrusy --conf spark.tqsTag.spark.app.name=user --conf spark.tqsTag.spark.dorado.job.taskTime=user --conf spark.tqsTag.spark.yarn.tags=user --conf spark.tqsTag.spark.driver.memory=user --conf spark.yarn.appMasterEnv.TCE_PSM=data.toko.de --conf spark.yarn.priority=3 --conf spark.tqsTag.spark.prefer.ipv6=tqs_batch_jar --conf spark.driver.prefer.ipv6=true --conf spark.tqsTag.spark.dynamicAllocation.enabled=user --conf spark.tqsTag.spark.yarn.executor.memoryOverhead=user --conf spark.tqsTag.spark.version=user --conf spark.tqsTag.spark.yarn.driver.memoryOverhead=user --conf spark.dynamicAllocation.minExecutors=1 --conf spark.yarn.executor.memoryOverhead=2g --conf spark.tqsTag.spark.dynamicAllocation.minExecutors=user --conf spark.yarn.queue=root.toko_de_dw --conf spark.tqsTag.spark.yarn.priority=user --conf spark.driver.memory=2g --conf spark.tqsTag.spark.yarn.submit.waitAppCompletion=tqs_batch_jar --conf spark.driver.cores=4 --conf spark.yarn.driver.memoryOverhead=8g --conf spark.yarn.maxAppAttempts=2 --conf spark.tqsTag.spark.tqs.internal.tqsId=tqs_batch_jar --conf spark.app.name=dorado_spark_105676735_20250801230000_quedi.fakhrusy --conf spark.tqsTag.spark.executor.memory=user --conf spark.hadoop.yarn.cluster.name=vyeodel01 --conf spark.tqsTag.spark.yarn.queue.label=user --conf spark.tqsTag.spark.hadoop.yarn.cluster.name=user --conf spark.tqsTag.spark.yarn.appMasterEnv.TCE_PSM=tqs_batch_jar --conf spark.version=3.0 --conf spark.dorado.job.taskTime=20250801 23:00:00 --conf spark.tqsTag.spark.executorEnv.TCE_PSM=tqs_batch_jar --conf spark.prefer.ipv6=true --conf spark.dynamicAllocation.enabled=true --conf spark.executorEnv.TCE_PSM=data.toko.de --conf spark.yarn.queue.label= --conf spark.tqsTag.spark.yarn.maxAppAttempts=user --conf spark.tqsTag.spark.driver.cores=user --conf spark.dynamicAllocation.initialExecutors=1 --conf spark.executor.instances=2 --conf spark.tqsTag.spark.dynamicAllocation.initialExecutors=user --conf spark.executor.memory=2g --conf spark.tqsTag.spark.dynamicAllocation.maxExecutors=user --conf spark.hadoop.yarn.client.application-metadata-file.save-path=app.metadata --conf spark.tqsTag.spark.driver.prefer.ipv6=tqs_batch_jar --conf spark.executor.cores=2 --conf spark.yarn.submit.waitAppCompletion=false --conf spark.tqsTag.spark.executor.cores=user --conf spark.dynamicAllocation.maxExecutors=50 --conf spark.yarn.tags=job=dorado_105676735,platform=dorado,grade=3,dorado_priority_code=D3,link=https://dataleap-va.tiktok-row.net/dorado/instance?project=i18n_3377&query=105676735&schedule=2025-08-01%2023:00&scheduleEnd=2025-08-01%2023:00,instanceId=1872091971,taskType=spark,attempt_id=3,ad_hoc=false,task_frequency=hourly,task_trigger_type=system,is_backfill=0,source_vregion=i18n --conf spark.tqsTag.spark.executor.instances=user --conf spark.tqs.internal.tqsId=754789436 --conf spark.tqsTag.spark.hadoop.yarn.client.application-metadata-file.save-path=user --conf spark.tqsTag.spark.yarn.queue=user --jars /opt/tiger/tqs_deploy/data/20250802/00/dp-547a6dbb88-5f744794f5-dgrxq/754789436_h9f3dDgx5Qw3DgPX_resource//opt/tiger/toko/compile_path/spark-rdbms-to-hive-0.0.1.jar --files https://tosv.byted.org/obj/dp-dorado-va/prod/udf/200043307/2/spark-gec.ini --class com.bytedance.spark.Main /opt/tiger/tqs_deploy/data/20250802/00/dp-547a6dbb88-5f744794f5-dgrxq/754789436_h9f3dDgx5Qw3DgPX_resource//opt/tiger/toko/compile_path/spark-rdbms-to-hive-0.0.1.jar --name spark-tokopedia-logistic-dp__ldp_mst_eta_premium-20250801-23 --files /opt/tiger/dorado-executor/spark-gec.ini --dbHost tkpd-transit-proxy-gcp-sg-prod.byted.org --dbType postgresql --dbName tokopedia-logistic-data-platform --tableName ldp_mst_eta_premium --customQuery SELECT * FROM public.ldp_mst_eta_premium --dbPort 5646 --credLoc spark-gec.ini --hiveTableName toko_de.ods_tokopedia_logistic_dp__ldp_mst_eta_premium_hf --partitionDate 20250801 --partitionHour 23 --env production --ttl 3 
set SPARK_CONF_DIR to /opt/tiger/spark_deploy/spark-stable/conf-va ...
25/08/02 00:27:46 WARN SparkConf: The configuration key 'spark.scheduler.listenerbus.eventqueue.size' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.scheduler.listenerbus.eventqueue.capacity' instead.
25/08/02 00:27:46 WARN SparkConf: The configuration key 'spark.yarn.executor.memoryOverhead' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.executor.memoryOverhead' instead.
25/08/02 00:27:46 WARN SparkConf: The configuration key 'spark.yarn.driver.memoryOverhead' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.driver.memoryOverhead' instead.
25/08/02 00:27:47 WARN SparkConf: The configuration key 'spark.scheduler.listenerbus.eventqueue.size' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.scheduler.listenerbus.eventqueue.capacity' instead.
25/08/02 00:27:47 WARN SparkConf: The configuration key 'spark.yarn.executor.memoryOverhead' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.executor.memoryOverhead' instead.
25/08/02 00:27:47 WARN SparkConf: The configuration key 'spark.yarn.driver.memoryOverhead' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.driver.memoryOverhead' instead.
25/08/02 00:27:47 WARN SparkConf: The configuration key 'spark.scheduler.listenerbus.eventqueue.size' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.scheduler.listenerbus.eventqueue.capacity' instead.
25/08/02 00:27:54 WARN HttpClient: HttpClient thread to clean expired connections failed.
java.lang.InterruptedException: sleep interrupted
	at java.lang.Thread.sleep(Native Method)
	at org.apache.hadoop.yarn.util.httpclient.HttpClient.lambda$init$6(HttpClient.java:208)
	at java.lang.Thread.run(Thread.java:748)
25/08/02 00:27:54 WARN FeatureGray: Get root.toko_de_dw's clusterName from Megatron Api: vyodel01
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature v6R, and set spark.driver.prefer.ipv6=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature v6R, and set spark.driver.prefer.ipv6=true,spark.prefer.ipv6=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature v6R, and set spark.driver.prefer.ipv6=true,spark.prefer.ipv6=true,spark.yarn.appMasterEnv.SPARK_GET_LOCAL_IP_FROM_ENV=bytedance
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature parquetFilterFix, and set spark.hadoop.parquet.filter.columnindex.enabled=false
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature parquetFilterFix, and set spark.hadoop.parquet.filter.columnindex.enabled=false,spark.hadoop.parquet.filter.bloom.enabled=false
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature hssReject, and set spark.shuffle.hdfs.enabled=false
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature hssReject, and set spark.shuffle.hdfs.enabled=false,spark.shuffle.hdfs.forceDisable=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature currentLimitSSD, and set spark.shuffle.currentLimit.enabled=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature blacklistSSD, and set spark.blacklist.enabled=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature blacklistSSD, and set spark.blacklist.enabled=true,spark.blacklist.application.maxFailedNodes=25
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature blacklistSSD, and set spark.blacklist.enabled=true,spark.blacklist.application.maxFailedNodes=25,spark.blacklist.stage.maxFailedNodes=25
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature blacklistSSD, and set spark.blacklist.enabled=true,spark.blacklist.application.maxFailedNodes=25,spark.blacklist.stage.maxFailedNodes=25,spark.blacklist.application.fetchFailure.enabled=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature reslake, and set spark.yarn.reslake.enable=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature essCleanShuffle, and set spark.shuffle.service.removeShuffle=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ESSTuningSSD, and set spark.shuffle.io.maxRetries=3
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ESSTuningSSD, and set spark.shuffle.io.maxRetries=3,spark.shuffle.io.retryWait=5s
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ESSTuningSSD, and set spark.shuffle.io.maxRetries=3,spark.shuffle.io.retryWait=5s,spark.shuffle.io.connectionTimeout=600s
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ESSTuningSSD, and set spark.shuffle.io.maxRetries=3,spark.shuffle.io.retryWait=5s,spark.shuffle.io.connectionTimeout=600s,spark.shuffle.io.connectionMaxRetries=10
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature sb, and set spark.executor.maxShuffleWriteSize=20G
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ioMonitor, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_ALL=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ioMonitor, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_ALL=true,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_EMIT_LOG_ENABLED=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ioMonitor, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_ALL=true,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_EMIT_LOG_ENABLED=true,spark.executorEnv.HDFS_IO_MONITOR_TRACE_ALL=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ioMonitor, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_ALL=true,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_EMIT_LOG_ENABLED=true,spark.executorEnv.HDFS_IO_MONITOR_TRACE_ALL=true,spark.executorEnv.HDFS_IO_MONITOR_EMIT_LOG_ENABLED=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ioDb, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ioDb, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_DATABUS_CHANNEL=hdfs_iomonitor_va_trace_channel
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ioDb, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_DATABUS_CHANNEL=hdfs_iomonitor_va_trace_channel,spark.executorEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ioDb, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_DATABUS_CHANNEL=hdfs_iomonitor_va_trace_channel,spark.executorEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel,spark.executorEnv.HDFS_IO_MONITOR_TRACE_DATABUS_CHANNEL=hdfs_iomonitor_va_trace_channel
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature aT, and set spark.yarn.am.waitTime=300s
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature in_collect, and set spark.sql.input.detail.collect.enabled=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature rpcauth, and set spark.authenticate=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature paimonDDLPlugin, and set spark.sql.hiveCatalog.plugins=org.apache.paimon.spark.catalog.PaimonSparkCatalogPlugin
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature spark_jar_tuning, and set spark.hadoop.yarn.batch.smart.resource.host=https://batch-smart-resource-va.byted.org
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature support_mv_v2, and set spark.sql.materialized.view.version=v2
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature in_collect, and set spark.sql.input.detail.collect.enabled=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature materialized_view_thread, and set spark.sql.materialized.view.thread.enable=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature bytelake_memtable, and set spark.bytelake.memtable.projected.columnar.batch.enabled=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature bytelake_memtable, and set spark.bytelake.memtable.projected.columnar.batch.enabled=true,spark.hoodie.bts.cluster.skip.tcc.enabled=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open,spark.sql.analyzer.support.nonsessioncatalog.first=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open,spark.sql.analyzer.support.nonsessioncatalog.first=true,spark.sql.catalog.paimon.metastore=hive
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open,spark.sql.analyzer.support.nonsessioncatalog.first=true,spark.sql.catalog.paimon.metastore=hive,spark.sql.catalog.adapter.class=org.apache.spark.sql.hive.plugins.HmsCatalogAdaptor
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open,spark.sql.analyzer.support.nonsessioncatalog.first=true,spark.sql.catalog.paimon.metastore=hive,spark.sql.catalog.adapter.class=org.apache.spark.sql.hive.plugins.HmsCatalogAdaptor,spark.sql.alter.table.replace.column.v1.catalog.set=paimon
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open,spark.sql.analyzer.support.nonsessioncatalog.first=true,spark.sql.catalog.paimon.metastore=hive,spark.sql.catalog.adapter.class=org.apache.spark.sql.hive.plugins.HmsCatalogAdaptor,spark.sql.alter.table.replace.column.v1.catalog.set=paimon,spark.sql.expand.identity.by.catalog.name.check.enabled=true
25/08/02 00:27:54 WARN FeatureGray: Hit gray feature ignoreTempPath, and set spark.sql.insert.ignoreTempPath.enabled=true
25/08/02 00:27:54 WARN Utils: tag: gray_features=v6R&parquetFilterFix&hssReject&currentLimitSSD&blacklistSSD&reslake&essCleanShuffle&ESSTuningSSD&sb&ioMonitor&ioDb&aT&in_collect&rpcauth&paimonDDLPlugin&spark_jar_tuning&support_mv_v2&in_collect&materialized_view_thread&bytelake_memtable&pcetl&ignoreTempPath exceeded maximum allowed length (256), so truncate it.
Spark Command: /usr/local/jdk/bin/java -cp /opt/tiger/spark_deploy/spark-3.0/conf-va/:/opt/tiger/spark_deploy/spark-3.0/jars/*:/opt/tiger/yarn_deploy/hadoop/conf/ -XX:+UseG1GC -XX:-UseGCOverheadLimit -XX:ParallelGCThreads=4 -XX:ConcGCThreads=4 -Xms104857600 -Xmx104857600 -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/opt/tiger/tqs_deploy/run/ -Dlog4j.configuration=/opt/tiger/spark_deploy/spark-3.0/conf-va/log4j-driver.properties -Djava.net.preferIPv6Addresses=true org.apache.spark.deploy.SparkSubmit --master yarn --deploy-mode cluster --conf spark.tqsTag.spark.app.name=user --conf spark.tqsTag.spark.dorado.job.taskTime=user --conf spark.tqsTag.spark.yarn.tags=user --conf spark.tqsTag.spark.driver.memory=user --conf spark.yarn.appMasterEnv.TCE_PSM=data.toko.de --conf spark.yarn.priority=3 --conf spark.tqsTag.spark.prefer.ipv6=tqs_batch_jar --conf spark.driver.prefer.ipv6=true --conf spark.tqsTag.spark.dynamicAllocation.enabled=user --conf spark.tqsTag.spark.yarn.executor.memoryOverhead=user --conf spark.tqsTag.spark.version=user --conf spark.tqsTag.spark.yarn.driver.memoryOverhead=user --conf spark.dynamicAllocation.minExecutors=1 --conf spark.yarn.executor.memoryOverhead=2g --conf spark.tqsTag.spark.dynamicAllocation.minExecutors=user --conf spark.yarn.queue=root.toko_de_dw --conf spark.tqsTag.spark.yarn.priority=user --conf spark.driver.memory=2g --conf spark.tqsTag.spark.yarn.submit.waitAppCompletion=tqs_batch_jar --conf spark.driver.cores=4 --conf spark.yarn.driver.memoryOverhead=8g --conf spark.yarn.maxAppAttempts=2 --conf spark.tqsTag.spark.tqs.internal.tqsId=tqs_batch_jar --conf spark.app.name=dorado_spark_105676735_20250801230000_quedi.fakhrusy --conf spark.tqsTag.spark.executor.memory=user --conf spark.hadoop.yarn.cluster.name=vyeodel01 --conf spark.tqsTag.spark.yarn.queue.label=user --conf spark.tqsTag.spark.hadoop.yarn.cluster.name=user --conf spark.tqsTag.spark.yarn.appMasterEnv.TCE_PSM=tqs_batch_jar --conf spark.version=3.0 --conf spark.dorado.job.taskTime=20250801 23:00:00 --conf spark.tqsTag.spark.executorEnv.TCE_PSM=tqs_batch_jar --conf spark.prefer.ipv6=true --conf spark.dynamicAllocation.enabled=true --conf spark.executorEnv.TCE_PSM=data.toko.de --conf spark.yarn.queue.label= --conf spark.tqsTag.spark.yarn.maxAppAttempts=user --conf spark.tqsTag.spark.driver.cores=user --conf spark.dynamicAllocation.initialExecutors=1 --conf spark.executor.instances=2 --conf spark.tqsTag.spark.dynamicAllocation.initialExecutors=user --conf spark.executor.memory=2g --conf spark.tqsTag.spark.dynamicAllocation.maxExecutors=user --conf spark.hadoop.yarn.client.application-metadata-file.save-path=app.metadata --conf spark.tqsTag.spark.driver.prefer.ipv6=tqs_batch_jar --conf spark.executor.cores=2 --conf spark.yarn.submit.waitAppCompletion=false --conf spark.tqsTag.spark.executor.cores=user --conf spark.dynamicAllocation.maxExecutors=50 --conf spark.yarn.tags=job=dorado_105676735,platform=dorado,grade=3,dorado_priority_code=D3,link=https://dataleap-va.tiktok-row.net/dorado/instance?project=i18n_3377&query=105676735&schedule=2025-08-01%2023:00&scheduleEnd=2025-08-01%2023:00,instanceId=1872091971,taskType=spark,attempt_id=3,ad_hoc=false,task_frequency=hourly,task_trigger_type=system,is_backfill=0,source_vregion=i18n --conf spark.tqsTag.spark.executor.instances=user --conf spark.tqs.internal.tqsId=754789436 --conf spark.tqsTag.spark.hadoop.yarn.client.application-metadata-file.save-path=user --conf spark.tqsTag.spark.yarn.queue=user --class com.bytedance.spark.Main --name dorado_spark_105676735_20250801230000_quedi.fakhrusy --jars /opt/tiger/tqs_deploy/data/20250802/00/dp-547a6dbb88-5f744794f5-dgrxq/754789436_h9f3dDgx5Qw3DgPX_resource//opt/tiger/toko/compile_path/spark-rdbms-to-hive-0.0.1.jar --files https://tosv.byted.org/obj/dp-dorado-va/prod/udf/200043307/2/spark-gec.ini /opt/tiger/tqs_deploy/data/20250802/00/dp-547a6dbb88-5f744794f5-dgrxq/754789436_h9f3dDgx5Qw3DgPX_resource//opt/tiger/toko/compile_path/spark-rdbms-to-hive-0.0.1.jar --name spark-tokopedia-logistic-dp__ldp_mst_eta_premium-20250801-23 --files /opt/tiger/dorado-executor/spark-gec.ini --dbHost tkpd-transit-proxy-gcp-sg-prod.byted.org --dbType postgresql --dbName tokopedia-logistic-data-platform --tableName ldp_mst_eta_premium --customQuery SELECT * FROM public.ldp_mst_eta_premium --dbPort 5646 --credLoc spark-gec.ini --hiveTableName toko_de.ods_tokopedia_logistic_dp__ldp_mst_eta_premium_hf --partitionDate 20250801 --partitionHour 23 --env production --ttl 3
========================================
25/08/02 00:27:55 WARN Utils: Your hostname, n193-132-021 resolves to a loopback address: 10.193.132.21; using fdbd:dc61:8:465:0:0:0:21 instead (on interface eth0)
25/08/02 00:27:55 WARN Utils: Set SPARK_LOCAL_IP if you need to bind to another address
25/08/02 00:27:55 WARN SparkConf: The configuration key 'spark.scheduler.listenerbus.eventqueue.size' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.scheduler.listenerbus.eventqueue.capacity' instead.
25/08/02 00:27:55 WARN SparkConf: The configuration key 'spark.yarn.executor.memoryOverhead' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.executor.memoryOverhead' instead.
25/08/02 00:27:55 WARN SparkConf: The configuration key 'spark.yarn.driver.memoryOverhead' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.driver.memoryOverhead' instead.
25/08/02 00:27:55 WARN YarnConfiguration: User configuration for cluster name is conflict. (toko in yarn.queue.name != vyeodel01 in yarn.cluster.name). Using default cluster name in queue.
25/08/02 00:27:55 WARN YarnConfiguration: User configuration for cluster name is conflict. (toko in yarn.queue.name != vyeodel01 in yarn.cluster.name). Using default cluster name in queue.
Redirect yarn cluster: vyeodel01 -> toko
25/08/02 00:27:55 WARN SparkConf: The configuration key 'spark.yarn.executor.memoryOverhead' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.executor.memoryOverhead' instead.
25/08/02 00:27:55 WARN SparkConf: The configuration key 'spark.yarn.driver.memoryOverhead' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.driver.memoryOverhead' instead.
25/08/02 00:27:55 WARN SparkConf: The configuration key 'spark.scheduler.listenerbus.eventqueue.size' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.scheduler.listenerbus.eventqueue.capacity' instead.
25/08/02 00:27:56 WARN SparkConf: The configuration key 'spark.yarn.executor.memoryOverhead' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.executor.memoryOverhead' instead.
25/08/02 00:27:56 WARN SparkConf: The configuration key 'spark.yarn.driver.memoryOverhead' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.driver.memoryOverhead' instead.
25/08/02 00:27:56 WARN SparkConf: The configuration key 'spark.scheduler.listenerbus.eventqueue.size' has been deprecated as of Spark 2.3 and may be removed in the future. Please use the new key 'spark.scheduler.listenerbus.eventqueue.capacity' instead.
SLF4J: Failed to load class "org.slf4j.impl.StaticLoggerBinder".
SLF4J: Defaulting to no-operation (NOP) logger implementation
SLF4J: See http://www.slf4j.org/codes.html#StaticLoggerBinder for further details.
Using Spark's default log4j profile: org/apache/spark/log4j-defaults.properties
25/08/02 00:27:57 INFO SecurityManager: Changing view acls to: root,quedi.fakhrusy
25/08/02 00:27:57 INFO SecurityManager: Changing modify acls to: root,quedi.fakhrusy
25/08/02 00:27:57 INFO SecurityManager: Changing view acls groups to: 
25/08/02 00:27:57 INFO SecurityManager: Changing modify acls groups to: 
25/08/02 00:27:57 INFO SecurityManager: SecurityManager: authentication disabled; ui acls disabled; users  with view permissions: Set(root, quedi.fakhrusy); groups with view permissions: Set(); users  with modify permissions: Set(root, quedi.fakhrusy); groups with modify permissions: Set()
submit with spark version: 1.0.1.950 doradoId:dorado_105676735 priorityD3 taskType:spark
25/08/02 00:27:57 INFO SparkSubmitUtils: skip restore config before from migration.
25/08/02 00:27:57 INFO YarnConfiguration: Change cluster to toko (by queue name: yarn.queue.name=root.toko_de_dw)
25/08/02 00:27:57 INFO AbstractDataLoader: INIT CONFIG FOR :batch.spark.config_us, CONFIG_SPACE:default, ENV:Environment{name='default'}
25/08/02 00:27:57 INFO ConsulClient: CURRENT NAME SERVER ENV:[canary, prod]
25/08/02 00:27:57 INFO MetricsCollector: START CREATING TCC CONFIG MAPS:{cluster=va_worker_jar, _psm=data.olap.tqs_worker_jar_va_priest, env_type=tce, deploy_stage=single_dc, pod_name=dp-547a6dbb88-5f744794f5-dgrxq}
25/08/02 00:27:57 INFO AbstractDataLoader: INIT TCC DATA :ConfigContent{configs={spark.feature.rules.cli=[], spark.feature.rules.default=[
  {
    "name": "v6R",
    "keys": ["spark.driver.prefer.ipv6", "spark.prefer.ipv6", "spark.yarn.appMasterEnv.SPARK_GET_LOCAL_IP_FROM_ENV"],
    "values": ["true", "true", "bytedance"],
    "ratio": 1,
    "region": ["va"]
  },
  {
    "name": "parquetFilterFix",
    "keys": [
      "spark.hadoop.parquet.filter.columnindex.enabled",
      "spark.hadoop.parquet.filter.bloom.enabled"
    ],
    "values": [
      "false",
      "false"
    ],
    "region": ["va"],
    "ratio": 1
  },
  {
    "name": "hssReject",
    "keys": [
      "spark.shuffle.hdfs.enabled",
      "spark.shuffle.hdfs.forceDisable"
    ],
    "values": [
      "%%scala",
      "(sc: org.apache.spark.SparkConf) => {",
      "  if (!(sc.get(\"spark.yarn.tags\", \"\").contains(\"grade=1\")) && !(sc.get(\"spark.yarn.tags\", \"\").contains(\"grade=2\"))) {",
      "    List(\"false\", \"true\")",
      "  } else {",
      "    List.empty[String]",
      "  }",
      "}"
    ],
    "ratio": 1,
    "cluster": ["macaw", "momet", "vivid", "mango", "model", "model01", "model09", "vyodel01", "vyodel02"],
    "tag":["disk:ssd"],
    "applicationTag": {
      "job": [
        "!dorado_104524568", "!dorado_debugrun_104524568"
      ]
    }
  },
  {
    "name": "hssRejectNonSlaQ",
    "keys": [
      "spark.shuffle.hdfs.enabled",
      "spark.shuffle.hdfs.forceDisable"
    ],
    "values": [
      "%%scala",
      "(sc: org.apache.spark.SparkConf) => {",
      "  if (!(sc.get(\"spark.yarn.tags\", \"\").contains(\"grade=1\")) && !(sc.get(\"spark.yarn.tags\", \"\").contains(\"grade=2\"))) {",
      "    List(\"false\", \"true\")",
      "  } else {",
      "    List.empty[String]",
      "  }",
      "}"
    ],
    "ratio": 1,
    "queue": ["root.mouse_mouse_abtest_tmp", "root.mouse_ies_dw"],
    "tag":["disk:ssd"]
  },
  {
    "name": "hssRejectQ",
    "keys": [
      "spark.shuffle.hdfs.enabled",
      "spark.shuffle.hdfs.forceDisable"
    ],
    "values": ["false", "true"],
    "ratio": 1,
    "queue": ["root.mouse_growthcore", "root.mouse_data_etl", "root.macaw_ssd_tiktok_dw_log"],
    "tag":["disk:ssd"]
  },
  {
    "name": "css_low_queue",
    "keys": [
      "spark.cloudShuffle.coordinator.address"
    ],
    "values": ["http://css-coordinator-va.byted.org"],
    "ratio": 1,
    "queue": [
      "root.monkey_tea_core", "root.mango_hdd_tiktok_dw"
    ],
    "applicationTag": {
      "dorado_priority_code":["D5", "D4"]
    }
  },
  {
    "name": "css_queue",
    "keys": [
      "spark.cloudShuffle.coordinator.address"
    ],
    "values": [
      "http://css-coordinator-va.byted.org"
    ],
    "ratio": 1,
    "queue": [
      "root.macaw_ch_medium_i18n_cluster", "root.macaw_data.ad", "root.macaw_growth_stats", "root.macaw_search_ads_va", "root.macaw_data_analysis",
      "root.macaw_fans_rec", "root.macaw_eh", "root.macaw_eh_img_search", "root.macaw_eh_picsearch", "root.macaw_ehi",
      "root.macaw_raven", "root.macaw_growth_data", "root.macaw_antispam_offline", "root.macaw_product_sec", "root.macaw_ad_understanding",
      "root.macaw_security_anti_crawler", "root.macaw_videoarch_bytemde", "root.macaw_branding_serving", "root.macaw_pso_serving", "root.macaw_tcm_serving",
      "root.mouse_wallet_reconciliation", "root.mouse_dp_common", "root.mouse_ad_star_i18n", "root.mouse_ad_i18n_joiner", "root.mouse_pangle_antispam"
    ]
  },
  {
    "name": "css_id",
    "keys": [
      "spark.cloudShuffle.coordinator.address"
    ],
    "values": ["http://css-coordinator-va.byted.org"],
    "ratio": 1,
    "applicationTag": {
      "job": [
        "dorado_103927360", "dorado_debugrun_103927360",
        "dorado_105287795", "dorado_debugrun_105287795",
        "dorado_105596748", "dorado_debugrun_105596748",
        "dorado_104402139", "dorado_debugrun_104402139",
        "dorado_103445957", "dorado_debugrun_103445957",
        "dorado_105524740", "dorado_debugrun_105524740",
        "dorado_103898325", "dorado_debugrun_103898325",
        "dorado_104195391", "dorado_debugrun_104195391",
        "dorado_106220217", "dorado_debugrun_106220217",
        "dorado_103871748", "dorado_debugrun_103871748",
        "dorado_103977495", "dorado_debugrun_103977495",
        "dorado_100291334", "dorado_debugrun_100291334",
        "dorado_101005651", "dorado_debugrun_101005651",
        "dorado_106140124", "dorado_debugrun_106140124",
        "dorado_106339246", "dorado_debugrun_106339246",
        "dorado_106130655", "dorado_debugrun_106130655",
        "dorado_106154739", "dorado_debugrun_106154739",
        "dorado_105383537", "dorado_debugrun_105383537",
        "dorado_106321280", "dorado_debugrun_106321280",
        "dorado_103720760", "dorado_debugrun_103720760",
        "dorado_106055858", "dorado_debugrun_106055858",
        "dorado_106125651", "dorado_debugrun_106125651",
        "dorado_101263178", "dorado_debugrun_101263178",
        "dorado_105546755", "dorado_debugrun_105546755",
        "dorado_100251017", "dorado_debugrun_100251017",
        "dorado_105035641", "dorado_debugrun_105035641",
        "dorado_103787967", "dorado_debugrun_103787967",
        "dorado_100367349", "dorado_debugrun_100367349",
        "dorado_100246351", "dorado_debugrun_100246351",
        "dorado_105377224", "dorado_debugrun_105377224",
        "dorado_105091096", "dorado_debugrun_105091096",
        "dorado_104482120", "dorado_debugrun_104482120",
        "dorado_101796863", "dorado_debugrun_101796863",
        "dorado_104838444", "dorado_debugrun_104838444",
        "dorado_105119453", "dorado_debugrun_105119453",
        "dorado_105130899", "dorado_debugrun_105130899",
        "dorado_104301798", "dorado_debugrun_104301798",
        "dorado_104466116", "dorado_debugrun_104466116",
        "dorado_104642418", "dorado_debugrun_104642418",
        "dorado_104902974", "dorado_debugrun_104902974",
        "dorado_104902980", "dorado_debugrun_104902980",
        "dorado_100385378", "dorado_debugrun_100385378",
        "dorado_100282064", "dorado_debugrun_100282064",
        "dorado_100384730", "dorado_debugrun_100384730",
        "dorado_102791941", "dorado_debugrun_102791941",
        "dorado_103556493", "dorado_debugrun_103556493"
      ]
    }
  },
  {
    "name": "currentLimit50",
    "keys": [
      "spark.shuffle.currentLimit.enabled"
    ],
    "values": ["true"],
    "ratio": 0.5,
    "queue": ["root.macaw_ies_dw", "root.momet_tiktok_dw_log", "root.momet_tiktok_dw_log"]
  },
  {
    "name": "currentLimitSSD",
    "keys": [
      "spark.shuffle.currentLimit.enabled"
    ],
    "values": ["true"],
    "ratio": 1,
    "cluster": ["momet", "macaw", "model", "vivid", "model01", "model09", "vyodel01", "vyodel02"],
    "tag":["disk:ssd"],
    "applicationTag": {
      "job": ["!dorado_102759261"]
    }
  },
  {
    "name": "currentLimitSSDnonSla",
    "keys": [
      "spark.shuffle.currentLimit.enabled"
    ],
    "values": ["true"],
    "ratio": 1,
    "cluster": ["mouse"],
    "tag":["disk:ssd"],
    "applicationTag": {
      "grade": ["!1", "!2"]
    }
  },
  {
    "name": "blacklistSSD",
    "keys": [
      "spark.blacklist.enabled",
      "spark.blacklist.application.maxFailedNodes",
      "spark.blacklist.stage.maxFailedNodes",
      "spark.blacklist.application.fetchFailure.enabled"
    ],
    "values": ["true", "25", "25", "true"],
    "region": ["va"],
    "ratio": 1,
    "tag":["disk:ssd"],
    "optionalOnly": true
  },
  {
    "name": "blacklistHDD",
    "keys": [
      "spark.blacklist.enabled",
      "spark.blacklist.failureType",
      "spark.blacklist.application.maxFailedNodes",
      "spark.blacklist.stage.maxFailedNodes"
    ],
    "values": ["true", "true", "25", "25"],
    "region": ["va"],
    "ratio": 1,
    "tag":["disk:hdd"],
    "optionalOnly": true
  },
  {
    "name": "dynTaskCpus",
    "keys": [
      "spark.dynamicTaskCpus.enabled"
    ],
    "values": ["true"],
    "ratio": 1,
    "queue":["root.monkey_hybrid_ecom_dw"],
    "optionalOnly": true
  },
  {
    "name": "reslake",
    "keys": [
      "spark.yarn.reslake.enable"
    ],
    "values": ["true"],
    "ratio": 1,
    "region": ["va"]
  },
  {
    "name": "essCleanShuffle",
    "keys": [
      "spark.shuffle.service.removeShuffle"
    ],
    "values": ["true"],
    "ratio": 1,
    "region": ["va"]
  },
  {
    "name": "shuffleBalance",
    "keys": ["spark.executor.maxShuffleWriteSize"],
    "queue": ["root.mouse_ies_dw"],
    "values": ["20G"],
    "ratio": 1
  },
  {
    "name": "ESSTuningSSD",
    "keys": [
      "spark.shuffle.io.maxRetries",
      "spark.shuffle.io.retryWait",
      "spark.shuffle.io.connectionTimeout",
      "spark.shuffle.io.connectionMaxRetries"
    ],
    "cluster": ["macaw", "momet", "vivid", "mouse", "mango", "model", "model01", "model09", "vyodel01", "vyodel02"],
    "values": ["3", "5s", "600s", "10"],
    "tag":["disk:ssd"],
    "ratio": 1
  },
  {
    "name": "shuffleIoTimeout",
    "keys": [
      "spark.shuffle.io.connectionTimeout"
    ],
    "values": ["600s"],
    "queue":["root.macaw_iscsi_data_etl", "root.macaw_data_etl", "root.mouse_data_etl", "root.vivid_data_etl", "root.mouse_growthcore", "root.mouse_ies_dw", "root.momet_ssd_tiktok_dw_log", "root.vivid_tiktok_ies_dw", "root.vivid_tiktok_dw_log", "root.macaw_ssd_tiktok_dw_log"],
    "ratio": 1
  },
  {
    "name": "commitTimeoutQueue",
    "keys": ["spark.hadoop.mapreduce.fileoutputcommitter.timeout"],
    "values": ["300s"],
    "ratio": 1,
    "queue": ["root.macaw_data_etl", "root.macaw_iscsi_data_etl", "root.monkey_dwlog", "root.vivid_data_etl", "root.mouse_data_etl", "root.mouse_dwlog", "root.mouse_growthcore", "root.momet_ssd_data_platform_admin"]
  },
  {
    "name": "fileSplit",
    "keys": [
      "spark.hadoop.mapreduce.input.fileinputformat.list-status.num-threads",
      "spark.hadoop.mapreduce.input.fileinputformat.split.num-threads"
    ],
    "values": ["24", "24"],
    "ratio": 1,
    "queue": ["root.macaw_data_etl", "root.macaw_iscsi_data_etl", "root.monkey_dwlog", "root.vivid_data_etl", "root.mouse_data_etl", "root.mouse_dwlog", "root.mouse_growthcore", "root.momet_ssd_data_platform_admin"]
  },
  {
    "name": "sb",
    "keys": ["spark.executor.maxShuffleWriteSize"],
    "region": ["va"],
    "values": ["20G"],
    "ratio": 1
  },
  {
    "name": "scInitTimeout",
    "keys": ["spark.yarn.am.waitTime"],
    "values": ["300s"],
    "region": ["va"],
    "queue": ["root.macaw_ssd_tiktok_dw_log"],
    "ratio": 1
  },
  {
    "name": "spark32Q",
    "keys": ["spark.version"],
    "values": ["3.2"],
    "ratio": 1,
    "queue": ["root.momet_data_security"],
    "applicationTag": {
      "grade": ["!1", "!2"],
      "taskType": ["!abase->hive", "!bytedoc->hive"]
    }
  },
  {
    "name": "spark32Job",
    "keys": ["spark.version"],
    "values": ["3.2"],
    "ratio": 1,
    "applicationTag": {
      "job": [
        "dorado_103506864", "dorado_debugrun_103506864",
        "dorado_103508770", "dorado_debugrun_103508770",
        "dorado_103578843", "dorado_debugrun_103578843",
        "dorado_103644615", "dorado_debugrun_103644615",
        "dorado_103585217", "dorado_debugrun_103585217",
        "dorado_103864333", "dorado_debugrun_103864333",
        "dorado_103890881", "dorado_debugrun_103890881",
        "dorado_103885744", "dorado_debugrun_103885744",
        "dorado_103871648", "dorado_debugrun_103871648",
        "dorado_104012452", "dorado_debugrun_104012452",
        "dorado_100005171", "dorado_debugrun_100005171", 
        "dorado_100005158", "dorado_debugrun_100005158",
        "dorado_100005189", "dorado_debugrun_100005189", 
        "dorado_100021319", "dorado_debugrun_100021319",
        "dorado_100005198", "dorado_debugrun_100005198",
        "dorado_100005122",
        "dorado_100128726",
        "dorado_100005176",
        "dorado_100005147",
        "dorado_100005172",
        "dorado_100005170",
        "dorado_100005190",
        "dorado_100005157",
        "dorado_100005155",
        "dorado_100005104",
        "dorado_104181598",
        "dorado_debugrun_100005122",
        "dorado_debugrun_100128726",
        "dorado_debugrun_100005176",
        "dorado_debugrun_100005147",
        "dorado_debugrun_100005172",
        "dorado_debugrun_100005170",
        "dorado_debugrun_100005190",
        "dorado_debugrun_100005157",
        "dorado_debugrun_100005155",
        "dorado_debugrun_100005104",
        "dorado_debugrun_104181598"
      ]
    }
  },
  {
    "name": "skipRack",
    "keys": ["spark.skip.rack.resolver"],
    "values": ["true"],
    "ratio": 1,
    "queue": [
            "root.momet_ssd_data_platform_admin", "root.momet_iscsi_data_etl_eu", "root.vivid_data_etl", "root.mouse_data_etl", "root.mouse_dwlog",
            "root.mouse_growthcore", "root.macaw_data_etl", "root.macaw_iscsi_data_etl", "root.monkey_dwlog", "root.mango_dw_log"
            ]
  },
  {
    "name": "skipLoca",
    "keys": [
      "spark.hadoop.mapreduce.input.split.skip.location"
    ],
    "values": [
      "true"
    ],
    "queue": ["root.monkey_webcast_bp", "root.vivid_webcast_bp"],
    "applicationTag": {
      "grade": ["3"]
    },
    "ratio": 1
  },
  {
    "name": "skipRack",
    "keys": ["spark.skip.rack.resolver"],
    "values": ["true"],
    "region": ["va"],
    "applicationTag": {
      "grade": ["!1", "!2"]
    },
    "ratio": 0.6
  },
  {
    "name": "ioMonitor",
    "keys": [
      "spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_ALL",
      "spark.yarn.appMasterEnv.HDFS_IO_MONITOR_EMIT_LOG_ENABLED",
      "spark.executorEnv.HDFS_IO_MONITOR_TRACE_ALL",
      "spark.executorEnv.HDFS_IO_MONITOR_EMIT_LOG_ENABLED"
    ],
    "values": ["true","true","true","true"],
    "region": ["va"],
    "applicationTag": {
      "grade": ["!1", "!2"]
    },
    "ratio": 1
  },
  {
    "name": "distcpfix",
    "keys": ["spark.yarn.useRealJobId.enabled"],
    "values": ["true"],
    "ratio": 1,
    "applicationTag": {
      "fromMR": ["true"]
    },
    "region": ["va"]
  },
  {
  "name": "ioDb",
  "keys": [
    "spark.yarn.appMasterEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL",
    "spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_DATABUS_CHANNEL",
    "spark.executorEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL",
    "spark.executorEnv.HDFS_IO_MONITOR_TRACE_DATABUS_CHANNEL"
  ],
  "values": ["hdfs_iomonitor_va_channel","hdfs_iomonitor_va_trace_channel","hdfs_iomonitor_va_channel","hdfs_iomonitor_va_trace_channel"],
  "region": ["va"],
  "applicationTag": {
    "grade": ["!1", "!2"]
    },
  "ratio": 1
  },
  {
    "name": "aT",
    "keys": ["spark.yarn.am.waitTime"],
    "values": ["300s"],
    "ratio": 1,
    "region": ["va"]
  },
  {
    "name": "spark32academy",
    "keys": ["spark.version"],
    "values": ["3.2"],
    "ratio": 1,
    "applicationTag": {
      "dorado_project_id": ["i18n_1133"]
    }
  },
  {
    "name": "adS",
    "keys": ["spark.shuffle.hdfs.rootDir.adaptiveStrategy"],
    "values": ["random"],
    "ratio": 1,
    "queue": ["root.mouse_webcast_dw","root.momet_webcast_bp","root.momet_webcast_bp_hourly","root.vivid_ssd_core_webcast_bp","root.vivid_webcast_bp","root.mango_webcast_bp","root.macaw_webcast_dw",
    "root.monkey_webcast_bp"
    ]
  },
  {
    "name": "spark32Queue",
    "keys": ["spark.version"],
    "values": ["3.2"],
    "ratio": 1,
    "queue": [
      "root.model_data_etl", "root.macaw_iscsi_data_etl", "root.monkey_dwlog", "root.macaw_data_etl"
    ],
    "applicationTag": {
      "job": [
        "!dorado_101379883", "!dorado_debugrun_101379883",
        "!dorado_100879622", "!dorado_debugrun_100879622"]
    },
    "region": ["va"]
  },
  {
    "name": "rss_v2_test_hdfs_shuffle",
    "keys": ["spark.shuffle.hdfs.forceDisable","spark.shuffle.hdfs.enabled"],
    "values": ["false","true"],
    "ratio": 1,
    "queue": ["root.vyodel02_compare_css_and_ess"],
    "applicationTag": {
      "job": ["dorado_104582640","dorado_104582634","dorado_104582642","dorado_104582639","dorado_104617125","dorado_104617621","dorado_104617708"],
      "dorado_priority_code":["D5"]
    },
    "optionalOnly":"true",
    "region": ["va"]
  },
  {
   "name": "datauqality_decimal",
    "keys": [
      "spark.sql.dataquality.decimal.check.before.write.parquet"
    ],
    "values": [
      "true"
    ],    
    "applicationTag": {
        "attempt_id": ["0"],
        "dorado_project_id": ["i18n_521"]
      },
    "ratio": 1
  },
  {
    "name": "in_collect",
    "keys": ["spark.sql.input.detail.collect.enabled"],
    "values": ["true"],
    "ratio": 1,
    "optionalOnly":"true",
    "region": ["va"]
  },
  {
    "name": "rpcauth",
    "keys": ["spark.authenticate"],
    "values": ["true"],
    "ratio": 1,
    "region": ["va"],
    "optionalOnly": true
  },
  {
    "name": "spark_vcore_boost_ratio",
    "keys": ["spark.vcore.boost.ratio"],
    "values": ["4"],
    "ratio": 1,
    "region": ["va"],
    "queue": ["root.vyodel22_file_merge"]
  },
  {
    "name": "disableGlutenByProject",
    "keys": ["spark.gluten.enabled"],
    "values": ["false"],
    "ratio": 1,
    "applicationTag": {
      "dorado_project_id": ["i18n_608"]
    }
  },
  {
    "name": "nv_archive3_2",
    "keys": ["spark.yarn.archive"],
    "values": ["hdfs://harunava/dp/query_editor/spark/spark_3.2_archives/spark-3.2-1.0.1.949_20250708.zip"],
    "ratio": 1,
    "applicationTag": {
      "scm_version": ["1.0.1.949"]
    },
    "region": ["va"],
    "optionalOnly": true
  },
  {
    "name": "nv_archive3_0",
    "keys": ["spark.yarn.archive"],
    "values": ["hdfs://harunava/dp/query_editor/spark/spark_3.0_archives/spark-3.0-1.0.1.950_20250708.zip"],
    "ratio": 1,
    "applicationTag": {
      "scm_version": ["1.0.1.950"]
    },
    "region": ["va"],
    "optionalOnly": true
  },
  {
    "name": "sv_archive3_2",
    "keys": ["spark.yarn.archive"],
    "values": ["hdfs://harunava/dp/query_editor/spark/spark_3.2_archives/spark-3.2-1.0.1.599_20250520.zip"],
    "ratio": 1,
    "applicationTag": {
      "scm_version": ["1.0.1.599"]
    },
    "region": ["va"],
    "optionalOnly": true
  },
  {
    "name": "sv_archive3_0",
    "keys": ["spark.yarn.archive"],
    "values": ["hdfs://harunava/dp/query_editor/spark/spark_3.0_archives/spark-3.0-1.0.1.600_20250520.zip"],
    "ratio": 1,
    "applicationTag": {
      "scm_version": ["1.0.1.600"]
    },
    "region": ["va"],
    "optionalOnly": true
  },
  {
    "name": "spark32_project_upgrade",
    "keys": ["spark.version"],
    "values": ["3.2"],
    "ratio": 1,
    "region": ["va"],
    "applicationTag": {
      "type": ["!tbase-backfill"],
      "spark_api": ["!python"],
      "dorado_project_id": ["i18n_16","i18n_17","i18n_536"]
    }
  },
  {
    "name": "paimonDDLPlugin",
    "keys": ["spark.sql.hiveCatalog.plugins"],
    "values": ["org.apache.paimon.spark.catalog.PaimonSparkCatalogPlugin"],
    "ratio": 1,
    "region": ["va"]
  },
  {
    "name": "aeolus_sql_enable_frag",
    "keys": [
      "spark.sql.fragPartition.maxShuffleBytes",
      "spark.sql.fragPartition.skip.failure",
      "spark.sql.fragPartition.threshold",
      "spark.sql.fragPartition.compactEnabled",
      "spark.sql.fragPartition.expectedBytes"
    ],
    "values": [
      "5368709120",
      "true",
      "134217728",
      "true",
      "5368709120"
    ],
    "ratio": 1,
    "region": ["va"],
    "applicationTag": {
      "platform": ["sqlquery"]
    }
  },
  {
    "name": "jdk17_project",
    "keys": ["spark.jdk.version","spark.jdk.highVersionParams"],
    "values": ["jdk17","-XX:+IgnoreUnrecognizedVMOptions -XX:+UnlockDiagnosticVMOptions -XX:GCLockerRetryAllocationCount=100 --add-opens=java.base/java.nio=ALL-UNNAMED --add-opens=java.base/sun.net.util=ALL-UNNAMED --add-opens=java.base/java.util.jar=ALL-UNNAMED --add-opens=java.base/java.lang.invoke=ALL-UNNAMED --add-opens=java.base/java.io=ALL-UNNAMED --add-opens=java.base/java.net=ALL-UNNAMED --add-opens=java.base/java.util=ALL-UNNAMED --add-opens=java.base/java.util.concurrent=ALL-UNNAMED --add-opens=java.base/sun.nio.ch=ALL-UNNAMED --add-opens=java.base/sun.nio.cs=ALL-UNNAMED --add-opens=java.base/sun.security.action=ALL-UNNAMED --add-opens=java.base/sun.util.calendar=ALL-UNNAMED --add-opens=java.base/java.lang=ALL-UNNAMED --add-opens=java.base/java.util.concurrent.atomic=ALL-UNNAMED -XX:UseAVX=2 -XX:StartAggressiveSweepingAt=1 --add-opens=jdk.internal.jvmstat/sun.jvmstat.monitor=ALL-UNNAMED -Dio.netty.tryReflectionSetAccessible=true -Djdk.reflect.useDirectMethodHandle=false -Djdk.module.illegalAccess=permit"],
    "ratio": 1,
    "applicationTag": {
      "type": ["!tbase-backfill"],
      "spark_api": ["!python"],
      "deploy_mode":["!client"],
      "dorado_project_id": ["i18n_16","i18n_17","i18n_536"]
    }
  },
  {
    "name": "close_gluten_css",
    "keys": ["spark.cloudShuffle.coordinator.address"],
    "values": [
      "%%scala",
      "(sc: org.apache.spark.SparkConf) => {",
      "  if (sc.contains(\"spark.sql.bolt.version\")) {",
      "     List(\"http://css-coordinator-va.byted.org.errdomain2\")",
      "  } else { ",
      "      List.empty[String]",
      "  }",
      "}"
    ],
    "ratio": 1,
    "applicationTag": {
      "dorado_priority_code": ["D4", "D5"],
      "job":[
        "!dorado_101263178","!dorado_debugrun_101263178",
        "!dorado_105906332","!dorado_debugrun_105906332",
        "!dorado_103720760","!dorado_debugrun_103720760",
        "!dorado_106130655","!dorado_debugrun_106130655"
      ]
    }
  },
  {
    "name": "rss_skewed_incompatible",
    "keys": ["spark.cloudShuffle.coordinator.address", "spark.celeborn.client.adaptive.optimizeSkewedPartitionRead.enabled"],
    "values": [
      "%%scala",
      "(sc: org.apache.spark.SparkConf) => {",
      "val sparkArcive = sc.get(\"spark.yarn.archive\", \"\")",
      "val useOldSpark = sparkArcive.contains(\"202408\") || sparkArcive.contains(",
      "  \"202407\")",
      "if (useOldSpark) {",
      "     List(\"http://css-coordinator-va.byted.org.errdomain3\", \"false\")",
      "} else {",
      "  List.empty[String]",
      "}}"
    ],
    "ratio": 1
  },
  {
    "name": "hdfsShufffleDisable",
    "keys": [
      "spark.shuffle.hdfs.enabled",
      "spark.shuffle.hdfs.forceDisable"
    ],
    "values":[
      "false",
      "true"
    ],
    "ratio": 1,
    "applicationTag": {
      "job": [
        "dorado_105296690", "dorado_debugrun_105296690",
        "dorado_101566581", "dorado_debugrun_101566581",
        "dorado_104453659", "dorado_debugrun_104453659",
        "dorado_105490423", "dorado_debugrun_105490423",
        "dorado_104453659", "dorado_debugrun_104453659",
        "dorado_104085366", "dorado_debugrun_104085366",
        "dorado_104654150", "dorado_debugrun_104654150",
        "dorado_105296690", "dorado_debugrun_105296690",
        "dorado_105341328", "dorado_debugrun_105341328",
        "dorado_101566581", "dorado_debugrun_101566581",
        "dorado_105054636", "dorado_debugrun_105054636",
        "dorado_104085366", "dorado_debugrun_104085366"
      ],
      "dorado_priority_code": [
        "D5",
        "D4",
        "D3"
      ]
    },
    "region": ["va"]
  },
  {
    "name": "spark_jar_tuning",
    "keys": [
      "spark.hadoop.yarn.batch.smart.resource.host"
    ],
    "values":[
      "https://batch-smart-resource-va.byted.org"
    ],
    "ratio": 1,
    "applicationTag": {
      "dorado_priority_code": [
        "D5",
        "D4",
        "D3"
      ]
    },
    "region": ["va"]
  },
  {
    "name": "gluten_3859",
    "keys": [
        "spark.plugins",
        "spark.shuffle.manager",
        "spark.docker.image",
        "spark.executorEnv.JAVA_HOME",
        "spark.yarn.appMasterEnv.JAVA_HOME",
        "spark.jdk.version",
        "spark.gluten.sql.native.writer.enabled",
        "spark.gluten.sql.native.dynamic.bucket.writer.enabled",
        "spark.yarn.dist.jarArchives",
        "spark.sql.getPartitionRowCountFromHive",
        "spark.sql.runtimeStats.enabled",
        "spark.unsafe.sorter.spill.recordsSizeAllowSpillFraction",
        "spark.shuffle.spill.recordsSizeAllowSpillFraction",
        "spark.sql.optimizer.dynamicDataPruning.pruningSideThreshold",
        "spark.gluten.executor.check.consul",
        "spark.hadoop.parquet.encryption.decrypt.enabled",
        "spark.gluten.sql.encryptionTableScan.enabled",
        "spark.gluten.sql.columnar.partial.project",
        "spark.gluten.bolt.loadquantum.bytes",
        "spark.tqsTag.spark.shuffle.manager",
        "spark.gluten.sql.columnar.backend.velox.orc.scan.enabled",
        "spark.gluten.sql.hive.hdfs-extra-configurations"
    ],
    "values": [
        "%%scala",
        "val versions = Seq(\"1.0.0.3859\", \"enabled\", \"latest\", \"stable\")",
        "(sc: org.apache.spark.SparkConf) => {",
        "  if (sc.contains(\"spark.sql.bolt.version\") && versions.contains(sc.get(\"spark.sql.bolt.version\")) && \"false\".equals(sc.get(\"spark.gluten.sql.dataretention.enabled\", \"false\"))) {",
        "    List(\"io.glutenproject.GlutenPlugin\",",
        "    \"org.apache.spark.shuffle.sort.ColumnarShuffleManager\",",
        "    \"aliyun-va-hub.byted.org/yarn/gluten_runtime_img:5e3019a345ca390daa92fc5b9f55df72\",",
        "    \"/usr/lib/jvm/java-17-openjdk-amd64\",",
        "    \"/usr/lib/jvm/java-17-openjdk-amd64\",",
        "    \"jdk17\",",
        "    \"true\",",
        "    \"true\",",
        "    \"hdfs://harunava/dp/query_editor/spark/gluten/release/gluten-2025.01.17.42-1.0.0.4839-all-20250729.zip\",",
        "    \"true\",",
        "    \"false\",",
        "    \"0.2\",",
        "    \"0.2\",",
        "    \"1000GB\",",
        "    \"true\",",
        "    \"true\",",
        "    \"true\",",
        "    \"true\",",
        "    \"16777216\",",
        "    \"conditional_recommended\",",
        "    \"false\",",
        "    \"dfs.client.nnproxy.consul.enablemode,try;dfs.client.nnproxy.consul.name,inf.hdfs.gonnproxy_va;dfs.bytecool.kernel.enable,true\",",
        "  )",
        "} else {",
        " List.empty[String]",
        "}",
        "}"
    ],
    "ratio": 1,
    "applicationTag": {
      "attempt_id": ["0"],
      "platform": ["dorado"],
      "taskType": [
        "hsql",
        "hive->clickhouse",
        "hive->kafka",
        "hive->abase",
        "hive->mysql",
        "hive->redis",
        "hive->es",
        "abtest"
      ]
    }
  },
  {
    "name": "css_blacklist",
    "keys": [
      "spark.cloudShuffle.coordinator.address"
    ],
    "values": ["http://css-coordinator-va.byted.orgerrdomain"],
    "ratio": 1,
    "applicationTag": {
      "job": [
        "dorado_104969121", "dorado_debugrun_104969121",
        "dorado_100134863", "dorado_debugrun_100134863",
        "dorado_100268668", "dorado_debugrun_100268668",
        "dorado_103427554", "dorado_debugrun_103427554",
        "dorado_102947944", "dorado_debugrun_102947944",
        "dorado_101923178", "dorado_debugrun_101923178",
        "dorado_102834645", "dorado_debugrun_102834645",
        "dorado_100017453", "dorado_debugrun_100017453",
        "dorado_103901986", "dorado_debugrun_103901986",
        "dorado_104111272", "dorado_debugrun_104111272",
        "dorado_105088959", "dorado_debugrun_105088959",
        "dorado_104695221", "dorado_debugrun_104695221"
      ]
    }
  },
  {
    "name": "hssRejectHDDShuffle",
    "keys": [
      "spark.shuffle.hdfs.enabled",
      "spark.shuffle.hdfs.forceDisable"
    ],
    "values": [
      "false","true"
    ],
    "ratio": 1,
    "tag":["disk:hdd"],
    "region": ["va"]
  },
  {
    "name": "disableHdfsShuffleD4D5",
    "keys": [
      "spark.shuffle.hdfs.enabled",
      "spark.shuffle.hdfs.forceDisable"
    ],
    "values": [
      "false",
      "true"
    ],
    "ratio": 1,
    "applicationTag": {
      "dorado_priority_code": [
        "D4",
        "D5"
      ]
    },
    "region": ["va"]
  },
  {
    "name": "support_mv_v2",
    "keys": [
      "spark.sql.materialized.view.version"
    ],
    "values": [
      "v2"
    ],
    "ratio": 1,
    "region": ["va"]
  },
  {
    "name": "in_collect",
    "keys": ["spark.sql.input.detail.collect.enabled"],
    "values": ["true"],
    "ratio": 1,
    "region": ["va"]
  },
  {
    "name": "materialized_view_thread",
    "keys": [
      "spark.sql.materialized.view.thread.enable"
    ],
    "values": [
      "true"
    ],
    "ratio": 1,
    "region": ["va"]
  },
  {
    "name": "bytelake_memtable",
    "keys": [
      "spark.bytelake.memtable.projected.columnar.batch.enabled",
      "spark.hoodie.bts.cluster.skip.tcc.enabled"
    ],
    "values": [
      "true",
      "true"
    ],
    "ratio": 1,
    "region": ["va"]
  },
  {
    "name": "pcetl",
    "keys": [
      "spark.sql.extensions",
      "spark.sql.catalog.paimon",
      "spark.sql.catalog.paimon.warehouse",
      "spark.sql.analyzer.support.nonsessioncatalog.first",
      "spark.sql.catalog.paimon.metastore",
      "spark.sql.hiveCatalog.plugins",
      "spark.sql.catalog.adapter.class",
      "spark.sql.alter.table.replace.column.v1.catalog.set",
      "spark.sql.expand.identity.by.catalog.name.check.enabled"
    ],
    "values": [
      "org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions",
      "org.apache.paimon.spark.SparkCatalog",
      "hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open",
      "true",
      "hive",
      "org.apache.paimon.spark.catalog.PaimonSparkCatalogPlugin",
      "org.apache.spark.sql.hive.plugins.HmsCatalogAdaptor",
      "paimon",
      "true"
    ],
    "ratio": 1,
    "region": [
      "va"
    ],
    "applicationTag": {
      "platform": [
        "dorado", "sqlquery"
      ]
    },
    "optionalOnly": true
  },
  {
    "name": "ignoreTempPath",
    "keys": [
      "spark.sql.insert.ignoreTempPath.enabled"
    ],
    "values":[
      "true"
    ],
    "ratio": 1,
    "region": [
      "va"
    ],
    "optionalOnly": true
  },
  {
    "name": "resource_pool",
    "keys": [
      "spark.yarn.archive",
      "spark.executorEnv.HDFS_RESOURCE_POOL_ENABLED"
    ],
    "values": [
      "hdfs://harunava/dp/query_editor/spark/moirae/2.6.0-cdh5.4.4-bd395-moirae-bd3.zip",
      "1"
    ],
    "ratio": 1,
    "region": [
      "va"
    ],
    "applicationTag": {
      "job": [
        "dorado_101208970", "dorado_debugrun_101208970",
        "dorado_104859156", "dorado_debugrun_104859156",
        "dorado_106129632", "dorado_debugrun_106129632",
        "dorado_101917678", "dorado_debugrun_101917678",
        "dorado_100994233", "dorado_debugrun_100994233",
        "dorado_105976875", "dorado_debugrun_105976875",
        "dorado_103929540", "dorado_debugrun_103929540",
        "dorado_105415974", "dorado_debugrun_105415974",
        "dorado_102963711", "dorado_debugrun_102963711",
        "dorado_105585744", "dorado_debugrun_105585744",
        "dorado_106231372", "dorado_debugrun_106231372",
        "dorado_104695182", "dorado_debugrun_104695182",
        "dorado_106242176", "dorado_debugrun_106242176",
        "dorado_103864444", "dorado_debugrun_103864444",
        "dorado_105168550", "dorado_debugrun_105168550",
        "dorado_106327805", "dorado_debugrun_106327805",
        "dorado_106116360", "dorado_debugrun_106116360",
        "dorado_106116272", "dorado_debugrun_106116272",
        "dorado_102991393", "dorado_debugrun_102991393",
        "dorado_104640480", "dorado_debugrun_104640480",
        "dorado_103910493", "dorado_debugrun_103910493",
        "dorado_101192030", "dorado_debugrun_101192030",
        "dorado_105337022", "dorado_debugrun_105337022",
        "dorado_104407198", "dorado_debugrun_104407198",
        "dorado_101617337", "dorado_debugrun_101617337",
        "dorado_105308095", "dorado_debugrun_105308095",
        "dorado_104511858", "dorado_debugrun_104511858",
        "dorado_104558102", "dorado_debugrun_104558102",
        "dorado_103309133", "dorado_debugrun_103309133",
        "dorado_104511860", "dorado_debugrun_104511860",
        "dorado_105308125", "dorado_debugrun_105308125",
        "dorado_105333815", "dorado_debugrun_105333815",
        "dorado_105402795", "dorado_debugrun_105402795",
        "dorado_105285667", "dorado_debugrun_105285667",
        "dorado_101835633", "dorado_debugrun_101835633",
        "dorado_101617003", "dorado_debugrun_101617003",
        "dorado_104466196", "dorado_debugrun_104466196",
        "dorado_105345151", "dorado_debugrun_105345151",
        "dorado_101617143", "dorado_debugrun_101617143",
        "dorado_104942081", "dorado_debugrun_104942081",
        "dorado_101055968", "dorado_debugrun_101055968",
        "dorado_103145076", "dorado_debugrun_103145076",
        "dorado_105829637", "dorado_debugrun_105829637",
        "dorado_105534958", "dorado_debugrun_105534958",
        "dorado_105049793", "dorado_debugrun_105049793",
        "dorado_104821255", "dorado_debugrun_104821255",
        "dorado_103894502", "dorado_debugrun_103894502",
        "dorado_104239788", "dorado_debugrun_104239788",
        "dorado_101100777", "dorado_debugrun_101100777",
        "dorado_101617380", "dorado_debugrun_101617380",
        "dorado_102765323", "dorado_debugrun_102765323",
        "dorado_102373532", "dorado_debugrun_102373532",
        "dorado_101617018", "dorado_debugrun_101617018",
        "dorado_105213967", "dorado_debugrun_105213967",
        "dorado_101617247", "dorado_debugrun_101617247",
        "dorado_105470916", "dorado_debugrun_105470916",
        "dorado_101264954", "dorado_debugrun_101264954",
        "dorado_105920139", "dorado_debugrun_105920139",
        "dorado_105168367", "dorado_debugrun_105168367",
        "dorado_105505513", "dorado_debugrun_105505513",
        "dorado_104089283", "dorado_debugrun_104089283",
        "dorado_102479590", "dorado_debugrun_102479590",
        "dorado_104834952", "dorado_debugrun_104834952",
        "dorado_105010307", "dorado_debugrun_105010307",
        "dorado_105258686", "dorado_debugrun_105258686",
        "dorado_105613605", "dorado_debugrun_105613605",
        "dorado_103550149", "dorado_debugrun_103550149",
        "dorado_104929053", "dorado_debugrun_104929053",
        "dorado_105010508", "dorado_debugrun_105010508",
        "dorado_101548010", "dorado_debugrun_101548010",
        "dorado_105194253", "dorado_debugrun_105194253",
        "dorado_106273030", "dorado_debugrun_106273030",
        "dorado_104595930", "dorado_debugrun_104595930",
        "dorado_103446491", "dorado_debugrun_103446491",
        "dorado_101322198", "dorado_debugrun_101322198",
        "dorado_104593155", "dorado_debugrun_104593155",
        "dorado_104535204", "dorado_debugrun_104535204",
        "dorado_104535262", "dorado_debugrun_104535262",
        "dorado_105730447", "dorado_debugrun_105730447",
        "dorado_106198204", "dorado_debugrun_106198204",
        "dorado_105504863", "dorado_debugrun_105504863",
        "dorado_101607144", "dorado_debugrun_101607144",
        "dorado_101274291", "dorado_debugrun_101274291",
        "dorado_105093032", "dorado_debugrun_105093032",
        "dorado_101192042", "dorado_debugrun_101192042",
        "dorado_105983526", "dorado_debugrun_105983526",
        "dorado_103246073", "dorado_debugrun_103246073",
        "dorado_104592954", "dorado_debugrun_104592954",
        "dorado_101095488", "dorado_debugrun_101095488",
        "dorado_102908804", "dorado_debugrun_102908804",
        "dorado_105022727", "dorado_debugrun_105022727",
        "dorado_105374708", "dorado_debugrun_105374708",
        "dorado_104831695", "dorado_debugrun_104831695",
        "dorado_104903005", "dorado_debugrun_104903005",
        "dorado_103516241", "dorado_debugrun_103516241",
        "dorado_105319131", "dorado_debugrun_105319131",
        "dorado_105382228", "dorado_debugrun_105382228",
        "dorado_105204171", "dorado_debugrun_105204171",
        "dorado_105587494", "dorado_debugrun_105587494",
        "dorado_105382207", "dorado_debugrun_105382207",
        "dorado_104561188", "dorado_debugrun_104561188",
        "dorado_101130213", "dorado_debugrun_101130213",
        "dorado_103843119", "dorado_debugrun_103843119",
        "dorado_104703311", "dorado_debugrun_104703311",
        "dorado_104888161", "dorado_debugrun_104888161",
        "dorado_102581974", "dorado_debugrun_102581974"
      ]
    }
  }
], spark.feature.rules.recommend.migration.snapshot=[]}, versionCode='1753955229775304', modifyTime=1753955229775304}
25/08/02 00:27:57 INFO TccFeatureRuleProvider: fallback to use spark.feature.rules.default
25/08/02 00:27:57 INFO TccFeatureRuleProvider: Requesting TCC took 0.413667593 s
25/08/02 00:28:02 INFO TccFeatureRuleProvider: TCC rule parsing finished, took 5.344642366 s
25/08/02 00:28:02 INFO HttpClient: [START Get] https://paas-gw-i18n.byted.org/api/v1/queue/root.toko_de_dw
25/08/02 00:28:02 INFO HttpClient: [End Get]https://paas-gw-i18n.byted.org/api/v1/queue/root.toko_de_dw result: 200
25/08/02 00:28:02 INFO AbstractHttpClient: It cost 83 ms to get the return value of method getQueueInfoByName
25/08/02 00:28:02 INFO MegatronClientImpl: getQueueInfoByName from megatron returned and parse succ
25/08/02 00:28:02 WARN HttpClient: HttpClient thread to clean expired connections failed.
java.lang.InterruptedException: sleep interrupted
	at java.lang.Thread.sleep(Native Method)
	at org.apache.hadoop.yarn.util.httpclient.HttpClient.lambda$init$6(HttpClient.java:208)
	at java.lang.Thread.run(Thread.java:748)
25/08/02 00:28:02 INFO FeatureGray: Get root.toko_de_dw's tags success and the result is arch -> amd,disk -> ssd,ipv6_mode -> ipv6 
25/08/02 00:28:02 WARN FeatureGray: Get root.toko_de_dw's clusterName from Megatron Api: vyodel01
25/08/02 00:28:02 INFO FeatureGray: 
UserTagConf: Map(yarn.cluster.name -> vyodel01, spark.yarn.queue -> root.toko_de_dw, spark.app.name -> dorado_spark_105676735_20250801230000_quedi.fakhrusy, spark.yarn.queue.label -> , spark.driver.memory -> 2g, spark.executor.instances -> 2, spark.yarn.priority -> 3, spark.hadoop.yarn.client.application-metadata-file.save-path -> app.metadata, spark.dynamicAllocation.maxExecutors -> 50, spark.driver.cores -> 4, spark.hadoop.yarn.cluster.name -> toko, spark.yarn.maxAppAttempts -> 2, spark.yarn.tags -> job=dorado_105676735,platform=dorado,grade=3,dorado_priority_code=D3,link=https://dataleap-va.tiktok-row.net/dorado/instance?project=i18n_3377&query=105676735&schedule=2025-08-01%2023:00&scheduleEnd=2025-08-01%2023:00,instanceId=1872091971,taskType=spark,attempt_id=3,ad_hoc=false,task_frequency=hourly,task_trigger_type=system,is_backfill=0,source_vregion=i18n,submit_dc=maliva,scm_version=1.0.1.950,spark_package_version=3.0,deploy_mode=cluster,dorado_project_id=i18n_3377, spark.dorado.job.taskTime -> 20250801 23:00:00, spark.executor.memory -> 2g, spark.dynamicAllocation.enabled -> true, spark.executor.cores -> 2, spark.version -> 3.0, spark.yarn.executor.memoryOverhead -> 2g, spark.yarn.driver.memoryOverhead -> 8g, mapreduce.job.queuename -> root.toko_de_dw, spark.dynamicAllocation.minExecutors -> 1, spark.dynamicAllocation.initialExecutors -> 1)
PboTagConf: Map()

25/08/02 00:28:02 WARN FeatureGray: Hit gray feature v6R, and set spark.driver.prefer.ipv6=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature v6R, and set spark.driver.prefer.ipv6=true,spark.prefer.ipv6=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature v6R, and set spark.driver.prefer.ipv6=true,spark.prefer.ipv6=true,spark.yarn.appMasterEnv.SPARK_GET_LOCAL_IP_FROM_ENV=bytedance
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature parquetFilterFix, and set spark.hadoop.parquet.filter.columnindex.enabled=false
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature parquetFilterFix, and set spark.hadoop.parquet.filter.columnindex.enabled=false,spark.hadoop.parquet.filter.bloom.enabled=false
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature hssReject, and set spark.shuffle.hdfs.enabled=false
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature hssReject, and set spark.shuffle.hdfs.enabled=false,spark.shuffle.hdfs.forceDisable=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature currentLimitSSD, and set spark.shuffle.currentLimit.enabled=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature blacklistSSD, and set spark.blacklist.enabled=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature blacklistSSD, and set spark.blacklist.enabled=true,spark.blacklist.application.maxFailedNodes=25
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature blacklistSSD, and set spark.blacklist.enabled=true,spark.blacklist.application.maxFailedNodes=25,spark.blacklist.stage.maxFailedNodes=25
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature blacklistSSD, and set spark.blacklist.enabled=true,spark.blacklist.application.maxFailedNodes=25,spark.blacklist.stage.maxFailedNodes=25,spark.blacklist.application.fetchFailure.enabled=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature reslake, and set spark.yarn.reslake.enable=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature essCleanShuffle, and set spark.shuffle.service.removeShuffle=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ESSTuningSSD, and set spark.shuffle.io.maxRetries=3
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ESSTuningSSD, and set spark.shuffle.io.maxRetries=3,spark.shuffle.io.retryWait=5s
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ESSTuningSSD, and set spark.shuffle.io.maxRetries=3,spark.shuffle.io.retryWait=5s,spark.shuffle.io.connectionTimeout=600s
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ESSTuningSSD, and set spark.shuffle.io.maxRetries=3,spark.shuffle.io.retryWait=5s,spark.shuffle.io.connectionTimeout=600s,spark.shuffle.io.connectionMaxRetries=10
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature sb, and set spark.executor.maxShuffleWriteSize=20G
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ioMonitor, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_ALL=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ioMonitor, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_ALL=true,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_EMIT_LOG_ENABLED=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ioMonitor, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_ALL=true,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_EMIT_LOG_ENABLED=true,spark.executorEnv.HDFS_IO_MONITOR_TRACE_ALL=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ioMonitor, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_ALL=true,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_EMIT_LOG_ENABLED=true,spark.executorEnv.HDFS_IO_MONITOR_TRACE_ALL=true,spark.executorEnv.HDFS_IO_MONITOR_EMIT_LOG_ENABLED=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ioDb, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ioDb, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_DATABUS_CHANNEL=hdfs_iomonitor_va_trace_channel
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ioDb, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_DATABUS_CHANNEL=hdfs_iomonitor_va_trace_channel,spark.executorEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ioDb, and set spark.yarn.appMasterEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel,spark.yarn.appMasterEnv.HDFS_IO_MONITOR_TRACE_DATABUS_CHANNEL=hdfs_iomonitor_va_trace_channel,spark.executorEnv.HDFS_IO_MONITOR_STATISTIC_DATABUS_CHANNEL=hdfs_iomonitor_va_channel,spark.executorEnv.HDFS_IO_MONITOR_TRACE_DATABUS_CHANNEL=hdfs_iomonitor_va_trace_channel
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature aT, and set spark.yarn.am.waitTime=300s
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature in_collect, and set spark.sql.input.detail.collect.enabled=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature rpcauth, and set spark.authenticate=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature nv_archive3_0, and set spark.yarn.archive=hdfs://harunava/dp/query_editor/spark/spark_3.0_archives/spark-3.0-1.0.1.950_20250708.zip
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature paimonDDLPlugin, and set spark.sql.hiveCatalog.plugins=org.apache.paimon.spark.catalog.PaimonSparkCatalogPlugin
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature spark_jar_tuning, and set spark.hadoop.yarn.batch.smart.resource.host=https://batch-smart-resource-va.byted.org
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature support_mv_v2, and set spark.sql.materialized.view.version=v2
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature in_collect, and set spark.sql.input.detail.collect.enabled=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature materialized_view_thread, and set spark.sql.materialized.view.thread.enable=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature bytelake_memtable, and set spark.bytelake.memtable.projected.columnar.batch.enabled=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature bytelake_memtable, and set spark.bytelake.memtable.projected.columnar.batch.enabled=true,spark.hoodie.bts.cluster.skip.tcc.enabled=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open,spark.sql.analyzer.support.nonsessioncatalog.first=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open,spark.sql.analyzer.support.nonsessioncatalog.first=true,spark.sql.catalog.paimon.metastore=hive
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open,spark.sql.analyzer.support.nonsessioncatalog.first=true,spark.sql.catalog.paimon.metastore=hive,spark.sql.catalog.adapter.class=org.apache.spark.sql.hive.plugins.HmsCatalogAdaptor
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open,spark.sql.analyzer.support.nonsessioncatalog.first=true,spark.sql.catalog.paimon.metastore=hive,spark.sql.catalog.adapter.class=org.apache.spark.sql.hive.plugins.HmsCatalogAdaptor,spark.sql.alter.table.replace.column.v1.catalog.set=paimon
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature pcetl, and set spark.sql.extensions=org.apache.paimon.spark.extensions.PaimonSparkSessionExtensions,spark.sql.catalog.paimon=org.apache.paimon.spark.SparkCatalog,spark.sql.catalog.paimon.warehouse=hdfs://harunava/home/byte_streaming_warehouse_va/warehouse/paimon_open,spark.sql.analyzer.support.nonsessioncatalog.first=true,spark.sql.catalog.paimon.metastore=hive,spark.sql.catalog.adapter.class=org.apache.spark.sql.hive.plugins.HmsCatalogAdaptor,spark.sql.alter.table.replace.column.v1.catalog.set=paimon,spark.sql.expand.identity.by.catalog.name.check.enabled=true
25/08/02 00:28:02 WARN FeatureGray: Hit gray feature ignoreTempPath, and set spark.sql.insert.ignoreTempPath.enabled=true
25/08/02 00:28:02 WARN Utils: tag: gray_features=v6R&parquetFilterFix&hssReject&currentLimitSSD&blacklistSSD&reslake&essCleanShuffle&ESSTuningSSD&sb&ioMonitor&ioDb&aT&in_collect&rpcauth&nv_archive3_0&paimonDDLPlugin&spark_jar_tuning&support_mv_v2&in_collect&materialized_view_thread&bytelake_memtable&pcetl&ignoreTempPath exceeded maximum allowed length (256), so truncate it.
25/08/02 00:28:03 INFO YarnConfiguration: Change cluster to toko (by queue name: yarn.queue.name=root.toko_de_dw)
25/08/02 00:28:03 INFO YarnConfiguration: Change cluster to toko (by queue name: yarn.queue.name=root.toko_de_dw)
25/08/02 00:28:03 INFO YarnClientImpl: Would write application metadata to app.metadata
25/08/02 00:28:03 INFO YarnClientImpl: StrictConsistencyEnabled is true, will not use megatron api.
25/08/02 00:28:03 INFO YarnConfiguration: Change cluster to toko (by queue name: yarn.queue.name=root.toko_de_dw)
25/08/02 00:28:03 INFO Client: Init IPC Client (2064967644) connection to /fdbd:dccd:cde2:1001:75b8:88d1:fd5b:af2b:8032 from quedi.fakhrusy, trySasl=true, tryCustomSasl=false
25/08/02 00:28:03 INFO Client: IPC Client exit. Name: IPC Client (2064967644) connection to /fdbd:dccd:cde2:1001:75b8:88d1:fd5b:af2b:8032 from quedi.fakhrusy. Request send 0. receive 0. Calls remain 0.
java.net.ConnectException: Connection refused
	at sun.nio.ch.SocketChannelImpl.checkConnect(Native Method)
	at sun.nio.ch.SocketChannelImpl.finishConnect(SocketChannelImpl.java:717)
	at org.apache.hadoop.net.SocketIOWithTimeout.connect(SocketIOWithTimeout.java:219)
	at org.apache.hadoop.net.NetUtils.connect(NetUtils.java:532)
	at org.apache.hadoop.net.NetUtils.connect(NetUtils.java:496)
	at org.apache.hadoop.ipc.Client$Connection.setupConnection(Client.java:745)
	at org.apache.hadoop.ipc.Client$Connection.setupIOstreams(Client.java:846)
	at org.apache.hadoop.ipc.Client$Connection.access$4100(Client.java:481)
	at org.apache.hadoop.ipc.Client.getConnection(Client.java:1955)
	at org.apache.hadoop.ipc.Client.call(Client.java:1721)
	at org.apache.hadoop.ipc.Client.call(Client.java:1648)
	at org.apache.hadoop.ipc.ProtobufRpcEngine$Invoker.invoke(ProtobufRpcEngine.java:360)
	at com.sun.proxy.$Proxy21.getNewApplication(Unknown Source)
	at org.apache.hadoop.yarn.api.impl.pb.client.ApplicationClientProtocolPBClientImpl.getNewApplication(ApplicationClientProtocolPBClientImpl.java:224)
	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
	at java.lang.reflect.Method.invoke(Method.java:498)
	at org.apache.hadoop.io.retry.RetryInvocationHandler.invokeMethod(RetryInvocationHandler.java:328)
	at org.apache.hadoop.io.retry.RetryInvocationHandler.invoke(RetryInvocationHandler.java:121)
	at com.sun.proxy.$Proxy22.getNewApplication(Unknown Source)
	at org.apache.hadoop.yarn.client.api.impl.ResLakeClientImpl.getNewApplication(ResLakeClientImpl.java:53)
	at org.apache.hadoop.yarn.client.api.impl.ResLakeClientImpl.createApplication(ResLakeClientImpl.java:135)
	at org.apache.spark.deploy.yarn.Client.submitApplication(Client.scala:289)
	at org.apache.spark.deploy.yarn.Client.run(Client.scala:1480)
	at org.apache.spark.deploy.yarn.YarnClusterApplication.start(Client.scala:1950)
	at org.apache.spark.deploy.SparkSubmit.org$apache$spark$deploy$SparkSubmit$$runMain(SparkSubmit.scala:1061)
	at org.apache.spark.deploy.SparkSubmit.doRunMain$1(SparkSubmit.scala:184)
	at org.apache.spark.deploy.SparkSubmit.submit(SparkSubmit.scala:207)
	at org.apache.spark.deploy.SparkSubmit.doSubmit(SparkSubmit.scala:94)
	at org.apache.spark.deploy.SparkSubmit$$anon$2.doSubmit(SparkSubmit.scala:1142)
	at org.apache.spark.deploy.SparkSubmit$.main(SparkSubmit.scala:1151)
	at org.apache.spark.deploy.SparkSubmit.main(SparkSubmit.scala)
25/08/02 00:28:03 INFO ConfiguredRMFailoverProxyProvider: Failing over to rm2
25/08/02 00:28:03 INFO Client: Init IPC Client (2064967644) connection to /fdbd:dccd:cde2:1002:acbb:ca51:d404:3090:8032 from quedi.fakhrusy, trySasl=true, tryCustomSasl=false
25/08/02 00:28:03 INFO Client: IPC Client exit. Name: IPC Client (2064967644) connection to /fdbd:dccd:cde2:1002:acbb:ca51:d404:3090:8032 from quedi.fakhrusy. Request send 0. receive 0. Calls remain 0.
java.net.ConnectException: Connection refused
	at sun.nio.ch.SocketChannelImpl.checkConnect(Native Method)
	at sun.nio.ch.SocketChannelImpl.finishConnect(SocketChannelImpl.java:717)
	at org.apache.hadoop.net.SocketIOWithTimeout.connect(SocketIOWithTimeout.java:219)
	at org.apache.hadoop.net.NetUtils.connect(NetUtils.java:532)
	at org.apache.hadoop.net.NetUtils.connect(NetUtils.java:496)
	at org.apache.hadoop.ipc.Client$Connection.setupConnection(Client.java:745)
	at org.apache.hadoop.ipc.Client$Connection.setupIOstreams(Client.java:846)
	at org.apache.hadoop.ipc.Client$Connection.access$4100(Client.java:481)
	at org.apache.hadoop.ipc.Client.getConnection(Client.java:1955)
	at org.apache.hadoop.ipc.Client.call(Client.java:1721)
	at org.apache.hadoop.ipc.Client.call(Client.java:1648)
	at org.apache.hadoop.ipc.ProtobufRpcEngine$Invoker.invoke(ProtobufRpcEngine.java:360)
	at com.sun.proxy.$Proxy21.getNewApplication(Unknown Source)
	at org.apache.hadoop.yarn.api.impl.pb.client.ApplicationClientProtocolPBClientImpl.getNewApplication(ApplicationClientProtocolPBClientImpl.java:224)
	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
	at java.lang.reflect.Method.invoke(Method.java:498)
	at org.apache.hadoop.io.retry.RetryInvocationHandler.invokeMethod(RetryInvocationHandler.java:328)
	at org.apache.hadoop.io.retry.RetryInvocationHandler.invoke(RetryInvocationHandler.java:121)
	at com.sun.proxy.$Proxy22.getNewApplication(Unknown Source)
	at org.apache.hadoop.yarn.client.api.impl.ResLakeClientImpl.getNewApplication(ResLakeClientImpl.java:53)
	at org.apache.hadoop.yarn.client.api.impl.ResLakeClientImpl.createApplication(ResLakeClientImpl.java:135)
	at org.apache.spark.deploy.yarn.Client.submitApplication(Client.scala:289)
	at org.apache.spark.deploy.yarn.Client.run(Client.scala:1480)
	at org.apache.spark.deploy.yarn.YarnClusterApplication.start(Client.scala:1950)
	at org.apache.spark.deploy.SparkSubmit.org$apache$spark$deploy$SparkSubmit$$runMain(SparkSubmit.scala:1061)
	at org.apache.spark.deploy.SparkSubmit.doRunMain$1(SparkSubmit.scala:184)
	at org.apache.spark.deploy.SparkSubmit.submit(SparkSubmit.scala:207)
	at org.apache.spark.deploy.SparkSubmit.doSubmit(SparkSubmit.scala:94)
	at org.apache.spark.deploy.SparkSubmit$$anon$2.doSubmit(SparkSubmit.scala:1142)
	at org.apache.spark.deploy.SparkSubmit$.main(SparkSubmit.scala:1151)
	at org.apache.spark.deploy.SparkSubmit.main(SparkSubmit.scala)
25/08/02 00:28:03 INFO RetryInvocationHandler: Exception while invoking getNewApplication of class ApplicationClientProtocolPBClientImpl over rm2 after 1 fail over attempts. Trying to fail over after sleeping for 86ms.
java.net.ConnectException: Call From n193-132-021/10.193.132.21 to n121-017-008.byted.org:8032 failed on connection exception: java.net.ConnectException: Connection refused; For more details see:  http://wiki.apache.org/hadoop/ConnectionRefused
	at sun.reflect.NativeConstructorAccessorImpl.newInstance0(Native Method)
	at sun.reflect.NativeConstructorAccessorImpl.newInstance(NativeConstructorAccessorImpl.java:62)
	at sun.reflect.DelegatingConstructorAccessorImpl.newInstance(DelegatingConstructorAccessorImpl.java:45)
	at java.lang.reflect.Constructor.newInstance(Constructor.java:423)
	at org.apache.hadoop.net.NetUtils.wrapWithMessage(NetUtils.java:808)
	at org.apache.hadoop.net.NetUtils.wrapException(NetUtils.java:748)
	at org.apache.hadoop.ipc.Client.call(Client.java:1795)
	at org.apache.hadoop.ipc.Client.call(Client.java:1648)
	at org.apache.hadoop.ipc.ProtobufRpcEngine$Invoker.invoke(ProtobufRpcEngine.java:360)
	at com.sun.proxy.$Proxy21.getNewApplication(Unknown Source)
	at org.apache.hadoop.yarn.api.impl.pb.client.ApplicationClientProtocolPBClientImpl.getNewApplication(ApplicationClientProtocolPBClientImpl.java:224)
	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
	at java.lang.reflect.Method.invoke(Method.java:498)
	at org.apache.hadoop.io.retry.RetryInvocationHandler.invokeMethod(RetryInvocationHandler.java:328)
	at org.apache.hadoop.io.retry.RetryInvocationHandler.invoke(RetryInvocationHandler.java:121)
	at com.sun.proxy.$Proxy22.getNewApplication(Unknown Source)
	at org.apache.hadoop.yarn.client.api.impl.ResLakeClientImpl.getNewApplication(ResLakeClientImpl.java:53)
	at org.apache.hadoop.yarn.client.api.impl.ResLakeClientImpl.createApplication(ResLakeClientImpl.java:135)
	at org.apache.spark.deploy.yarn.Client.submitApplication(Client.scala:289)
	at org.apache.spark.deploy.yarn.Client.run(Client.scala:1480)
	at org.apache.spark.deploy.yarn.YarnClusterApplication.start(Client.scala:1950)
	at org.apache.spark.deploy.SparkSubmit.org$apache$spark$deploy$SparkSubmit$$runMain(SparkSubmit.scala:1061)
	at org.apache.spark.deploy.SparkSubmit.doRunMain$1(SparkSubmit.scala:184)
	at org.apache.spark.deploy.SparkSubmit.submit(SparkSubmit.scala:207)
	at org.apache.spark.deploy.SparkSubmit.doSubmit(SparkSubmit.scala:94)
	at org.apache.spark.deploy.SparkSubmit$$anon$2.doSubmit(SparkSubmit.scala:1142)
	at org.apache.spark.deploy.SparkSubmit$.main(SparkSubmit.scala:1151)
	at org.apache.spark.deploy.SparkSubmit.main(SparkSubmit.scala)
Caused by: java.net.ConnectException: Connection refused
	at sun.nio.ch.SocketChannelImpl.checkConnect(Native Method)
	at sun.nio.ch.SocketChannelImpl.finishConnect(SocketChannelImpl.java:717)
	at org.apache.hadoop.net.SocketIOWithTimeout.connect(SocketIOWithTimeout.java:219)
	at org.apache.hadoop.net.NetUtils.connect(NetUtils.java:532)
	at org.apache.hadoop.net.NetUtils.connect(NetUtils.java:496)
	at org.apache.hadoop.ipc.Client$Connection.setupConnection(Client.java:745)
	at org.apache.hadoop.ipc.Client$Connection.setupIOstreams(Client.java:846)
	at org.apache.hadoop.ipc.Client$Connection.access$4100(Client.java:481)
	at org.apache.hadoop.ipc.Client.getConnection(Client.java:1955)
	at org.apache.hadoop.ipc.Client.call(Client.java:1721)
	... 23 more
25/08/02 00:28:03 INFO ConfiguredRMFailoverProxyProvider: Failing over to rm3
25/08/02 00:28:03 INFO Client: Init IPC Client (2064967644) connection to /fdbd:dc61:7:681:0:0:0:30:8032 from quedi.fakhrusy, trySasl=true, tryCustomSasl=false
25/08/02 00:28:03 INFO Client: IPC Client exit. Name: IPC Client (2064967644) connection to /fdbd:dc61:7:681:0:0:0:30:8032 from quedi.fakhrusy. Request send 0. receive 0. Calls remain 0.
java.net.ConnectException: Connection refused
	at sun.nio.ch.SocketChannelImpl.checkConnect(Native Method)
	at sun.nio.ch.SocketChannelImpl.finishConnect(SocketChannelImpl.java:717)
	at org.apache.hadoop.net.SocketIOWithTimeout.connect(SocketIOWithTimeout.java:219)
	at org.apache.hadoop.net.NetUtils.connect(NetUtils.java:532)
	at org.apache.hadoop.net.NetUtils.connect(NetUtils.java:496)
	at org.apache.hadoop.ipc.Client$Connection.setupConnection(Client.java:745)
	at org.apache.hadoop.ipc.Client$Connection.setupIOstreams(Client.java:846)
	at org.apache.hadoop.ipc.Client$Connection.access$4100(Client.java:481)
	at org.apache.hadoop.ipc.Client.getConnection(Client.java:1955)
	at org.apache.hadoop.ipc.Client.call(Client.java:1721)
	at org.apache.hadoop.ipc.Client.call(Client.java:1648)
	at org.apache.hadoop.ipc.ProtobufRpcEngine$Invoker.invoke(ProtobufRpcEngine.java:360)
	at com.sun.proxy.$Proxy21.getNewApplication(Unknown Source)
	at org.apache.hadoop.yarn.api.impl.pb.client.ApplicationClientProtocolPBClientImpl.getNewApplication(ApplicationClientProtocolPBClientImpl.java:224)
	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
	at java.lang.reflect.Method.invoke(Method.java:498)
	at org.apache.hadoop.io.retry.RetryInvocationHandler.invokeMethod(RetryInvocationHandler.java:328)
	at org.apache.hadoop.io.retry.RetryInvocationHandler.invoke(RetryInvocationHandler.java:121)
	at com.sun.proxy.$Proxy22.getNewApplication(Unknown Source)
	at org.apache.hadoop.yarn.client.api.impl.ResLakeClientImpl.getNewApplication(ResLakeClientImpl.java:53)
	at org.apache.hadoop.yarn.client.api.impl.ResLakeClientImpl.createApplication(ResLakeClientImpl.java:135)
	at org.apache.spark.deploy.yarn.Client.submitApplication(Client.scala:289)
	at org.apache.spark.deploy.yarn.Client.run(Client.scala:1480)
	at org.apache.spark.deploy.yarn.YarnClusterApplication.start(Client.scala:1950)
	at org.apache.spark.deploy.SparkSubmit.org$apache$spark$deploy$SparkSubmit$$runMain(SparkSubmit.scala:1061)
	at org.apache.spark.deploy.SparkSubmit.doRunMain$1(SparkSubmit.scala:184)
	at org.apache.spark.deploy.SparkSubmit.submit(SparkSubmit.scala:207)
	at org.apache.spark.deploy.SparkSubmit.doSubmit(SparkSubmit.scala:94)
	at org.apache.spark.deploy.SparkSubmit$$anon$2.doSubmit(SparkSubmit.scala:1142)
	at org.apache.spark.deploy.SparkSubmit$.main(SparkSubmit.scala:1151)
	at org.apache.spark.deploy.SparkSubmit.main(SparkSubmit.scala)
25/08/02 00:28:03 INFO RetryInvocationHandler: Exception while invoking getNewApplication of class ApplicationClientProtocolPBClientImpl over rm3 after 2 fail over attempts. Trying to fail over after sleeping for 140ms.
java.net.ConnectException: Call From n193-132-021/10.193.132.21 to n192-186-030.byted.org:8032 failed on connection exception: java.net.ConnectException: Connection refused; For more details see:  http://wiki.apache.org/hadoop/ConnectionRefused
	at sun.reflect.NativeConstructorAccessorImpl.newInstance0(Native Method)
	at sun.reflect.NativeConstructorAccessorImpl.newInstance(NativeConstructorAccessorImpl.java:62)
	at sun.reflect.DelegatingConstructorAccessorImpl.newInstance(DelegatingConstructorAccessorImpl.java:45)
	at java.lang.reflect.Constructor.newInstance(Constructor.java:423)
	at org.apache.hadoop.net.NetUtils.wrapWithMessage(NetUtils.java:808)
	at org.apache.hadoop.net.NetUtils.wrapException(NetUtils.java:748)
	at org.apache.hadoop.ipc.Client.call(Client.java:1795)
	at org.apache.hadoop.ipc.Client.call(Client.java:1648)
	at org.apache.hadoop.ipc.ProtobufRpcEngine$Invoker.invoke(ProtobufRpcEngine.java:360)
	at com.sun.proxy.$Proxy21.getNewApplication(Unknown Source)
	at org.apache.hadoop.yarn.api.impl.pb.client.ApplicationClientProtocolPBClientImpl.getNewApplication(ApplicationClientProtocolPBClientImpl.java:224)
	at sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)
	at sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)
	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
	at java.lang.reflect.Method.invoke(Method.java:498)
	at org.apache.hadoop.io.retry.RetryInvocationHandler.invokeMethod(RetryInvocationHandler.java:328)
	at org.apache.hadoop.io.retry.RetryInvocationHandler.invoke(RetryInvocationHandler.java:121)
	at com.sun.proxy.$Proxy22.getNewApplication(Unknown Source)
	at org.apache.hadoop.yarn.client.api.impl.ResLakeClientImpl.getNewApplication(ResLakeClientImpl.java:53)
	at org.apache.hadoop.yarn.client.api.impl.ResLakeClientImpl.createApplication(ResLakeClientImpl.java:135)
	at org.apache.spark.deploy.yarn.Client.submitApplication(Client.scala:289)
	at org.apache.spark.deploy.yarn.Client.run(Client.scala:1480)
	at org.apache.spark.deploy.yarn.YarnClusterApplication.start(Client.scala:1950)
	at org.apache.spark.deploy.SparkSubmit.org$apache$spark$deploy$SparkSubmit$$runMain(SparkSubmit.scala:1061)
	at org.apache.spark.deploy.SparkSubmit.doRunMain$1(SparkSubmit.scala:184)
	at org.apache.spark.deploy.SparkSubmit.submit(SparkSubmit.scala:207)
	at org.apache.spark.deploy.SparkSubmit.doSubmit(SparkSubmit.scala:94)
	at org.apache.spark.deploy.SparkSubmit$$anon$2.doSubmit(SparkSubmit.scala:1142)
	at org.apache.spark.deploy.SparkSubmit$.main(SparkSubmit.scala:1151)
	at org.apache.spark.deploy.SparkSubmit.main(SparkSubmit.scala)
Caused by: java.net.ConnectException: Connection refused
	at sun.nio.ch.SocketChannelImpl.checkConnect(Native Method)
	at sun.nio.ch.SocketChannelImpl.finishConnect(SocketChannelImpl.java:717)
	at org.apache.hadoop.net.SocketIOWithTimeout.connect(SocketIOWithTimeout.java:219)
	at org.apache.hadoop.net.NetUtils.connect(NetUtils.java:532)
	at org.apache.hadoop.net.NetUtils.connect(NetUtils.java:496)
	at org.apache.hadoop.ipc.Client$Connection.setupConnection(Client.java:745)
	at org.apache.hadoop.ipc.Client$Connection.setupIOstreams(Client.java:846)
	at org.apache.hadoop.ipc.Client$Connection.access$4100(Client.java:481)
	at org.apache.hadoop.ipc.Client.getConnection(Client.java:1955)
	at org.apache.hadoop.ipc.Client.call(Client.java:1721)
	... 23 more
25/08/02 00:28:03 INFO ConfiguredRMFailoverProxyProvider: Failing over to rm4
25/08/02 00:28:03 INFO Client: Init IPC Client (2064967644) connection to /fdbd:dc61:7:682:0:0:0:69:8032 from quedi.fakhrusy, trySasl=true, tryCustomSasl=false
25/08/02 00:28:03 INFO Client: Get cluster name: vyodel01, dc: MALIVA by two step submit.
25/08/02 00:28:03 WARN Client: Redirect yarn cluster: toko -> vyodel01
25/08/02 00:28:03 INFO Client: Requesting a new application from cluster with 0 NodeManagers
25/08/02 00:28:03 INFO FileSystem: Init FileSystem. Hadoop client version: @@version@@
25/08/02 00:28:03 INFO IOMonitor: IOMonitor disabled
25/08/02 00:28:03 INFO IOScheduler: IOScheduler disabled
25/08/02 00:28:04 INFO ByteTrace: --- BYTETRACE ---
user_agent: "TCE"
user: "quedi.fakhrusy"
application_tags {
  application_id_type: PSM
  application_id: "data.toko.de"
}
application_tags {
  application_id_type: PSM
  application_id: "data.toko.de"
}

25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider:  Log in ConfiguredFailoverProxyProvider Initialized proxy lists: 
 host: harunavaali
 consul enabled: true
 Consul service name:nnproxy.service
 Consul Dcs:maliva,useast1b
 ProxyThresholdNums:3
 AlertNumsDecreaseRate:0.8
 refreshIntervalMS:300000
25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider: conf addressesOfNns: 
[/fdbd:dc61:10:201:0:0:0:19:65212, /fdbd:dc61:10:201:0:0:0:39:65212, /fdbd:dc61:10:201:0:0:0:21:65212, /fdbd:dc61:10:219:0:0:0:166:65212, /fdbd:dc61:10:219:0:0:0:164:65212, /fdbd:dc61:9:179:0:0:0:170:65212, /fdbd:dc61:9:53:0:0:0:45:65212, /fdbd:dc61:9:459:0:0:0:146:65212, /fdbd:dc61:9:453:0:0:0:29:65212, /fdbd:dc61:9:467:0:0:0:159:65212, /fdbd:dccd:cde2:1701:c836:4c84:c116:c91c:65212, /fdbd:dc61:9:563:0:0:0:165:65212, /fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba:65212, /fdbd:dccd:cde2:1701:3df0:ff22:de79:224c:65212, /fdbd:dccd:cde2:1701:3c45:65a5:78a:2293:65212, /fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0:65212, /fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947:65212, /fdbd:dccd:cde2:1701:bcca:cde6:7710:2352:65212, /fdbd:dccd:cde2:1701:d6a:6850:7006:5e24:65212, /fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4:65212, /fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91:65212, /fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef:65212, /fdbd:dccd:cde2:1701:984e:6ad1:904a:690a:65212, /fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2:65212, /fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89:65212, /fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d:65212, /fdbd:dccd:cde2:1701:127f:6414:db51:1acf:65212, /fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8:65212, /fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a:65212, /fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b:65212, /fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271:65212, /fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212, /fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3:65212, /fdbd:dccd:cde2:1701:a009:146:e77c:4166:65212, /fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd:65212, /fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5:65212, /fdbd:dccd:cde2:1701:837b:87d:ae6:39b9:65212, /fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3:65212, /fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f:65212, /fdbd:dccd:cde2:1701:4807:699e:2823:701c:65212, /fdbd:dc61:c:235:0:0:0:139:65212, /fdbd:dc61:a:185:0:0:0:47:65212, /fdbd:dc61:c:235:0:0:0:142:65212, /fdbd:dc61:a:237:0:0:0:31:65212, /fdbd:dc61:a:237:0:0:0:30:65212, /fdbd:dc61:7:266:0:0:0:92:65212, /fdbd:dccd:cde2:2121:626d:508a:3f92:1ab6:65212, /fdbd:dc61:7:266:0:0:0:85:65212, /fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e:65212, /fdbd:dc61:7:272:0:0:0:225:65212, /fdbd:dc61:7:272:0:0:0:208:65212, /fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705:65212, /fdbd:dc61:7:292:0:0:0:209:65212, /fdbd:dccd:cde2:1701:20c8:6f27:be27:bef:65212, /fdbd:dc61:7:278:0:0:0:66:65212, /fdbd:dc61:7:292:0:0:0:207:65212, /fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070:65212, /fdbd:dc61:7:290:0:0:0:105:65212, /fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4:65212, /fdbd:dc61:7:290:0:0:0:85:65212, /fdbd:dc61:101:168:0:0:0:92:65212, /fdbd:dc61:7:294:0:0:0:84:65212, /fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a:65212, /fdbd:dc61:7:294:0:0:0:82:65212, /fdbd:dc61:101:214:0:0:0:221:65212, /fdbd:dc61:7:292:0:0:0:224:65212, /fdbd:dc61:101:214:0:0:0:218:65212, /fdbd:dc61:7:292:0:0:0:213:65212, /fdbd:dc61:101:214:0:0:0:203:65212, /fdbd:dccd:cde2:2121:c953:e08c:a87e:a2a7:65212, /fdbd:dccd:cde2:2121:60c3:4e47:aeb4:7364:65212, /fdbd:dc61:101:214:0:0:0:198:65212, /fdbd:dc61:101:168:0:0:0:76:65212, /fdbd:dc61:101:214:0:0:0:207:65212, /fdbd:dc61:7:282:0:0:0:91:65212, /fdbd:dc61:101:214:0:0:0:215:65212, /fdbd:dc61:7:280:0:0:0:237:65212, /fdbd:dc61:101:168:0:0:0:83:65212, /fdbd:dc61:7:280:0:0:0:224:65212, /fdbd:dc61:101:168:0:0:0:75:65212, /fdbd:dc61:101:109:0:0:0:211:65212, /fdbd:dc61:7:288:0:0:0:217:65212, /fdbd:dc61:101:129:0:0:0:168:65212, /fdbd:dc61:7:288:0:0:0:213:65212, /fdbd:dc61:5:22:0:0:0:196:65212, /fdbd:dc61:7:288:0:0:0:212:65212, /fdbd:dc61:101:134:0:0:0:211:65212, /fdbd:dc61:7:288:0:0:0:208:65212, /fdbd:dc61:7:290:0:0:0:75:65212, /fdbd:dc61:7:290:0:0:0:73:65212, /fdbd:dc61:7:288:0:0:0:232:65212, /fdbd:dc61:101:216:0:0:0:92:65212, /fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377:65212, /fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba:65212, /fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978:65212, /fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5:65212, /fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe:65212, /fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2:65212, /fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d:65212, /fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b:65212, /fdbd:dc61:b:487:0:0:0:134:65212, /fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1:65212, /fdbd:dc61:a:14:0:0:0:107:65212, /fdbd:dc61:c:423:0:0:0:153:65212, /fdbd:dc61:a:15:0:0:0:132:65212, /fdbd:dc61:a:318:0:0:0:91:65212, /fdbd:dc61:a:16:0:0:0:197:65212, /fdbd:dc61:10:195:0:0:0:143:65212, /fdbd:dc61:a:468:0:0:0:235:65212, /fdbd:dc61:10:197:0:0:0:14:65212, /fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3:65212, /fdbd:dc61:10:195:0:0:0:155:65212, /fdbd:dccd:cde2:2121:5813:a26a:fe9a:c90d:65212, /fdbd:dc61:10:199:0:0:0:138:65212, /fdbd:dccd:cde2:2121:caf9:e3a1:18a0:4568:65212, /fdbd:dc61:10:197:0:0:0:53:65212, /fdbd:dccd:cde2:2121:c421:22ef:8950:3e:65212, /fdbd:dc61:10:201:0:0:0:17:65212, /fdbd:dc61:10:199:0:0:0:156:65212]
conf addressesOfNns nums:119
25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider: nnproxyConsulAddresses :[[fdbd:dc61:101:109::211]:65212 {}, [fdbd:dc61:101:129::168]:65212 {}, [fdbd:dc61:101:134::211]:65212 {}, [fdbd:dc61:101:168::75]:65212 {}, [fdbd:dc61:101:168::76]:65212 {}, [fdbd:dc61:101:168::83]:65212 {}, [fdbd:dc61:101:168::92]:65212 {}, [fdbd:dc61:101:214::198]:65212 {}, [fdbd:dc61:101:214::203]:65212 {}, [fdbd:dc61:101:214::207]:65212 {}, [fdbd:dc61:101:214::215]:65212 {}, [fdbd:dc61:101:214::218]:65212 {}, [fdbd:dc61:101:214::221]:65212 {}, [fdbd:dc61:101:216::92]:65212 {}, [fdbd:dc61:10:195::143]:65212 {}, [fdbd:dc61:10:195::155]:65212 {}, [fdbd:dc61:10:197::14]:65212 {}, [fdbd:dc61:10:197::53]:65212 {}, [fdbd:dc61:10:199::138]:65212 {}, [fdbd:dc61:10:199::156]:65212 {}, [fdbd:dc61:10:201::17]:65212 {}, [fdbd:dc61:10:201::19]:65212 {}, [fdbd:dc61:10:201::21]:65212 {}, [fdbd:dc61:10:201::39]:65212 {}, [fdbd:dc61:10:219::164]:65212 {}, [fdbd:dc61:10:219::166]:65212 {}, [fdbd:dc61:5:22::196]:65212 {}, [fdbd:dc61:7:266::85]:65212 {}, [fdbd:dc61:7:266::92]:65212 {}, [fdbd:dc61:7:272::208]:65212 {}, [fdbd:dc61:7:272::225]:65212 {}, [fdbd:dc61:7:278::66]:65212 {}, [fdbd:dc61:7:280::224]:65212 {}, [fdbd:dc61:7:280::237]:65212 {}, [fdbd:dc61:7:282::91]:65212 {}, [fdbd:dc61:7:288::208]:65212 {}, [fdbd:dc61:7:288::212]:65212 {}, [fdbd:dc61:7:288::213]:65212 {}, [fdbd:dc61:7:288::217]:65212 {}, [fdbd:dc61:7:288::232]:65212 {}, [fdbd:dc61:7:290::105]:65212 {}, [fdbd:dc61:7:290::73]:65212 {}, [fdbd:dc61:7:290::75]:65212 {}, [fdbd:dc61:7:290::85]:65212 {}, [fdbd:dc61:7:292::207]:65212 {}, [fdbd:dc61:7:292::213]:65212 {}, [fdbd:dc61:7:292::224]:65212 {}, [fdbd:dc61:7:294::82]:65212 {}, [fdbd:dc61:7:294::84]:65212 {}, [fdbd:dc61:9:179::170]:65212 {}, [fdbd:dc61:9:453::29]:65212 {}, [fdbd:dc61:9:459::146]:65212 {}, [fdbd:dc61:9:467::159]:65212 {}, [fdbd:dc61:9:53::45]:65212 {}, [fdbd:dc61:9:563::165]:65212 {}, [fdbd:dc61:a:14::107]:65212 {}, [fdbd:dc61:a:15::132]:65212 {}, [fdbd:dc61:a:16::197]:65212 {}, [fdbd:dc61:a:185::47]:65212 {}, [fdbd:dc61:a:237::30]:65212 {}, [fdbd:dc61:a:237::31]:65212 {}, [fdbd:dc61:a:318::91]:65212 {}, [fdbd:dc61:a:468::235]:65212 {}, [fdbd:dc61:b:487::134]:65212 {}, [fdbd:dc61:c:235::139]:65212 {}, [fdbd:dc61:c:235::142]:65212 {}, [fdbd:dc61:c:423::153]:65212 {}, [fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a]:65212 {}, [fdbd:dccd:cde2:1701:127f:6414:db51:1acf]:65212 {}, [fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba]:65212 {}, [fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705]:65212 {}, [fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e]:65212 {}, [fdbd:dccd:cde2:1701:20c8:6f27:be27:bef]:65212 {}, [fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b]:65212 {}, [fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0]:65212 {}, [fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a]:65212 {}, [fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5]:65212 {}, [fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f]:65212 {}, [fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4]:65212 {}, [fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271]:65212 {}, [fdbd:dccd:cde2:1701:3c45:65a5:78a:2293]:65212 {}, [fdbd:dccd:cde2:1701:3df0:ff22:de79:224c]:65212 {}, [fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91]:65212 {}, [fdbd:dccd:cde2:1701:4807:699e:2823:701c]:65212 {}, [fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b]:65212 {}, [fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4]:65212 {}, [fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d]:65212 {}, [fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377]:65212 {}, [fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978]:65212 {}, [fdbd:dccd:cde2:1701:837b:87d:ae6:39b9]:65212 {}, [fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3]:65212 {}, [fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89]:65212 {}, [fdbd:dccd:cde2:1701:984e:6ad1:904a:690a]:65212 {}, [fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2]:65212 {}, [fdbd:dccd:cde2:1701:a009:146:e77c:4166]:65212 {}, [fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947]:65212 {}, [fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef]:65212 {}, [fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d]:65212 {}, [fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe]:65212 {}, [fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd]:65212 {}, [fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1]:65212 {}, [fdbd:dccd:cde2:1701:bcca:cde6:7710:2352]:65212 {}, [fdbd:dccd:cde2:1701:c836:4c84:c116:c91c]:65212 {}, [fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3]:65212 {}, [fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5]:65212 {}, [fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070]:65212 {}, [fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2]:65212 {}, [fdbd:dccd:cde2:1701:d6a:6850:7006:5e24]:65212 {}, [fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3]:65212 {}, [fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2]:65212 {}, [fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8]:65212 {}, [fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba]:65212 {}]
 proxyConsulAddress in nnproxy.service.maliva : 
[/fdbd:dc61:101:109:0:0:0:211:65212, /fdbd:dc61:101:129:0:0:0:168:65212, /fdbd:dc61:101:134:0:0:0:211:65212, /fdbd:dc61:101:168:0:0:0:75:65212, /fdbd:dc61:101:168:0:0:0:76:65212, /fdbd:dc61:101:168:0:0:0:83:65212, /fdbd:dc61:101:168:0:0:0:92:65212, /fdbd:dc61:101:214:0:0:0:198:65212, /fdbd:dc61:101:214:0:0:0:203:65212, /fdbd:dc61:101:214:0:0:0:207:65212, /fdbd:dc61:101:214:0:0:0:215:65212, /fdbd:dc61:101:214:0:0:0:218:65212, /fdbd:dc61:101:214:0:0:0:221:65212, /fdbd:dc61:101:216:0:0:0:92:65212, /fdbd:dc61:10:195:0:0:0:143:65212, /fdbd:dc61:10:195:0:0:0:155:65212, /fdbd:dc61:10:197:0:0:0:14:65212, /fdbd:dc61:10:197:0:0:0:53:65212, /fdbd:dc61:10:199:0:0:0:138:65212, /fdbd:dc61:10:199:0:0:0:156:65212, /fdbd:dc61:10:201:0:0:0:17:65212, /fdbd:dc61:10:201:0:0:0:19:65212, /fdbd:dc61:10:201:0:0:0:21:65212, /fdbd:dc61:10:201:0:0:0:39:65212, /fdbd:dc61:10:219:0:0:0:164:65212, /fdbd:dc61:10:219:0:0:0:166:65212, /fdbd:dc61:5:22:0:0:0:196:65212, /fdbd:dc61:7:266:0:0:0:85:65212, /fdbd:dc61:7:266:0:0:0:92:65212, /fdbd:dc61:7:272:0:0:0:208:65212, /fdbd:dc61:7:272:0:0:0:225:65212, /fdbd:dc61:7:278:0:0:0:66:65212, /fdbd:dc61:7:280:0:0:0:224:65212, /fdbd:dc61:7:280:0:0:0:237:65212, /fdbd:dc61:7:282:0:0:0:91:65212, /fdbd:dc61:7:288:0:0:0:208:65212, /fdbd:dc61:7:288:0:0:0:212:65212, /fdbd:dc61:7:288:0:0:0:213:65212, /fdbd:dc61:7:288:0:0:0:217:65212, /fdbd:dc61:7:288:0:0:0:232:65212, /fdbd:dc61:7:290:0:0:0:105:65212, /fdbd:dc61:7:290:0:0:0:73:65212, /fdbd:dc61:7:290:0:0:0:75:65212, /fdbd:dc61:7:290:0:0:0:85:65212, /fdbd:dc61:7:292:0:0:0:207:65212, /fdbd:dc61:7:292:0:0:0:213:65212, /fdbd:dc61:7:292:0:0:0:224:65212, /fdbd:dc61:7:294:0:0:0:82:65212, /fdbd:dc61:7:294:0:0:0:84:65212, /fdbd:dc61:9:179:0:0:0:170:65212, /fdbd:dc61:9:453:0:0:0:29:65212, /fdbd:dc61:9:459:0:0:0:146:65212, /fdbd:dc61:9:467:0:0:0:159:65212, /fdbd:dc61:9:53:0:0:0:45:65212, /fdbd:dc61:9:563:0:0:0:165:65212, /fdbd:dc61:a:14:0:0:0:107:65212, /fdbd:dc61:a:15:0:0:0:132:65212, /fdbd:dc61:a:16:0:0:0:197:65212, /fdbd:dc61:a:185:0:0:0:47:65212, /fdbd:dc61:a:237:0:0:0:30:65212, /fdbd:dc61:a:237:0:0:0:31:65212, /fdbd:dc61:a:318:0:0:0:91:65212, /fdbd:dc61:a:468:0:0:0:235:65212, /fdbd:dc61:b:487:0:0:0:134:65212, /fdbd:dc61:c:235:0:0:0:139:65212, /fdbd:dc61:c:235:0:0:0:142:65212, /fdbd:dc61:c:423:0:0:0:153:65212, /fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a:65212, /fdbd:dccd:cde2:1701:127f:6414:db51:1acf:65212, /fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba:65212, /fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705:65212, /fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e:65212, /fdbd:dccd:cde2:1701:20c8:6f27:be27:bef:65212, /fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b:65212, /fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0:65212, /fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a:65212, /fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5:65212, /fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f:65212, /fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4:65212, /fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271:65212, /fdbd:dccd:cde2:1701:3c45:65a5:78a:2293:65212, /fdbd:dccd:cde2:1701:3df0:ff22:de79:224c:65212, /fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91:65212, /fdbd:dccd:cde2:1701:4807:699e:2823:701c:65212, /fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b:65212, /fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4:65212, /fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d:65212, /fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377:65212, /fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978:65212, /fdbd:dccd:cde2:1701:837b:87d:ae6:39b9:65212, /fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3:65212, /fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89:65212, /fdbd:dccd:cde2:1701:984e:6ad1:904a:690a:65212, /fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2:65212, /fdbd:dccd:cde2:1701:a009:146:e77c:4166:65212, /fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947:65212, /fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef:65212, /fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d:65212, /fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe:65212, /fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd:65212, /fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1:65212, /fdbd:dccd:cde2:1701:bcca:cde6:7710:2352:65212, /fdbd:dccd:cde2:1701:c836:4c84:c116:c91c:65212, /fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3:65212, /fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5:65212, /fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070:65212, /fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212, /fdbd:dccd:cde2:1701:d6a:6850:7006:5e24:65212, /fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3:65212, /fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2:65212, /fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8:65212, /fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba:65212]
 proxyConsulAddress nums:112
25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider: nnproxyConsulAddresses :[]
 proxyConsulAddress in nnproxy.service.useast1b : 
[]
 proxyConsulAddress nums:0
25/08/02 00:28:04 INFO RefreshNNAddressTimer: refresh address timer task
25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider: nnproxyConsulAddresses :[[fdbd:dc61:101:109::211]:65212 {}, [fdbd:dc61:101:129::168]:65212 {}, [fdbd:dc61:101:134::211]:65212 {}, [fdbd:dc61:101:168::75]:65212 {}, [fdbd:dc61:101:168::76]:65212 {}, [fdbd:dc61:101:168::83]:65212 {}, [fdbd:dc61:101:168::92]:65212 {}, [fdbd:dc61:101:214::198]:65212 {}, [fdbd:dc61:101:214::203]:65212 {}, [fdbd:dc61:101:214::207]:65212 {}, [fdbd:dc61:101:214::215]:65212 {}, [fdbd:dc61:101:214::218]:65212 {}, [fdbd:dc61:101:214::221]:65212 {}, [fdbd:dc61:101:216::92]:65212 {}, [fdbd:dc61:10:195::143]:65212 {}, [fdbd:dc61:10:195::155]:65212 {}, [fdbd:dc61:10:197::14]:65212 {}, [fdbd:dc61:10:197::53]:65212 {}, [fdbd:dc61:10:199::138]:65212 {}, [fdbd:dc61:10:199::156]:65212 {}, [fdbd:dc61:10:201::17]:65212 {}, [fdbd:dc61:10:201::19]:65212 {}, [fdbd:dc61:10:201::21]:65212 {}, [fdbd:dc61:10:201::39]:65212 {}, [fdbd:dc61:10:219::164]:65212 {}, [fdbd:dc61:10:219::166]:65212 {}, [fdbd:dc61:5:22::196]:65212 {}, [fdbd:dc61:7:266::85]:65212 {}, [fdbd:dc61:7:266::92]:65212 {}, [fdbd:dc61:7:272::208]:65212 {}, [fdbd:dc61:7:272::225]:65212 {}, [fdbd:dc61:7:278::66]:65212 {}, [fdbd:dc61:7:280::224]:65212 {}, [fdbd:dc61:7:280::237]:65212 {}, [fdbd:dc61:7:282::91]:65212 {}, [fdbd:dc61:7:288::208]:65212 {}, [fdbd:dc61:7:288::212]:65212 {}, [fdbd:dc61:7:288::213]:65212 {}, [fdbd:dc61:7:288::217]:65212 {}, [fdbd:dc61:7:288::232]:65212 {}, [fdbd:dc61:7:290::105]:65212 {}, [fdbd:dc61:7:290::73]:65212 {}, [fdbd:dc61:7:290::75]:65212 {}, [fdbd:dc61:7:290::85]:65212 {}, [fdbd:dc61:7:292::207]:65212 {}, [fdbd:dc61:7:292::213]:65212 {}, [fdbd:dc61:7:292::224]:65212 {}, [fdbd:dc61:7:294::82]:65212 {}, [fdbd:dc61:7:294::84]:65212 {}, [fdbd:dc61:9:179::170]:65212 {}, [fdbd:dc61:9:453::29]:65212 {}, [fdbd:dc61:9:459::146]:65212 {}, [fdbd:dc61:9:467::159]:65212 {}, [fdbd:dc61:9:53::45]:65212 {}, [fdbd:dc61:9:563::165]:65212 {}, [fdbd:dc61:a:14::107]:65212 {}, [fdbd:dc61:a:15::132]:65212 {}, [fdbd:dc61:a:16::197]:65212 {}, [fdbd:dc61:a:185::47]:65212 {}, [fdbd:dc61:a:237::30]:65212 {}, [fdbd:dc61:a:237::31]:65212 {}, [fdbd:dc61:a:318::91]:65212 {}, [fdbd:dc61:a:468::235]:65212 {}, [fdbd:dc61:b:487::134]:65212 {}, [fdbd:dc61:c:235::139]:65212 {}, [fdbd:dc61:c:235::142]:65212 {}, [fdbd:dc61:c:423::153]:65212 {}, [fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a]:65212 {}, [fdbd:dccd:cde2:1701:127f:6414:db51:1acf]:65212 {}, [fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba]:65212 {}, [fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705]:65212 {}, [fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e]:65212 {}, [fdbd:dccd:cde2:1701:20c8:6f27:be27:bef]:65212 {}, [fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b]:65212 {}, [fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0]:65212 {}, [fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a]:65212 {}, [fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5]:65212 {}, [fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f]:65212 {}, [fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4]:65212 {}, [fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271]:65212 {}, [fdbd:dccd:cde2:1701:3c45:65a5:78a:2293]:65212 {}, [fdbd:dccd:cde2:1701:3df0:ff22:de79:224c]:65212 {}, [fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91]:65212 {}, [fdbd:dccd:cde2:1701:4807:699e:2823:701c]:65212 {}, [fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b]:65212 {}, [fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4]:65212 {}, [fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d]:65212 {}, [fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377]:65212 {}, [fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978]:65212 {}, [fdbd:dccd:cde2:1701:837b:87d:ae6:39b9]:65212 {}, [fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3]:65212 {}, [fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89]:65212 {}, [fdbd:dccd:cde2:1701:984e:6ad1:904a:690a]:65212 {}, [fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2]:65212 {}, [fdbd:dccd:cde2:1701:a009:146:e77c:4166]:65212 {}, [fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947]:65212 {}, [fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef]:65212 {}, [fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d]:65212 {}, [fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe]:65212 {}, [fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd]:65212 {}, [fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1]:65212 {}, [fdbd:dccd:cde2:1701:bcca:cde6:7710:2352]:65212 {}, [fdbd:dccd:cde2:1701:c836:4c84:c116:c91c]:65212 {}, [fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3]:65212 {}, [fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5]:65212 {}, [fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070]:65212 {}, [fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2]:65212 {}, [fdbd:dccd:cde2:1701:d6a:6850:7006:5e24]:65212 {}, [fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3]:65212 {}, [fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2]:65212 {}, [fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8]:65212 {}, [fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba]:65212 {}]
 proxyConsulAddress in nnproxy.service.maliva : 
[/fdbd:dc61:101:109:0:0:0:211:65212, /fdbd:dc61:101:129:0:0:0:168:65212, /fdbd:dc61:101:134:0:0:0:211:65212, /fdbd:dc61:101:168:0:0:0:75:65212, /fdbd:dc61:101:168:0:0:0:76:65212, /fdbd:dc61:101:168:0:0:0:83:65212, /fdbd:dc61:101:168:0:0:0:92:65212, /fdbd:dc61:101:214:0:0:0:198:65212, /fdbd:dc61:101:214:0:0:0:203:65212, /fdbd:dc61:101:214:0:0:0:207:65212, /fdbd:dc61:101:214:0:0:0:215:65212, /fdbd:dc61:101:214:0:0:0:218:65212, /fdbd:dc61:101:214:0:0:0:221:65212, /fdbd:dc61:101:216:0:0:0:92:65212, /fdbd:dc61:10:195:0:0:0:143:65212, /fdbd:dc61:10:195:0:0:0:155:65212, /fdbd:dc61:10:197:0:0:0:14:65212, /fdbd:dc61:10:197:0:0:0:53:65212, /fdbd:dc61:10:199:0:0:0:138:65212, /fdbd:dc61:10:199:0:0:0:156:65212, /fdbd:dc61:10:201:0:0:0:17:65212, /fdbd:dc61:10:201:0:0:0:19:65212, /fdbd:dc61:10:201:0:0:0:21:65212, /fdbd:dc61:10:201:0:0:0:39:65212, /fdbd:dc61:10:219:0:0:0:164:65212, /fdbd:dc61:10:219:0:0:0:166:65212, /fdbd:dc61:5:22:0:0:0:196:65212, /fdbd:dc61:7:266:0:0:0:85:65212, /fdbd:dc61:7:266:0:0:0:92:65212, /fdbd:dc61:7:272:0:0:0:208:65212, /fdbd:dc61:7:272:0:0:0:225:65212, /fdbd:dc61:7:278:0:0:0:66:65212, /fdbd:dc61:7:280:0:0:0:224:65212, /fdbd:dc61:7:280:0:0:0:237:65212, /fdbd:dc61:7:282:0:0:0:91:65212, /fdbd:dc61:7:288:0:0:0:208:65212, /fdbd:dc61:7:288:0:0:0:212:65212, /fdbd:dc61:7:288:0:0:0:213:65212, /fdbd:dc61:7:288:0:0:0:217:65212, /fdbd:dc61:7:288:0:0:0:232:65212, /fdbd:dc61:7:290:0:0:0:105:65212, /fdbd:dc61:7:290:0:0:0:73:65212, /fdbd:dc61:7:290:0:0:0:75:65212, /fdbd:dc61:7:290:0:0:0:85:65212, /fdbd:dc61:7:292:0:0:0:207:65212, /fdbd:dc61:7:292:0:0:0:213:65212, /fdbd:dc61:7:292:0:0:0:224:65212, /fdbd:dc61:7:294:0:0:0:82:65212, /fdbd:dc61:7:294:0:0:0:84:65212, /fdbd:dc61:9:179:0:0:0:170:65212, /fdbd:dc61:9:453:0:0:0:29:65212, /fdbd:dc61:9:459:0:0:0:146:65212, /fdbd:dc61:9:467:0:0:0:159:65212, /fdbd:dc61:9:53:0:0:0:45:65212, /fdbd:dc61:9:563:0:0:0:165:65212, /fdbd:dc61:a:14:0:0:0:107:65212, /fdbd:dc61:a:15:0:0:0:132:65212, /fdbd:dc61:a:16:0:0:0:197:65212, /fdbd:dc61:a:185:0:0:0:47:65212, /fdbd:dc61:a:237:0:0:0:30:65212, /fdbd:dc61:a:237:0:0:0:31:65212, /fdbd:dc61:a:318:0:0:0:91:65212, /fdbd:dc61:a:468:0:0:0:235:65212, /fdbd:dc61:b:487:0:0:0:134:65212, /fdbd:dc61:c:235:0:0:0:139:65212, /fdbd:dc61:c:235:0:0:0:142:65212, /fdbd:dc61:c:423:0:0:0:153:65212, /fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a:65212, /fdbd:dccd:cde2:1701:127f:6414:db51:1acf:65212, /fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba:65212, /fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705:65212, /fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e:65212, /fdbd:dccd:cde2:1701:20c8:6f27:be27:bef:65212, /fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b:65212, /fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0:65212, /fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a:65212, /fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5:65212, /fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f:65212, /fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4:65212, /fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271:65212, /fdbd:dccd:cde2:1701:3c45:65a5:78a:2293:65212, /fdbd:dccd:cde2:1701:3df0:ff22:de79:224c:65212, /fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91:65212, /fdbd:dccd:cde2:1701:4807:699e:2823:701c:65212, /fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b:65212, /fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4:65212, /fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d:65212, /fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377:65212, /fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978:65212, /fdbd:dccd:cde2:1701:837b:87d:ae6:39b9:65212, /fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3:65212, /fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89:65212, /fdbd:dccd:cde2:1701:984e:6ad1:904a:690a:65212, /fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2:65212, /fdbd:dccd:cde2:1701:a009:146:e77c:4166:65212, /fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947:65212, /fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef:65212, /fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d:65212, /fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe:65212, /fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd:65212, /fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1:65212, /fdbd:dccd:cde2:1701:bcca:cde6:7710:2352:65212, /fdbd:dccd:cde2:1701:c836:4c84:c116:c91c:65212, /fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3:65212, /fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5:65212, /fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070:65212, /fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212, /fdbd:dccd:cde2:1701:d6a:6850:7006:5e24:65212, /fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3:65212, /fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2:65212, /fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8:65212, /fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba:65212]
 proxyConsulAddress nums:112
25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider: nnproxyConsulAddresses :[]
 proxyConsulAddress in nnproxy.service.useast1b : 
[]
 proxyConsulAddress nums:0
25/08/02 00:28:04 INFO RefreshNNAddressTimer: Worker tries to refresh nn list periodically
25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider: Attempting to refresh nn address...
25/08/02 00:28:04 INFO DFSClient: Using switch reads; ; threshold=30ms; window length=16; change block reader ratio=0.5; read in same dc weight=4; increase read size min speed up=5; default block reader minimum read bytes=1MB; maximum read bytes=100MB; minimum read bytes=2MB
25/08/02 00:28:04 INFO DFSClient: initialize client metrics with metricTag normal applicationId:data.olap.tqs_worker_jar_va_priest ...
25/08/02 00:28:04 INFO FileSystem: Initialize DistributedFileSystem. Yarn Deploy version: @@version@@
25/08/02 00:28:04 INFO CssUtils: coordinator coordinate with application_1753835792995_4652660
25/08/02 00:28:04 INFO FileSystem: Init FileSystem. Hadoop client version: @@version@@
25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider:  Log in ConfiguredFailoverProxyProvider Initialized proxy lists: 
 host: harunava
 consul enabled: true
 Consul service name:nnproxy.service
 Consul Dcs:maliva,useast1b
 ProxyThresholdNums:3
 AlertNumsDecreaseRate:0.8
 refreshIntervalMS:300000
25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider: conf addressesOfNns: 
[/fdbd:dc61:10:201:0:0:0:19:65212, /fdbd:dc61:10:201:0:0:0:39:65212, /fdbd:dc61:10:201:0:0:0:21:65212, /fdbd:dc61:10:219:0:0:0:166:65212, /fdbd:dc61:10:219:0:0:0:164:65212, /fdbd:dc61:9:179:0:0:0:170:65212, /fdbd:dc61:9:53:0:0:0:45:65212, /fdbd:dc61:9:459:0:0:0:146:65212, /fdbd:dc61:9:453:0:0:0:29:65212, /fdbd:dc61:9:467:0:0:0:159:65212, /fdbd:dccd:cde2:1701:c836:4c84:c116:c91c:65212, /fdbd:dc61:9:563:0:0:0:165:65212, /fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba:65212, /fdbd:dccd:cde2:1701:3df0:ff22:de79:224c:65212, /fdbd:dccd:cde2:1701:3c45:65a5:78a:2293:65212, /fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0:65212, /fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947:65212, /fdbd:dccd:cde2:1701:bcca:cde6:7710:2352:65212, /fdbd:dccd:cde2:1701:d6a:6850:7006:5e24:65212, /fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4:65212, /fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91:65212, /fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef:65212, /fdbd:dccd:cde2:1701:984e:6ad1:904a:690a:65212, /fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2:65212, /fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89:65212, /fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d:65212, /fdbd:dccd:cde2:1701:127f:6414:db51:1acf:65212, /fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8:65212, /fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a:65212, /fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b:65212, /fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271:65212, /fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212, /fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3:65212, /fdbd:dccd:cde2:1701:a009:146:e77c:4166:65212, /fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd:65212, /fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5:65212, /fdbd:dccd:cde2:1701:837b:87d:ae6:39b9:65212, /fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3:65212, /fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f:65212, /fdbd:dccd:cde2:1701:4807:699e:2823:701c:65212, /fdbd:dc61:c:235:0:0:0:139:65212, /fdbd:dc61:a:185:0:0:0:47:65212, /fdbd:dc61:c:235:0:0:0:142:65212, /fdbd:dc61:a:237:0:0:0:31:65212, /fdbd:dc61:a:237:0:0:0:30:65212, /fdbd:dc61:7:266:0:0:0:92:65212, /fdbd:dccd:cde2:2121:626d:508a:3f92:1ab6:65212, /fdbd:dc61:7:266:0:0:0:85:65212, /fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e:65212, /fdbd:dc61:7:272:0:0:0:225:65212, /fdbd:dc61:7:272:0:0:0:208:65212, /fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705:65212, /fdbd:dc61:7:292:0:0:0:209:65212, /fdbd:dccd:cde2:1701:20c8:6f27:be27:bef:65212, /fdbd:dc61:7:278:0:0:0:66:65212, /fdbd:dc61:7:292:0:0:0:207:65212, /fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070:65212, /fdbd:dc61:7:290:0:0:0:105:65212, /fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4:65212, /fdbd:dc61:7:290:0:0:0:85:65212, /fdbd:dc61:101:168:0:0:0:92:65212, /fdbd:dc61:7:294:0:0:0:84:65212, /fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a:65212, /fdbd:dc61:7:294:0:0:0:82:65212, /fdbd:dc61:101:214:0:0:0:221:65212, /fdbd:dc61:7:292:0:0:0:224:65212, /fdbd:dc61:101:214:0:0:0:218:65212, /fdbd:dc61:7:292:0:0:0:213:65212, /fdbd:dc61:101:214:0:0:0:203:65212, /fdbd:dccd:cde2:2121:c953:e08c:a87e:a2a7:65212, /fdbd:dccd:cde2:2121:60c3:4e47:aeb4:7364:65212, /fdbd:dc61:101:214:0:0:0:198:65212, /fdbd:dc61:101:168:0:0:0:76:65212, /fdbd:dc61:101:214:0:0:0:207:65212, /fdbd:dc61:7:282:0:0:0:91:65212, /fdbd:dc61:101:214:0:0:0:215:65212, /fdbd:dc61:7:280:0:0:0:237:65212, /fdbd:dc61:101:168:0:0:0:83:65212, /fdbd:dc61:7:280:0:0:0:224:65212, /fdbd:dc61:101:168:0:0:0:75:65212, /fdbd:dc61:101:109:0:0:0:211:65212, /fdbd:dc61:7:288:0:0:0:217:65212, /fdbd:dc61:101:129:0:0:0:168:65212, /fdbd:dc61:7:288:0:0:0:213:65212, /fdbd:dc61:5:22:0:0:0:196:65212, /fdbd:dc61:7:288:0:0:0:212:65212, /fdbd:dc61:101:134:0:0:0:211:65212, /fdbd:dc61:7:288:0:0:0:208:65212, /fdbd:dc61:7:290:0:0:0:75:65212, /fdbd:dc61:7:290:0:0:0:73:65212, /fdbd:dc61:7:288:0:0:0:232:65212, /fdbd:dc61:101:216:0:0:0:92:65212, /fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377:65212, /fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba:65212, /fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978:65212, /fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5:65212, /fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe:65212, /fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2:65212, /fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d:65212, /fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b:65212, /fdbd:dc61:b:487:0:0:0:134:65212, /fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1:65212, /fdbd:dc61:a:14:0:0:0:107:65212, /fdbd:dc61:c:423:0:0:0:153:65212, /fdbd:dc61:a:15:0:0:0:132:65212, /fdbd:dc61:a:318:0:0:0:91:65212, /fdbd:dc61:a:16:0:0:0:197:65212, /fdbd:dc61:10:195:0:0:0:143:65212, /fdbd:dc61:a:468:0:0:0:235:65212, /fdbd:dc61:10:197:0:0:0:14:65212, /fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3:65212, /fdbd:dc61:10:195:0:0:0:155:65212, /fdbd:dccd:cde2:2121:5813:a26a:fe9a:c90d:65212, /fdbd:dc61:10:199:0:0:0:138:65212, /fdbd:dccd:cde2:2121:caf9:e3a1:18a0:4568:65212, /fdbd:dc61:10:197:0:0:0:53:65212, /fdbd:dccd:cde2:2121:c421:22ef:8950:3e:65212, /fdbd:dc61:10:201:0:0:0:17:65212, /fdbd:dc61:10:199:0:0:0:156:65212]
conf addressesOfNns nums:119
25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider: nnproxyConsulAddresses :[[fdbd:dc61:101:109::211]:65212 {}, [fdbd:dc61:101:129::168]:65212 {}, [fdbd:dc61:101:134::211]:65212 {}, [fdbd:dc61:101:168::75]:65212 {}, [fdbd:dc61:101:168::76]:65212 {}, [fdbd:dc61:101:168::83]:65212 {}, [fdbd:dc61:101:168::92]:65212 {}, [fdbd:dc61:101:214::198]:65212 {}, [fdbd:dc61:101:214::203]:65212 {}, [fdbd:dc61:101:214::207]:65212 {}, [fdbd:dc61:101:214::215]:65212 {}, [fdbd:dc61:101:214::218]:65212 {}, [fdbd:dc61:101:214::221]:65212 {}, [fdbd:dc61:101:216::92]:65212 {}, [fdbd:dc61:10:195::143]:65212 {}, [fdbd:dc61:10:195::155]:65212 {}, [fdbd:dc61:10:197::14]:65212 {}, [fdbd:dc61:10:197::53]:65212 {}, [fdbd:dc61:10:199::138]:65212 {}, [fdbd:dc61:10:199::156]:65212 {}, [fdbd:dc61:10:201::17]:65212 {}, [fdbd:dc61:10:201::19]:65212 {}, [fdbd:dc61:10:201::21]:65212 {}, [fdbd:dc61:10:201::39]:65212 {}, [fdbd:dc61:10:219::164]:65212 {}, [fdbd:dc61:10:219::166]:65212 {}, [fdbd:dc61:5:22::196]:65212 {}, [fdbd:dc61:7:266::85]:65212 {}, [fdbd:dc61:7:266::92]:65212 {}, [fdbd:dc61:7:272::208]:65212 {}, [fdbd:dc61:7:272::225]:65212 {}, [fdbd:dc61:7:278::66]:65212 {}, [fdbd:dc61:7:280::224]:65212 {}, [fdbd:dc61:7:280::237]:65212 {}, [fdbd:dc61:7:282::91]:65212 {}, [fdbd:dc61:7:288::208]:65212 {}, [fdbd:dc61:7:288::212]:65212 {}, [fdbd:dc61:7:288::213]:65212 {}, [fdbd:dc61:7:288::217]:65212 {}, [fdbd:dc61:7:288::232]:65212 {}, [fdbd:dc61:7:290::105]:65212 {}, [fdbd:dc61:7:290::73]:65212 {}, [fdbd:dc61:7:290::75]:65212 {}, [fdbd:dc61:7:290::85]:65212 {}, [fdbd:dc61:7:292::207]:65212 {}, [fdbd:dc61:7:292::213]:65212 {}, [fdbd:dc61:7:292::224]:65212 {}, [fdbd:dc61:7:294::82]:65212 {}, [fdbd:dc61:7:294::84]:65212 {}, [fdbd:dc61:9:179::170]:65212 {}, [fdbd:dc61:9:453::29]:65212 {}, [fdbd:dc61:9:459::146]:65212 {}, [fdbd:dc61:9:467::159]:65212 {}, [fdbd:dc61:9:53::45]:65212 {}, [fdbd:dc61:9:563::165]:65212 {}, [fdbd:dc61:a:14::107]:65212 {}, [fdbd:dc61:a:15::132]:65212 {}, [fdbd:dc61:a:16::197]:65212 {}, [fdbd:dc61:a:185::47]:65212 {}, [fdbd:dc61:a:237::30]:65212 {}, [fdbd:dc61:a:237::31]:65212 {}, [fdbd:dc61:a:318::91]:65212 {}, [fdbd:dc61:a:468::235]:65212 {}, [fdbd:dc61:b:487::134]:65212 {}, [fdbd:dc61:c:235::139]:65212 {}, [fdbd:dc61:c:235::142]:65212 {}, [fdbd:dc61:c:423::153]:65212 {}, [fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a]:65212 {}, [fdbd:dccd:cde2:1701:127f:6414:db51:1acf]:65212 {}, [fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba]:65212 {}, [fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705]:65212 {}, [fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e]:65212 {}, [fdbd:dccd:cde2:1701:20c8:6f27:be27:bef]:65212 {}, [fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b]:65212 {}, [fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0]:65212 {}, [fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a]:65212 {}, [fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5]:65212 {}, [fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f]:65212 {}, [fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4]:65212 {}, [fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271]:65212 {}, [fdbd:dccd:cde2:1701:3c45:65a5:78a:2293]:65212 {}, [fdbd:dccd:cde2:1701:3df0:ff22:de79:224c]:65212 {}, [fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91]:65212 {}, [fdbd:dccd:cde2:1701:4807:699e:2823:701c]:65212 {}, [fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b]:65212 {}, [fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4]:65212 {}, [fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d]:65212 {}, [fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377]:65212 {}, [fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978]:65212 {}, [fdbd:dccd:cde2:1701:837b:87d:ae6:39b9]:65212 {}, [fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3]:65212 {}, [fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89]:65212 {}, [fdbd:dccd:cde2:1701:984e:6ad1:904a:690a]:65212 {}, [fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2]:65212 {}, [fdbd:dccd:cde2:1701:a009:146:e77c:4166]:65212 {}, [fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947]:65212 {}, [fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef]:65212 {}, [fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d]:65212 {}, [fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe]:65212 {}, [fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd]:65212 {}, [fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1]:65212 {}, [fdbd:dccd:cde2:1701:bcca:cde6:7710:2352]:65212 {}, [fdbd:dccd:cde2:1701:c836:4c84:c116:c91c]:65212 {}, [fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3]:65212 {}, [fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5]:65212 {}, [fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070]:65212 {}, [fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2]:65212 {}, [fdbd:dccd:cde2:1701:d6a:6850:7006:5e24]:65212 {}, [fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3]:65212 {}, [fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2]:65212 {}, [fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8]:65212 {}, [fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba]:65212 {}]
 proxyConsulAddress in nnproxy.service.maliva : 
[/fdbd:dc61:101:109:0:0:0:211:65212, /fdbd:dc61:101:129:0:0:0:168:65212, /fdbd:dc61:101:134:0:0:0:211:65212, /fdbd:dc61:101:168:0:0:0:75:65212, /fdbd:dc61:101:168:0:0:0:76:65212, /fdbd:dc61:101:168:0:0:0:83:65212, /fdbd:dc61:101:168:0:0:0:92:65212, /fdbd:dc61:101:214:0:0:0:198:65212, /fdbd:dc61:101:214:0:0:0:203:65212, /fdbd:dc61:101:214:0:0:0:207:65212, /fdbd:dc61:101:214:0:0:0:215:65212, /fdbd:dc61:101:214:0:0:0:218:65212, /fdbd:dc61:101:214:0:0:0:221:65212, /fdbd:dc61:101:216:0:0:0:92:65212, /fdbd:dc61:10:195:0:0:0:143:65212, /fdbd:dc61:10:195:0:0:0:155:65212, /fdbd:dc61:10:197:0:0:0:14:65212, /fdbd:dc61:10:197:0:0:0:53:65212, /fdbd:dc61:10:199:0:0:0:138:65212, /fdbd:dc61:10:199:0:0:0:156:65212, /fdbd:dc61:10:201:0:0:0:17:65212, /fdbd:dc61:10:201:0:0:0:19:65212, /fdbd:dc61:10:201:0:0:0:21:65212, /fdbd:dc61:10:201:0:0:0:39:65212, /fdbd:dc61:10:219:0:0:0:164:65212, /fdbd:dc61:10:219:0:0:0:166:65212, /fdbd:dc61:5:22:0:0:0:196:65212, /fdbd:dc61:7:266:0:0:0:85:65212, /fdbd:dc61:7:266:0:0:0:92:65212, /fdbd:dc61:7:272:0:0:0:208:65212, /fdbd:dc61:7:272:0:0:0:225:65212, /fdbd:dc61:7:278:0:0:0:66:65212, /fdbd:dc61:7:280:0:0:0:224:65212, /fdbd:dc61:7:280:0:0:0:237:65212, /fdbd:dc61:7:282:0:0:0:91:65212, /fdbd:dc61:7:288:0:0:0:208:65212, /fdbd:dc61:7:288:0:0:0:212:65212, /fdbd:dc61:7:288:0:0:0:213:65212, /fdbd:dc61:7:288:0:0:0:217:65212, /fdbd:dc61:7:288:0:0:0:232:65212, /fdbd:dc61:7:290:0:0:0:105:65212, /fdbd:dc61:7:290:0:0:0:73:65212, /fdbd:dc61:7:290:0:0:0:75:65212, /fdbd:dc61:7:290:0:0:0:85:65212, /fdbd:dc61:7:292:0:0:0:207:65212, /fdbd:dc61:7:292:0:0:0:213:65212, /fdbd:dc61:7:292:0:0:0:224:65212, /fdbd:dc61:7:294:0:0:0:82:65212, /fdbd:dc61:7:294:0:0:0:84:65212, /fdbd:dc61:9:179:0:0:0:170:65212, /fdbd:dc61:9:453:0:0:0:29:65212, /fdbd:dc61:9:459:0:0:0:146:65212, /fdbd:dc61:9:467:0:0:0:159:65212, /fdbd:dc61:9:53:0:0:0:45:65212, /fdbd:dc61:9:563:0:0:0:165:65212, /fdbd:dc61:a:14:0:0:0:107:65212, /fdbd:dc61:a:15:0:0:0:132:65212, /fdbd:dc61:a:16:0:0:0:197:65212, /fdbd:dc61:a:185:0:0:0:47:65212, /fdbd:dc61:a:237:0:0:0:30:65212, /fdbd:dc61:a:237:0:0:0:31:65212, /fdbd:dc61:a:318:0:0:0:91:65212, /fdbd:dc61:a:468:0:0:0:235:65212, /fdbd:dc61:b:487:0:0:0:134:65212, /fdbd:dc61:c:235:0:0:0:139:65212, /fdbd:dc61:c:235:0:0:0:142:65212, /fdbd:dc61:c:423:0:0:0:153:65212, /fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a:65212, /fdbd:dccd:cde2:1701:127f:6414:db51:1acf:65212, /fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba:65212, /fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705:65212, /fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e:65212, /fdbd:dccd:cde2:1701:20c8:6f27:be27:bef:65212, /fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b:65212, /fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0:65212, /fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a:65212, /fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5:65212, /fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f:65212, /fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4:65212, /fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271:65212, /fdbd:dccd:cde2:1701:3c45:65a5:78a:2293:65212, /fdbd:dccd:cde2:1701:3df0:ff22:de79:224c:65212, /fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91:65212, /fdbd:dccd:cde2:1701:4807:699e:2823:701c:65212, /fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b:65212, /fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4:65212, /fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d:65212, /fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377:65212, /fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978:65212, /fdbd:dccd:cde2:1701:837b:87d:ae6:39b9:65212, /fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3:65212, /fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89:65212, /fdbd:dccd:cde2:1701:984e:6ad1:904a:690a:65212, /fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2:65212, /fdbd:dccd:cde2:1701:a009:146:e77c:4166:65212, /fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947:65212, /fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef:65212, /fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d:65212, /fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe:65212, /fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd:65212, /fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1:65212, /fdbd:dccd:cde2:1701:bcca:cde6:7710:2352:65212, /fdbd:dccd:cde2:1701:c836:4c84:c116:c91c:65212, /fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3:65212, /fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5:65212, /fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070:65212, /fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212, /fdbd:dccd:cde2:1701:d6a:6850:7006:5e24:65212, /fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3:65212, /fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2:65212, /fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8:65212, /fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba:65212]
 proxyConsulAddress nums:112
25/08/02 00:28:04 INFO ConfiguredFailoverProxyProvider: nnproxyConsulAddresses :[]
 proxyConsulAddress in nnproxy.service.useast1b : 
[]
 proxyConsulAddress nums:0
25/08/02 00:28:04 INFO DFSClient: Using switch reads; ; threshold=30ms; window length=16; change block reader ratio=0.5; read in same dc weight=4; increase read size min speed up=5; default block reader minimum read bytes=1MB; maximum read bytes=100MB; minimum read bytes=2MB
25/08/02 00:28:04 INFO FileSystem: Initialize DistributedFileSystem. Yarn Deploy version: @@version@@
25/08/02 00:28:04 INFO YarnConfiguration: Change cluster to vyeodel01 (by env:YARN_CLUSTER_NAME)
25/08/02 00:28:05 INFO Configuration: found resource resource-types.xml at file:/opt/tiger/yarn_deploy/hadoop-2.6.0-cdh5.4.4/conf/resource-types.xml
25/08/02 00:28:05 INFO ResourceUtils: Adding resource type - name = yarn.io/gpu, units = , type = COUNTABLE
25/08/02 00:28:05 INFO ResourceUtils: Adding resource type - name = yarn.io/tpu-v3-base, units = , type = COUNTABLE
25/08/02 00:28:05 INFO ResourceUtils: Adding resource type - name = yarn.io/tpu-v3-pod, units = , type = COUNTABLE
25/08/02 00:28:05 INFO ResourceUtils: Adding resource type - name = yarn.io/port, units = , type = COUNTABLE
25/08/02 00:28:05 INFO ResourceUtils: Adding resource type - name = memory-mb, units = Mi, type = COUNTABLE
25/08/02 00:28:05 INFO ResourceUtils: Adding resource type - name = vcores, units = , type = COUNTABLE
25/08/02 00:28:05 INFO ResourceUtils: Adding resource type - name = vcores-milli, units = m, type = COUNTABLE
25/08/02 00:28:05 INFO Client: Verifying our application has not requested more than the maximum memory capability of the cluster (1028576 MB per container)
25/08/02 00:28:05 INFO Client: Will allocate AM container, with 10240 MB memory including 8192 MB overhead
25/08/02 00:28:05 INFO Client: Setting up container launch context for our AM
25/08/02 00:28:05 INFO Client: Init IPC Client (2064967644) connection to /fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212 from quedi.fakhrusy, trySasl=true, tryCustomSasl=false
25/08/02 00:28:05 INFO SecTokenSelector: Looking for a token with service fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212
25/08/02 00:28:05 INFO Client: Setting up the launch environment for our AM container
25/08/02 00:28:05 INFO Client: Client add yarn_cluster_name(vyeodel01) to env
25/08/02 00:28:05 INFO Client: Preparing resources for our AM container
25/08/02 00:28:05 INFO Client: Source and destination file systems are the same. Not copying hdfs://harunava/dp/query_editor/spark/spark_3.0_archives/spark-3.0-1.0.1.950_20250708.zip
25/08/02 00:28:05 INFO ConfiguredFailoverProxyProvider:  Log in ConfiguredFailoverProxyProvider Initialized proxy lists: 
 host: harunava
 consul enabled: true
 Consul service name:nnproxy.service
 Consul Dcs:maliva,useast1b
 ProxyThresholdNums:3
 AlertNumsDecreaseRate:0.8
 refreshIntervalMS:300000
25/08/02 00:28:05 INFO ConfiguredFailoverProxyProvider: conf addressesOfNns: 
[/fdbd:dc61:10:201:0:0:0:19:65212, /fdbd:dc61:10:201:0:0:0:39:65212, /fdbd:dc61:10:201:0:0:0:21:65212, /fdbd:dc61:10:219:0:0:0:166:65212, /fdbd:dc61:10:219:0:0:0:164:65212, /fdbd:dc61:9:179:0:0:0:170:65212, /fdbd:dc61:9:53:0:0:0:45:65212, /fdbd:dc61:9:459:0:0:0:146:65212, /fdbd:dc61:9:453:0:0:0:29:65212, /fdbd:dc61:9:467:0:0:0:159:65212, /fdbd:dccd:cde2:1701:c836:4c84:c116:c91c:65212, /fdbd:dc61:9:563:0:0:0:165:65212, /fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba:65212, /fdbd:dccd:cde2:1701:3df0:ff22:de79:224c:65212, /fdbd:dccd:cde2:1701:3c45:65a5:78a:2293:65212, /fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0:65212, /fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947:65212, /fdbd:dccd:cde2:1701:bcca:cde6:7710:2352:65212, /fdbd:dccd:cde2:1701:d6a:6850:7006:5e24:65212, /fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4:65212, /fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91:65212, /fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef:65212, /fdbd:dccd:cde2:1701:984e:6ad1:904a:690a:65212, /fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2:65212, /fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89:65212, /fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d:65212, /fdbd:dccd:cde2:1701:127f:6414:db51:1acf:65212, /fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8:65212, /fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a:65212, /fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b:65212, /fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271:65212, /fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212, /fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3:65212, /fdbd:dccd:cde2:1701:a009:146:e77c:4166:65212, /fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd:65212, /fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5:65212, /fdbd:dccd:cde2:1701:837b:87d:ae6:39b9:65212, /fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3:65212, /fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f:65212, /fdbd:dccd:cde2:1701:4807:699e:2823:701c:65212, /fdbd:dc61:c:235:0:0:0:139:65212, /fdbd:dc61:a:185:0:0:0:47:65212, /fdbd:dc61:c:235:0:0:0:142:65212, /fdbd:dc61:a:237:0:0:0:31:65212, /fdbd:dc61:a:237:0:0:0:30:65212, /fdbd:dc61:7:266:0:0:0:92:65212, /fdbd:dccd:cde2:2121:626d:508a:3f92:1ab6:65212, /fdbd:dc61:7:266:0:0:0:85:65212, /fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e:65212, /fdbd:dc61:7:272:0:0:0:225:65212, /fdbd:dc61:7:272:0:0:0:208:65212, /fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705:65212, /fdbd:dc61:7:292:0:0:0:209:65212, /fdbd:dccd:cde2:1701:20c8:6f27:be27:bef:65212, /fdbd:dc61:7:278:0:0:0:66:65212, /fdbd:dc61:7:292:0:0:0:207:65212, /fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070:65212, /fdbd:dc61:7:290:0:0:0:105:65212, /fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4:65212, /fdbd:dc61:7:290:0:0:0:85:65212, /fdbd:dc61:101:168:0:0:0:92:65212, /fdbd:dc61:7:294:0:0:0:84:65212, /fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a:65212, /fdbd:dc61:7:294:0:0:0:82:65212, /fdbd:dc61:101:214:0:0:0:221:65212, /fdbd:dc61:7:292:0:0:0:224:65212, /fdbd:dc61:101:214:0:0:0:218:65212, /fdbd:dc61:7:292:0:0:0:213:65212, /fdbd:dc61:101:214:0:0:0:203:65212, /fdbd:dccd:cde2:2121:c953:e08c:a87e:a2a7:65212, /fdbd:dccd:cde2:2121:60c3:4e47:aeb4:7364:65212, /fdbd:dc61:101:214:0:0:0:198:65212, /fdbd:dc61:101:168:0:0:0:76:65212, /fdbd:dc61:101:214:0:0:0:207:65212, /fdbd:dc61:7:282:0:0:0:91:65212, /fdbd:dc61:101:214:0:0:0:215:65212, /fdbd:dc61:7:280:0:0:0:237:65212, /fdbd:dc61:101:168:0:0:0:83:65212, /fdbd:dc61:7:280:0:0:0:224:65212, /fdbd:dc61:101:168:0:0:0:75:65212, /fdbd:dc61:101:109:0:0:0:211:65212, /fdbd:dc61:7:288:0:0:0:217:65212, /fdbd:dc61:101:129:0:0:0:168:65212, /fdbd:dc61:7:288:0:0:0:213:65212, /fdbd:dc61:5:22:0:0:0:196:65212, /fdbd:dc61:7:288:0:0:0:212:65212, /fdbd:dc61:101:134:0:0:0:211:65212, /fdbd:dc61:7:288:0:0:0:208:65212, /fdbd:dc61:7:290:0:0:0:75:65212, /fdbd:dc61:7:290:0:0:0:73:65212, /fdbd:dc61:7:288:0:0:0:232:65212, /fdbd:dc61:101:216:0:0:0:92:65212, /fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377:65212, /fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba:65212, /fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978:65212, /fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5:65212, /fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe:65212, /fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2:65212, /fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d:65212, /fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b:65212, /fdbd:dc61:b:487:0:0:0:134:65212, /fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1:65212, /fdbd:dc61:a:14:0:0:0:107:65212, /fdbd:dc61:c:423:0:0:0:153:65212, /fdbd:dc61:a:15:0:0:0:132:65212, /fdbd:dc61:a:318:0:0:0:91:65212, /fdbd:dc61:a:16:0:0:0:197:65212, /fdbd:dc61:10:195:0:0:0:143:65212, /fdbd:dc61:a:468:0:0:0:235:65212, /fdbd:dc61:10:197:0:0:0:14:65212, /fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3:65212, /fdbd:dc61:10:195:0:0:0:155:65212, /fdbd:dccd:cde2:2121:5813:a26a:fe9a:c90d:65212, /fdbd:dc61:10:199:0:0:0:138:65212, /fdbd:dccd:cde2:2121:caf9:e3a1:18a0:4568:65212, /fdbd:dc61:10:197:0:0:0:53:65212, /fdbd:dccd:cde2:2121:c421:22ef:8950:3e:65212, /fdbd:dc61:10:201:0:0:0:17:65212, /fdbd:dc61:10:199:0:0:0:156:65212]
conf addressesOfNns nums:119
25/08/02 00:28:05 INFO ConfiguredFailoverProxyProvider: nnproxyConsulAddresses :[[fdbd:dc61:101:109::211]:65212 {}, [fdbd:dc61:101:129::168]:65212 {}, [fdbd:dc61:101:134::211]:65212 {}, [fdbd:dc61:101:168::75]:65212 {}, [fdbd:dc61:101:168::76]:65212 {}, [fdbd:dc61:101:168::83]:65212 {}, [fdbd:dc61:101:168::92]:65212 {}, [fdbd:dc61:101:214::198]:65212 {}, [fdbd:dc61:101:214::203]:65212 {}, [fdbd:dc61:101:214::207]:65212 {}, [fdbd:dc61:101:214::215]:65212 {}, [fdbd:dc61:101:214::218]:65212 {}, [fdbd:dc61:101:214::221]:65212 {}, [fdbd:dc61:101:216::92]:65212 {}, [fdbd:dc61:10:195::143]:65212 {}, [fdbd:dc61:10:195::155]:65212 {}, [fdbd:dc61:10:197::14]:65212 {}, [fdbd:dc61:10:197::53]:65212 {}, [fdbd:dc61:10:199::138]:65212 {}, [fdbd:dc61:10:199::156]:65212 {}, [fdbd:dc61:10:201::17]:65212 {}, [fdbd:dc61:10:201::19]:65212 {}, [fdbd:dc61:10:201::21]:65212 {}, [fdbd:dc61:10:201::39]:65212 {}, [fdbd:dc61:10:219::164]:65212 {}, [fdbd:dc61:10:219::166]:65212 {}, [fdbd:dc61:5:22::196]:65212 {}, [fdbd:dc61:7:266::85]:65212 {}, [fdbd:dc61:7:266::92]:65212 {}, [fdbd:dc61:7:272::208]:65212 {}, [fdbd:dc61:7:272::225]:65212 {}, [fdbd:dc61:7:278::66]:65212 {}, [fdbd:dc61:7:280::224]:65212 {}, [fdbd:dc61:7:280::237]:65212 {}, [fdbd:dc61:7:282::91]:65212 {}, [fdbd:dc61:7:288::208]:65212 {}, [fdbd:dc61:7:288::212]:65212 {}, [fdbd:dc61:7:288::213]:65212 {}, [fdbd:dc61:7:288::217]:65212 {}, [fdbd:dc61:7:288::232]:65212 {}, [fdbd:dc61:7:290::105]:65212 {}, [fdbd:dc61:7:290::73]:65212 {}, [fdbd:dc61:7:290::75]:65212 {}, [fdbd:dc61:7:290::85]:65212 {}, [fdbd:dc61:7:292::207]:65212 {}, [fdbd:dc61:7:292::213]:65212 {}, [fdbd:dc61:7:292::224]:65212 {}, [fdbd:dc61:7:294::82]:65212 {}, [fdbd:dc61:7:294::84]:65212 {}, [fdbd:dc61:9:179::170]:65212 {}, [fdbd:dc61:9:453::29]:65212 {}, [fdbd:dc61:9:459::146]:65212 {}, [fdbd:dc61:9:467::159]:65212 {}, [fdbd:dc61:9:53::45]:65212 {}, [fdbd:dc61:9:563::165]:65212 {}, [fdbd:dc61:a:14::107]:65212 {}, [fdbd:dc61:a:15::132]:65212 {}, [fdbd:dc61:a:16::197]:65212 {}, [fdbd:dc61:a:185::47]:65212 {}, [fdbd:dc61:a:237::30]:65212 {}, [fdbd:dc61:a:237::31]:65212 {}, [fdbd:dc61:a:318::91]:65212 {}, [fdbd:dc61:a:468::235]:65212 {}, [fdbd:dc61:b:487::134]:65212 {}, [fdbd:dc61:c:235::139]:65212 {}, [fdbd:dc61:c:235::142]:65212 {}, [fdbd:dc61:c:423::153]:65212 {}, [fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a]:65212 {}, [fdbd:dccd:cde2:1701:127f:6414:db51:1acf]:65212 {}, [fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba]:65212 {}, [fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705]:65212 {}, [fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e]:65212 {}, [fdbd:dccd:cde2:1701:20c8:6f27:be27:bef]:65212 {}, [fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b]:65212 {}, [fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0]:65212 {}, [fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a]:65212 {}, [fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5]:65212 {}, [fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f]:65212 {}, [fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4]:65212 {}, [fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271]:65212 {}, [fdbd:dccd:cde2:1701:3c45:65a5:78a:2293]:65212 {}, [fdbd:dccd:cde2:1701:3df0:ff22:de79:224c]:65212 {}, [fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91]:65212 {}, [fdbd:dccd:cde2:1701:4807:699e:2823:701c]:65212 {}, [fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b]:65212 {}, [fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4]:65212 {}, [fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d]:65212 {}, [fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377]:65212 {}, [fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978]:65212 {}, [fdbd:dccd:cde2:1701:837b:87d:ae6:39b9]:65212 {}, [fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3]:65212 {}, [fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89]:65212 {}, [fdbd:dccd:cde2:1701:984e:6ad1:904a:690a]:65212 {}, [fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2]:65212 {}, [fdbd:dccd:cde2:1701:a009:146:e77c:4166]:65212 {}, [fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947]:65212 {}, [fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef]:65212 {}, [fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d]:65212 {}, [fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe]:65212 {}, [fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd]:65212 {}, [fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1]:65212 {}, [fdbd:dccd:cde2:1701:bcca:cde6:7710:2352]:65212 {}, [fdbd:dccd:cde2:1701:c836:4c84:c116:c91c]:65212 {}, [fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3]:65212 {}, [fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5]:65212 {}, [fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070]:65212 {}, [fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2]:65212 {}, [fdbd:dccd:cde2:1701:d6a:6850:7006:5e24]:65212 {}, [fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3]:65212 {}, [fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2]:65212 {}, [fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8]:65212 {}, [fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba]:65212 {}]
 proxyConsulAddress in nnproxy.service.maliva : 
[/fdbd:dc61:101:109:0:0:0:211:65212, /fdbd:dc61:101:129:0:0:0:168:65212, /fdbd:dc61:101:134:0:0:0:211:65212, /fdbd:dc61:101:168:0:0:0:75:65212, /fdbd:dc61:101:168:0:0:0:76:65212, /fdbd:dc61:101:168:0:0:0:83:65212, /fdbd:dc61:101:168:0:0:0:92:65212, /fdbd:dc61:101:214:0:0:0:198:65212, /fdbd:dc61:101:214:0:0:0:203:65212, /fdbd:dc61:101:214:0:0:0:207:65212, /fdbd:dc61:101:214:0:0:0:215:65212, /fdbd:dc61:101:214:0:0:0:218:65212, /fdbd:dc61:101:214:0:0:0:221:65212, /fdbd:dc61:101:216:0:0:0:92:65212, /fdbd:dc61:10:195:0:0:0:143:65212, /fdbd:dc61:10:195:0:0:0:155:65212, /fdbd:dc61:10:197:0:0:0:14:65212, /fdbd:dc61:10:197:0:0:0:53:65212, /fdbd:dc61:10:199:0:0:0:138:65212, /fdbd:dc61:10:199:0:0:0:156:65212, /fdbd:dc61:10:201:0:0:0:17:65212, /fdbd:dc61:10:201:0:0:0:19:65212, /fdbd:dc61:10:201:0:0:0:21:65212, /fdbd:dc61:10:201:0:0:0:39:65212, /fdbd:dc61:10:219:0:0:0:164:65212, /fdbd:dc61:10:219:0:0:0:166:65212, /fdbd:dc61:5:22:0:0:0:196:65212, /fdbd:dc61:7:266:0:0:0:85:65212, /fdbd:dc61:7:266:0:0:0:92:65212, /fdbd:dc61:7:272:0:0:0:208:65212, /fdbd:dc61:7:272:0:0:0:225:65212, /fdbd:dc61:7:278:0:0:0:66:65212, /fdbd:dc61:7:280:0:0:0:224:65212, /fdbd:dc61:7:280:0:0:0:237:65212, /fdbd:dc61:7:282:0:0:0:91:65212, /fdbd:dc61:7:288:0:0:0:208:65212, /fdbd:dc61:7:288:0:0:0:212:65212, /fdbd:dc61:7:288:0:0:0:213:65212, /fdbd:dc61:7:288:0:0:0:217:65212, /fdbd:dc61:7:288:0:0:0:232:65212, /fdbd:dc61:7:290:0:0:0:105:65212, /fdbd:dc61:7:290:0:0:0:73:65212, /fdbd:dc61:7:290:0:0:0:75:65212, /fdbd:dc61:7:290:0:0:0:85:65212, /fdbd:dc61:7:292:0:0:0:207:65212, /fdbd:dc61:7:292:0:0:0:213:65212, /fdbd:dc61:7:292:0:0:0:224:65212, /fdbd:dc61:7:294:0:0:0:82:65212, /fdbd:dc61:7:294:0:0:0:84:65212, /fdbd:dc61:9:179:0:0:0:170:65212, /fdbd:dc61:9:453:0:0:0:29:65212, /fdbd:dc61:9:459:0:0:0:146:65212, /fdbd:dc61:9:467:0:0:0:159:65212, /fdbd:dc61:9:53:0:0:0:45:65212, /fdbd:dc61:9:563:0:0:0:165:65212, /fdbd:dc61:a:14:0:0:0:107:65212, /fdbd:dc61:a:15:0:0:0:132:65212, /fdbd:dc61:a:16:0:0:0:197:65212, /fdbd:dc61:a:185:0:0:0:47:65212, /fdbd:dc61:a:237:0:0:0:30:65212, /fdbd:dc61:a:237:0:0:0:31:65212, /fdbd:dc61:a:318:0:0:0:91:65212, /fdbd:dc61:a:468:0:0:0:235:65212, /fdbd:dc61:b:487:0:0:0:134:65212, /fdbd:dc61:c:235:0:0:0:139:65212, /fdbd:dc61:c:235:0:0:0:142:65212, /fdbd:dc61:c:423:0:0:0:153:65212, /fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a:65212, /fdbd:dccd:cde2:1701:127f:6414:db51:1acf:65212, /fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba:65212, /fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705:65212, /fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e:65212, /fdbd:dccd:cde2:1701:20c8:6f27:be27:bef:65212, /fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b:65212, /fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0:65212, /fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a:65212, /fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5:65212, /fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f:65212, /fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4:65212, /fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271:65212, /fdbd:dccd:cde2:1701:3c45:65a5:78a:2293:65212, /fdbd:dccd:cde2:1701:3df0:ff22:de79:224c:65212, /fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91:65212, /fdbd:dccd:cde2:1701:4807:699e:2823:701c:65212, /fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b:65212, /fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4:65212, /fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d:65212, /fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377:65212, /fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978:65212, /fdbd:dccd:cde2:1701:837b:87d:ae6:39b9:65212, /fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3:65212, /fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89:65212, /fdbd:dccd:cde2:1701:984e:6ad1:904a:690a:65212, /fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2:65212, /fdbd:dccd:cde2:1701:a009:146:e77c:4166:65212, /fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947:65212, /fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef:65212, /fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d:65212, /fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe:65212, /fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd:65212, /fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1:65212, /fdbd:dccd:cde2:1701:bcca:cde6:7710:2352:65212, /fdbd:dccd:cde2:1701:c836:4c84:c116:c91c:65212, /fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3:65212, /fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5:65212, /fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070:65212, /fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212, /fdbd:dccd:cde2:1701:d6a:6850:7006:5e24:65212, /fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3:65212, /fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2:65212, /fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8:65212, /fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba:65212]
 proxyConsulAddress nums:112
25/08/02 00:28:05 INFO ConfiguredFailoverProxyProvider: nnproxyConsulAddresses :[]
 proxyConsulAddress in nnproxy.service.useast1b : 
[]
 proxyConsulAddress nums:0
25/08/02 00:28:05 INFO DFSClient: Using switch reads; ; threshold=30ms; window length=16; change block reader ratio=0.5; read in same dc weight=4; increase read size min speed up=5; default block reader minimum read bytes=1MB; maximum read bytes=100MB; minimum read bytes=2MB
25/08/02 00:28:05 INFO Client: Init IPC Client (2064967644) connection to /fdbd:dc61:7:272:0:0:0:225:65212 from quedi.fakhrusy, trySasl=true, tryCustomSasl=false
25/08/02 00:28:05 INFO SecTokenSelector: Looking for a token with service fdbd:dc61:7:272:0:0:0:225:65212
25/08/02 00:28:05 WARN ClientDistributedCacheManager: Failed to get / FileStatus for org.apache.hadoop.security.AccessControlException: GDPR permission denied. ensure user/psm has access right. Please click url to Apply Permission for USER: https://acp-maliva.tiktok-row.net/workflow/apply?resource_key=hdfs://directory_/&action=default_read,default_write&object=employee:quedi.fakhrusy (you may choose psm on the web page). More details see https://cloud.bytedance.net/docs/hdfs/docs/64352557d09433021c36170d/65f0160cf4e5e6030932a430?x-resource-account=public, user=quedi.fakhrusy, psm=data.toko.de, inode=/
	at com.bytedance.hadoop.hdfs.server.proxy.ProxyClientProtocolHandlerNBPB.responseWithCheckPermissionException(ProxyClientProtocolHandlerNBPB.java:374)
	at com.bytedance.hadoop.hdfs.server.proxy.ProxyClientProtocolHandlerNBPB.responseWithCheckPermissionException(ProxyClientProtocolHandlerNBPB.java:266)
	at com.bytedance.hadoop.hdfs.server.proxy.ProxyClientProtocolHandlerNBPB.getFileInfo(ProxyClientProtocolHandlerNBPB.java:2117)
	at sun.reflect.GeneratedMethodAccessor27.invoke(Unknown Source)
	at sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)
	at java.lang.reflect.Method.invoke(Method.java:498)
	at com.bytedance.hadoop.hdfs.server.proxy.BaseRpcInvocationProxy.invokeMethod(BaseRpcInvocationProxy.java:87)
	at com.bytedance.hadoop.hdfs.server.proxy.RpcInvocationProxyNB.invoke(RpcInvocationProxyNB.java:106)
	at com.sun.proxy.$Proxy23.getFileInfo(Unknown Source)
	at org.apache.hadoop.hdfs.protocol.proto.ClientNamenodeProtocolProtos$ClientNamenodeProtocol$1.getFileInfo(ClientNamenodeProtocolProtos.java)
	at org.apache.hadoop.hdfs.protocol.proto.ClientNamenodeProtocolProtos$ClientNamenodeProtocol.callMethod(ClientNamenodeProtocolProtos.java)
	at org.apache.hadoop.ipc.ProtobufRpcEngine$Server$ProtoBufRpcInvoker.call(ProtobufRpcEngine.java:774)
	at org.apache.hadoop.ipc.RPC$Server.call(RPC.java:1110)
	at org.apache.hadoop.ipc.Server$Handler$1.run(Server.java:2345)
	at org.apache.hadoop.ipc.Server$Handler$1.run(Server.java:2341)
	at java.security.AccessController.doPrivileged(Native Method)
	at javax.security.auth.Subject.doAs(Subject.java:422)
	at org.apache.hadoop.security.UserGroupInformation.doAs(UserGroupInformation.java:1715)
	at org.apache.hadoop.ipc.Server$Handler.run(Server.java:2341)

25/08/02 00:28:05 INFO ClientDistributedCacheManager: Set resource hdfs://harunava/dp/query_editor/spark/spark_3.0_archives/spark-3.0-1.0.1.950_20250708.zip as PRIVATE
25/08/02 00:28:05 INFO Client: Uploading resource file:/opt/tiger/tqs_deploy/data/20250802/00/dp-547a6dbb88-5f744794f5-dgrxq/754789436_h9f3dDgx5Qw3DgPX_resource/opt/tiger/toko/compile_path/spark-rdbms-to-hive-0.0.1.jar -> hdfs://harunava/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/spark-rdbms-to-hive-0.0.1.jar
25/08/02 00:28:05 INFO FastFailoverStrategy: FastFailOverStrategy Configuration, slowAckThresholdMs:5000, ackSamplingWindow:16, ackSamplingSLowThreshold:10, maxFailOverTimes:5, blockBytesThreshold:52428800, use throughput instead of slow ack number false
25/08/02 00:28:05 INFO DFSClient: Using FastFailOverStrategy in DFSOutStream, FastFailOverStrategy is enabled
25/08/02 00:28:05 INFO DFSClient: check parameters before write block, StorageType:0 src:/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/spark-rdbms-to-hive-0.0.1.jar fileId:467059754072 ResidentTimeSet:true residentTimeSec:0 netPriority:0 ioPriority:null blockCopy:BP-1014801734-10.110.141.231-1545987732966:blk_462143231856_461191880997
25/08/02 00:28:06 INFO Client: Uploading resource file:/opt/tiger/tqs_deploy/data/20250802/00/dp-547a6dbb88-5f744794f5-dgrxq/754789436_h9f3dDgx5Qw3DgPX_resource/opt/tiger/toko/compile_path/spark-rdbms-to-hive-0.0.1.jar -> hdfs://harunava/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/spark-rdbms-to-hive-0.0.1.jar done, took 1518.445535 ms
25/08/02 00:28:06 INFO ConfiguredFailoverProxyProvider:  Log in ConfiguredFailoverProxyProvider Initialized proxy lists: 
 host: harunava
 consul enabled: true
 Consul service name:nnproxy.service
 Consul Dcs:maliva,useast1b
 ProxyThresholdNums:3
 AlertNumsDecreaseRate:0.8
 refreshIntervalMS:300000
25/08/02 00:28:06 INFO ConfiguredFailoverProxyProvider: conf addressesOfNns: 
[/fdbd:dc61:10:201:0:0:0:19:65212, /fdbd:dc61:10:201:0:0:0:39:65212, /fdbd:dc61:10:201:0:0:0:21:65212, /fdbd:dc61:10:219:0:0:0:166:65212, /fdbd:dc61:10:219:0:0:0:164:65212, /fdbd:dc61:9:179:0:0:0:170:65212, /fdbd:dc61:9:53:0:0:0:45:65212, /fdbd:dc61:9:459:0:0:0:146:65212, /fdbd:dc61:9:453:0:0:0:29:65212, /fdbd:dc61:9:467:0:0:0:159:65212, /fdbd:dccd:cde2:1701:c836:4c84:c116:c91c:65212, /fdbd:dc61:9:563:0:0:0:165:65212, /fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba:65212, /fdbd:dccd:cde2:1701:3df0:ff22:de79:224c:65212, /fdbd:dccd:cde2:1701:3c45:65a5:78a:2293:65212, /fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0:65212, /fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947:65212, /fdbd:dccd:cde2:1701:bcca:cde6:7710:2352:65212, /fdbd:dccd:cde2:1701:d6a:6850:7006:5e24:65212, /fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4:65212, /fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91:65212, /fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef:65212, /fdbd:dccd:cde2:1701:984e:6ad1:904a:690a:65212, /fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2:65212, /fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89:65212, /fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d:65212, /fdbd:dccd:cde2:1701:127f:6414:db51:1acf:65212, /fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8:65212, /fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a:65212, /fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b:65212, /fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271:65212, /fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212, /fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3:65212, /fdbd:dccd:cde2:1701:a009:146:e77c:4166:65212, /fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd:65212, /fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5:65212, /fdbd:dccd:cde2:1701:837b:87d:ae6:39b9:65212, /fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3:65212, /fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f:65212, /fdbd:dccd:cde2:1701:4807:699e:2823:701c:65212, /fdbd:dc61:c:235:0:0:0:139:65212, /fdbd:dc61:a:185:0:0:0:47:65212, /fdbd:dc61:c:235:0:0:0:142:65212, /fdbd:dc61:a:237:0:0:0:31:65212, /fdbd:dc61:a:237:0:0:0:30:65212, /fdbd:dc61:7:266:0:0:0:92:65212, /fdbd:dccd:cde2:2121:626d:508a:3f92:1ab6:65212, /fdbd:dc61:7:266:0:0:0:85:65212, /fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e:65212, /fdbd:dc61:7:272:0:0:0:225:65212, /fdbd:dc61:7:272:0:0:0:208:65212, /fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705:65212, /fdbd:dc61:7:292:0:0:0:209:65212, /fdbd:dccd:cde2:1701:20c8:6f27:be27:bef:65212, /fdbd:dc61:7:278:0:0:0:66:65212, /fdbd:dc61:7:292:0:0:0:207:65212, /fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070:65212, /fdbd:dc61:7:290:0:0:0:105:65212, /fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4:65212, /fdbd:dc61:7:290:0:0:0:85:65212, /fdbd:dc61:101:168:0:0:0:92:65212, /fdbd:dc61:7:294:0:0:0:84:65212, /fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a:65212, /fdbd:dc61:7:294:0:0:0:82:65212, /fdbd:dc61:101:214:0:0:0:221:65212, /fdbd:dc61:7:292:0:0:0:224:65212, /fdbd:dc61:101:214:0:0:0:218:65212, /fdbd:dc61:7:292:0:0:0:213:65212, /fdbd:dc61:101:214:0:0:0:203:65212, /fdbd:dccd:cde2:2121:c953:e08c:a87e:a2a7:65212, /fdbd:dccd:cde2:2121:60c3:4e47:aeb4:7364:65212, /fdbd:dc61:101:214:0:0:0:198:65212, /fdbd:dc61:101:168:0:0:0:76:65212, /fdbd:dc61:101:214:0:0:0:207:65212, /fdbd:dc61:7:282:0:0:0:91:65212, /fdbd:dc61:101:214:0:0:0:215:65212, /fdbd:dc61:7:280:0:0:0:237:65212, /fdbd:dc61:101:168:0:0:0:83:65212, /fdbd:dc61:7:280:0:0:0:224:65212, /fdbd:dc61:101:168:0:0:0:75:65212, /fdbd:dc61:101:109:0:0:0:211:65212, /fdbd:dc61:7:288:0:0:0:217:65212, /fdbd:dc61:101:129:0:0:0:168:65212, /fdbd:dc61:7:288:0:0:0:213:65212, /fdbd:dc61:5:22:0:0:0:196:65212, /fdbd:dc61:7:288:0:0:0:212:65212, /fdbd:dc61:101:134:0:0:0:211:65212, /fdbd:dc61:7:288:0:0:0:208:65212, /fdbd:dc61:7:290:0:0:0:75:65212, /fdbd:dc61:7:290:0:0:0:73:65212, /fdbd:dc61:7:288:0:0:0:232:65212, /fdbd:dc61:101:216:0:0:0:92:65212, /fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377:65212, /fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba:65212, /fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978:65212, /fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5:65212, /fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe:65212, /fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2:65212, /fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d:65212, /fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b:65212, /fdbd:dc61:b:487:0:0:0:134:65212, /fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1:65212, /fdbd:dc61:a:14:0:0:0:107:65212, /fdbd:dc61:c:423:0:0:0:153:65212, /fdbd:dc61:a:15:0:0:0:132:65212, /fdbd:dc61:a:318:0:0:0:91:65212, /fdbd:dc61:a:16:0:0:0:197:65212, /fdbd:dc61:10:195:0:0:0:143:65212, /fdbd:dc61:a:468:0:0:0:235:65212, /fdbd:dc61:10:197:0:0:0:14:65212, /fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3:65212, /fdbd:dc61:10:195:0:0:0:155:65212, /fdbd:dccd:cde2:2121:5813:a26a:fe9a:c90d:65212, /fdbd:dc61:10:199:0:0:0:138:65212, /fdbd:dccd:cde2:2121:caf9:e3a1:18a0:4568:65212, /fdbd:dc61:10:197:0:0:0:53:65212, /fdbd:dccd:cde2:2121:c421:22ef:8950:3e:65212, /fdbd:dc61:10:201:0:0:0:17:65212, /fdbd:dc61:10:199:0:0:0:156:65212]
conf addressesOfNns nums:119
25/08/02 00:28:06 INFO ConfiguredFailoverProxyProvider: nnproxyConsulAddresses :[[fdbd:dc61:101:109::211]:65212 {}, [fdbd:dc61:101:129::168]:65212 {}, [fdbd:dc61:101:134::211]:65212 {}, [fdbd:dc61:101:168::75]:65212 {}, [fdbd:dc61:101:168::76]:65212 {}, [fdbd:dc61:101:168::83]:65212 {}, [fdbd:dc61:101:168::92]:65212 {}, [fdbd:dc61:101:214::198]:65212 {}, [fdbd:dc61:101:214::203]:65212 {}, [fdbd:dc61:101:214::207]:65212 {}, [fdbd:dc61:101:214::215]:65212 {}, [fdbd:dc61:101:214::218]:65212 {}, [fdbd:dc61:101:214::221]:65212 {}, [fdbd:dc61:101:216::92]:65212 {}, [fdbd:dc61:10:195::143]:65212 {}, [fdbd:dc61:10:195::155]:65212 {}, [fdbd:dc61:10:197::14]:65212 {}, [fdbd:dc61:10:197::53]:65212 {}, [fdbd:dc61:10:199::138]:65212 {}, [fdbd:dc61:10:199::156]:65212 {}, [fdbd:dc61:10:201::17]:65212 {}, [fdbd:dc61:10:201::19]:65212 {}, [fdbd:dc61:10:201::21]:65212 {}, [fdbd:dc61:10:201::39]:65212 {}, [fdbd:dc61:10:219::164]:65212 {}, [fdbd:dc61:10:219::166]:65212 {}, [fdbd:dc61:5:22::196]:65212 {}, [fdbd:dc61:7:266::85]:65212 {}, [fdbd:dc61:7:266::92]:65212 {}, [fdbd:dc61:7:272::208]:65212 {}, [fdbd:dc61:7:272::225]:65212 {}, [fdbd:dc61:7:278::66]:65212 {}, [fdbd:dc61:7:280::224]:65212 {}, [fdbd:dc61:7:280::237]:65212 {}, [fdbd:dc61:7:282::91]:65212 {}, [fdbd:dc61:7:288::208]:65212 {}, [fdbd:dc61:7:288::212]:65212 {}, [fdbd:dc61:7:288::213]:65212 {}, [fdbd:dc61:7:288::217]:65212 {}, [fdbd:dc61:7:288::232]:65212 {}, [fdbd:dc61:7:290::105]:65212 {}, [fdbd:dc61:7:290::73]:65212 {}, [fdbd:dc61:7:290::75]:65212 {}, [fdbd:dc61:7:290::85]:65212 {}, [fdbd:dc61:7:292::207]:65212 {}, [fdbd:dc61:7:292::213]:65212 {}, [fdbd:dc61:7:292::224]:65212 {}, [fdbd:dc61:7:294::82]:65212 {}, [fdbd:dc61:7:294::84]:65212 {}, [fdbd:dc61:9:179::170]:65212 {}, [fdbd:dc61:9:453::29]:65212 {}, [fdbd:dc61:9:459::146]:65212 {}, [fdbd:dc61:9:467::159]:65212 {}, [fdbd:dc61:9:53::45]:65212 {}, [fdbd:dc61:9:563::165]:65212 {}, [fdbd:dc61:a:14::107]:65212 {}, [fdbd:dc61:a:15::132]:65212 {}, [fdbd:dc61:a:16::197]:65212 {}, [fdbd:dc61:a:185::47]:65212 {}, [fdbd:dc61:a:237::30]:65212 {}, [fdbd:dc61:a:237::31]:65212 {}, [fdbd:dc61:a:318::91]:65212 {}, [fdbd:dc61:a:468::235]:65212 {}, [fdbd:dc61:b:487::134]:65212 {}, [fdbd:dc61:c:235::139]:65212 {}, [fdbd:dc61:c:235::142]:65212 {}, [fdbd:dc61:c:423::153]:65212 {}, [fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a]:65212 {}, [fdbd:dccd:cde2:1701:127f:6414:db51:1acf]:65212 {}, [fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba]:65212 {}, [fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705]:65212 {}, [fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e]:65212 {}, [fdbd:dccd:cde2:1701:20c8:6f27:be27:bef]:65212 {}, [fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b]:65212 {}, [fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0]:65212 {}, [fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a]:65212 {}, [fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5]:65212 {}, [fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f]:65212 {}, [fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4]:65212 {}, [fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271]:65212 {}, [fdbd:dccd:cde2:1701:3c45:65a5:78a:2293]:65212 {}, [fdbd:dccd:cde2:1701:3df0:ff22:de79:224c]:65212 {}, [fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91]:65212 {}, [fdbd:dccd:cde2:1701:4807:699e:2823:701c]:65212 {}, [fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b]:65212 {}, [fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4]:65212 {}, [fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d]:65212 {}, [fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377]:65212 {}, [fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978]:65212 {}, [fdbd:dccd:cde2:1701:837b:87d:ae6:39b9]:65212 {}, [fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3]:65212 {}, [fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89]:65212 {}, [fdbd:dccd:cde2:1701:984e:6ad1:904a:690a]:65212 {}, [fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2]:65212 {}, [fdbd:dccd:cde2:1701:a009:146:e77c:4166]:65212 {}, [fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947]:65212 {}, [fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef]:65212 {}, [fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d]:65212 {}, [fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe]:65212 {}, [fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd]:65212 {}, [fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1]:65212 {}, [fdbd:dccd:cde2:1701:bcca:cde6:7710:2352]:65212 {}, [fdbd:dccd:cde2:1701:c836:4c84:c116:c91c]:65212 {}, [fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3]:65212 {}, [fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5]:65212 {}, [fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070]:65212 {}, [fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2]:65212 {}, [fdbd:dccd:cde2:1701:d6a:6850:7006:5e24]:65212 {}, [fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3]:65212 {}, [fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2]:65212 {}, [fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8]:65212 {}, [fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba]:65212 {}]
 proxyConsulAddress in nnproxy.service.maliva : 
[/fdbd:dc61:101:109:0:0:0:211:65212, /fdbd:dc61:101:129:0:0:0:168:65212, /fdbd:dc61:101:134:0:0:0:211:65212, /fdbd:dc61:101:168:0:0:0:75:65212, /fdbd:dc61:101:168:0:0:0:76:65212, /fdbd:dc61:101:168:0:0:0:83:65212, /fdbd:dc61:101:168:0:0:0:92:65212, /fdbd:dc61:101:214:0:0:0:198:65212, /fdbd:dc61:101:214:0:0:0:203:65212, /fdbd:dc61:101:214:0:0:0:207:65212, /fdbd:dc61:101:214:0:0:0:215:65212, /fdbd:dc61:101:214:0:0:0:218:65212, /fdbd:dc61:101:214:0:0:0:221:65212, /fdbd:dc61:101:216:0:0:0:92:65212, /fdbd:dc61:10:195:0:0:0:143:65212, /fdbd:dc61:10:195:0:0:0:155:65212, /fdbd:dc61:10:197:0:0:0:14:65212, /fdbd:dc61:10:197:0:0:0:53:65212, /fdbd:dc61:10:199:0:0:0:138:65212, /fdbd:dc61:10:199:0:0:0:156:65212, /fdbd:dc61:10:201:0:0:0:17:65212, /fdbd:dc61:10:201:0:0:0:19:65212, /fdbd:dc61:10:201:0:0:0:21:65212, /fdbd:dc61:10:201:0:0:0:39:65212, /fdbd:dc61:10:219:0:0:0:164:65212, /fdbd:dc61:10:219:0:0:0:166:65212, /fdbd:dc61:5:22:0:0:0:196:65212, /fdbd:dc61:7:266:0:0:0:85:65212, /fdbd:dc61:7:266:0:0:0:92:65212, /fdbd:dc61:7:272:0:0:0:208:65212, /fdbd:dc61:7:272:0:0:0:225:65212, /fdbd:dc61:7:278:0:0:0:66:65212, /fdbd:dc61:7:280:0:0:0:224:65212, /fdbd:dc61:7:280:0:0:0:237:65212, /fdbd:dc61:7:282:0:0:0:91:65212, /fdbd:dc61:7:288:0:0:0:208:65212, /fdbd:dc61:7:288:0:0:0:212:65212, /fdbd:dc61:7:288:0:0:0:213:65212, /fdbd:dc61:7:288:0:0:0:217:65212, /fdbd:dc61:7:288:0:0:0:232:65212, /fdbd:dc61:7:290:0:0:0:105:65212, /fdbd:dc61:7:290:0:0:0:73:65212, /fdbd:dc61:7:290:0:0:0:75:65212, /fdbd:dc61:7:290:0:0:0:85:65212, /fdbd:dc61:7:292:0:0:0:207:65212, /fdbd:dc61:7:292:0:0:0:213:65212, /fdbd:dc61:7:292:0:0:0:224:65212, /fdbd:dc61:7:294:0:0:0:82:65212, /fdbd:dc61:7:294:0:0:0:84:65212, /fdbd:dc61:9:179:0:0:0:170:65212, /fdbd:dc61:9:453:0:0:0:29:65212, /fdbd:dc61:9:459:0:0:0:146:65212, /fdbd:dc61:9:467:0:0:0:159:65212, /fdbd:dc61:9:53:0:0:0:45:65212, /fdbd:dc61:9:563:0:0:0:165:65212, /fdbd:dc61:a:14:0:0:0:107:65212, /fdbd:dc61:a:15:0:0:0:132:65212, /fdbd:dc61:a:16:0:0:0:197:65212, /fdbd:dc61:a:185:0:0:0:47:65212, /fdbd:dc61:a:237:0:0:0:30:65212, /fdbd:dc61:a:237:0:0:0:31:65212, /fdbd:dc61:a:318:0:0:0:91:65212, /fdbd:dc61:a:468:0:0:0:235:65212, /fdbd:dc61:b:487:0:0:0:134:65212, /fdbd:dc61:c:235:0:0:0:139:65212, /fdbd:dc61:c:235:0:0:0:142:65212, /fdbd:dc61:c:423:0:0:0:153:65212, /fdbd:dccd:cde2:1701:1260:34dc:eabc:c54a:65212, /fdbd:dccd:cde2:1701:127f:6414:db51:1acf:65212, /fdbd:dccd:cde2:1701:15c0:3493:b2c6:ccba:65212, /fdbd:dccd:cde2:1701:1c7e:aac4:29e7:1705:65212, /fdbd:dccd:cde2:1701:1e57:573e:2bd4:394e:65212, /fdbd:dccd:cde2:1701:20c8:6f27:be27:bef:65212, /fdbd:dccd:cde2:1701:2187:947f:6ac:ea9b:65212, /fdbd:dccd:cde2:1701:2f0b:60bc:ac8e:1dc0:65212, /fdbd:dccd:cde2:1701:334d:e5f7:c93e:e93a:65212, /fdbd:dccd:cde2:1701:352c:4c29:d82d:fdd5:65212, /fdbd:dccd:cde2:1701:35f0:99a7:4839:3a4f:65212, /fdbd:dccd:cde2:1701:3a30:9a01:7367:5bb4:65212, /fdbd:dccd:cde2:1701:3b4c:fca5:c4e9:7271:65212, /fdbd:dccd:cde2:1701:3c45:65a5:78a:2293:65212, /fdbd:dccd:cde2:1701:3df0:ff22:de79:224c:65212, /fdbd:dccd:cde2:1701:3f99:aeec:4784:1c91:65212, /fdbd:dccd:cde2:1701:4807:699e:2823:701c:65212, /fdbd:dccd:cde2:1701:6195:f729:66e7:ec2b:65212, /fdbd:dccd:cde2:1701:63f8:c014:a633:cfb4:65212, /fdbd:dccd:cde2:1701:6c1d:8f4c:d2d0:c9d:65212, /fdbd:dccd:cde2:1701:6de5:e4aa:9610:9377:65212, /fdbd:dccd:cde2:1701:6f7a:5ac8:83ca:4978:65212, /fdbd:dccd:cde2:1701:837b:87d:ae6:39b9:65212, /fdbd:dccd:cde2:1701:91ca:289:bdee:7ab3:65212, /fdbd:dccd:cde2:1701:95d4:2ede:f4e0:1d89:65212, /fdbd:dccd:cde2:1701:984e:6ad1:904a:690a:65212, /fdbd:dccd:cde2:1701:996f:d381:b2b2:57d2:65212, /fdbd:dccd:cde2:1701:a009:146:e77c:4166:65212, /fdbd:dccd:cde2:1701:a0d:c4fa:adb5:947:65212, /fdbd:dccd:cde2:1701:a327:268d:3b90:c1ef:65212, /fdbd:dccd:cde2:1701:a71f:e721:60fc:f34d:65212, /fdbd:dccd:cde2:1701:b762:2382:6ebc:abbe:65212, /fdbd:dccd:cde2:1701:b7a5:1d22:4474:ccdd:65212, /fdbd:dccd:cde2:1701:b949:e70b:b8f7:c2a1:65212, /fdbd:dccd:cde2:1701:bcca:cde6:7710:2352:65212, /fdbd:dccd:cde2:1701:c836:4c84:c116:c91c:65212, /fdbd:dccd:cde2:1701:cd23:2a2c:3315:35c3:65212, /fdbd:dccd:cde2:1701:d241:fa84:48f9:f9e5:65212, /fdbd:dccd:cde2:1701:d28e:4f4a:3e3c:8070:65212, /fdbd:dccd:cde2:1701:d50b:d76a:16ff:e1f2:65212, /fdbd:dccd:cde2:1701:d6a:6850:7006:5e24:65212, /fdbd:dccd:cde2:1701:eaa0:3c15:412:aaf3:65212, /fdbd:dccd:cde2:1701:eb0e:daad:cd36:61e2:65212, /fdbd:dccd:cde2:1701:f242:5c9d:1099:29e8:65212, /fdbd:dccd:cde2:1701:f70b:74a8:d943:2dba:65212]
 proxyConsulAddress nums:112
25/08/02 00:28:06 INFO ConfiguredFailoverProxyProvider: nnproxyConsulAddresses :[]
 proxyConsulAddress in nnproxy.service.useast1b : 
[]
 proxyConsulAddress nums:0
25/08/02 00:28:06 INFO DFSClient: Using switch reads; ; threshold=30ms; window length=16; change block reader ratio=0.5; read in same dc weight=4; increase read size min speed up=5; default block reader minimum read bytes=1MB; maximum read bytes=100MB; minimum read bytes=2MB
25/08/02 00:28:06 INFO Client: Init IPC Client (2064967644) connection to /fdbd:dc61:10:199:0:0:0:156:65212 from quedi.fakhrusy, trySasl=true, tryCustomSasl=false
25/08/02 00:28:06 INFO SecTokenSelector: Looking for a token with service fdbd:dc61:10:199:0:0:0:156:65212
25/08/02 00:28:06 INFO ClientDistributedCacheManager: Set resource hdfs://harunava/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/spark-rdbms-to-hive-0.0.1.jar as PRIVATE
25/08/02 00:28:06 WARN Client: Same name resource file:///opt/tiger/tqs_deploy/data/20250802/00/dp-547a6dbb88-5f744794f5-dgrxq/754789436_h9f3dDgx5Qw3DgPX_resource/opt/tiger/toko/compile_path/spark-rdbms-to-hive-0.0.1.jar added multiple times to distributed cache
25/08/02 00:28:06 INFO Client: Uploading resource file:/tmp/spark-16f4eb14-9dc5-41fe-ae84-5fe1db610ef1/spark-gec.ini -> hdfs://harunava/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/spark-gec.ini
25/08/02 00:28:06 INFO FastFailoverStrategy: FastFailOverStrategy Configuration, slowAckThresholdMs:5000, ackSamplingWindow:16, ackSamplingSLowThreshold:10, maxFailOverTimes:5, blockBytesThreshold:52428800, use throughput instead of slow ack number false
25/08/02 00:28:06 INFO DFSClient: Using FastFailOverStrategy in DFSOutStream, FastFailOverStrategy is enabled
25/08/02 00:28:06 INFO DFSClient: check parameters before write block, StorageType:0 src:/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/spark-gec.ini fileId:467059759172 ResidentTimeSet:true residentTimeSec:0 netPriority:0 ioPriority:null blockCopy:BP-1014801734-10.110.141.231-1545987732966:blk_462143236594_461191885736
25/08/02 00:28:07 INFO Client: Uploading resource file:/tmp/spark-16f4eb14-9dc5-41fe-ae84-5fe1db610ef1/spark-gec.ini -> hdfs://harunava/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/spark-gec.ini done, took 1093.804825 ms
25/08/02 00:28:07 INFO ClientDistributedCacheManager: Set resource hdfs://harunava/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/spark-gec.ini as PRIVATE
25/08/02 00:28:08 INFO Client: Uploading resource file:/tmp/spark-24f65f06-2172-4695-84bf-6b6ec787c42b/__spark_conf__2473676509168042280.zip -> hdfs://harunava/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/__spark_conf__.zip
25/08/02 00:28:08 INFO FastFailoverStrategy: FastFailOverStrategy Configuration, slowAckThresholdMs:5000, ackSamplingWindow:16, ackSamplingSLowThreshold:10, maxFailOverTimes:5, blockBytesThreshold:52428800, use throughput instead of slow ack number false
25/08/02 00:28:08 INFO DFSClient: Using FastFailOverStrategy in DFSOutStream, FastFailOverStrategy is enabled
25/08/02 00:28:08 INFO DFSClient: check parameters before write block, StorageType:0 src:/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/__spark_conf__.zip fileId:467059765972 ResidentTimeSet:true residentTimeSec:0 netPriority:0 ioPriority:null blockCopy:BP-1014801734-10.110.141.231-1545987732966:blk_462143243228_461191892374
25/08/02 00:28:08 INFO Client: Uploading resource file:/tmp/spark-24f65f06-2172-4695-84bf-6b6ec787c42b/__spark_conf__2473676509168042280.zip -> hdfs://harunava/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/__spark_conf__.zip done, took 557.048806 ms
25/08/02 00:28:08 INFO ClientDistributedCacheManager: Set resource hdfs://harunava/spark_maliva/stage/quedi.fakhrusy/.sparkStaging/application_1753835792995_4652660/__spark_conf__.zip as PRIVATE
25/08/02 00:28:08 WARN Client: spark.yarn.am.extraJavaOptions will not take effect in cluster mode
25/08/02 00:28:08 INFO SecurityManager: Changing view acls to: root,quedi.fakhrusy
25/08/02 00:28:08 INFO SecurityManager: Changing modify acls to: root,quedi.fakhrusy
25/08/02 00:28:08 INFO SecurityManager: Changing view acls groups to: 
25/08/02 00:28:08 INFO SecurityManager: Changing modify acls groups to: 
25/08/02 00:28:08 INFO SecurityManager: SecurityManager: authentication enabled; ui acls disabled; users  with view permissions: Set(root, quedi.fakhrusy); groups with view permissions: Set(); users  with modify permissions: Set(root, quedi.fakhrusy); groups with modify permissions: Set()
25/08/02 00:28:08 INFO Client: Submitting application application_1753835792995_4652660 to ResourceManager
25/08/02 00:28:08 INFO YarnClientImpl: Wrote application metadata file app.metadata
25/08/02 00:28:09 INFO YarnClientImpl: Submitted application application_1753835792995_4652660
25/08/02 00:28:09 INFO YarnClientImpl: Application Tracking URL: https://vyodel01-megarm.tiktok-row.net/proxy/application_1753835792995_4652660/
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.app.data.bytes{way=input}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.app.data.bytes{way=output}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.app.shuffle.output.data.bytes
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.app.task.completed
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.app.task.failed
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.batch.brain.success
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.core.spark.submit.version{spark_version=1.0.1.950|dorado_id=dorado_105676735|dorado_priority_code=D3|task_type=spark}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.tqs.submit.parserule{type=success|class=TccFeatureRuleProvider}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.tqs.submit.client{type=submitApplication|ip=10.193.132.21}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.tqs.submit.client{type=submitApplication|ip=10.193.132.21}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.tqs.submit.inftcc{type=TccFeatureRuleProvider|status=parse}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.tqs.submit.inftcc{type=TccFeatureRuleProvider|status=parse}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.tqs.submit.inftcc{type=TccFeatureRuleProvider|status=request}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.tqs.submit.inftcc{type=TccFeatureRuleProvider|status=request}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.tqs.submit.loadfile{type=copyFileToRemote}
25/08/02 00:28:09 WARN CustomReporter: fail to parse LAS.tqs.submit.loadfile{type=copyFileToRemote}
25/08/02 00:28:10 INFO Utils: Shutdown hook org.apache.spark.util.ShutdownHookManager$.<init>(ShutdownHookManager.scala:62) starts!
25/08/02 00:28:10 INFO ShutdownHookManager: Shutdown hook called
25/08/02 00:28:10 INFO ShutdownHookManager: Deleting directory /tmp/spark-16f4eb14-9dc5-41fe-ae84-5fe1db610ef1
25/08/02 00:28:10 INFO ShutdownHookManager: Deleting directory /tmp/spark-24f65f06-2172-4695-84bf-6b6ec787c42b
25/08/02 00:28:10 INFO Utils: Shutdown hook org.apache.spark.util.ShutdownHookManager$.<init>(ShutdownHookManager.scala:62) ends! Duration: 33
Sync launch log successfully
2025-08-02T00:28:18.921 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:28:23.930 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:28:28.940 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:28:33.949 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:28:38.958 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:28:43.981 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:28:48.990 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:28:53.999 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:28:59.007 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:04.015 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:09.021 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:14.091 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:19.105 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:24.113 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:29.122 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:34.131 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:39.140 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:44.151 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:49.163 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:54.173 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:29:59.181 INFO  ApplicationId: 754789436, State: 'RUNNING'
2025-08-02T00:30:04.190 INFO  ApplicationId: 754789436, State: 'FAILED'
Start sync ffs launch log from offset 1660, from url: https://tqs-i18n-priest-dl.bytedance.net/download/results/20250802/00/dp-547a6dbb88-5f744794f5-dgrxq/754789436_h9f3dDgx5Qw3DgPX.submit.log.

error diagnostics: {"exitCode":1,"errorMessage":"User class threw exception: org.postgresql.util.PSQLException: The connection attempt failed.\n\tat org.postgresql.core.v3.ConnectionFactoryImpl.openConnectionImpl(ConnectionFactoryImpl.java:358)\n\tat org.postgresql.core.ConnectionFactory.openConnection(ConnectionFactory.java:54)\n\tat org.postgresql.jdbc.PgConnection.<init>(PgConnection.java:273)\n\tat org.postgresql.Driver.makeConnection(Driver.java:446)\n\tat org.postgresql.Driver.connect(Driver.java:298)\n\tat org.apache.spark.sql.execution.datasources.jdbc.DriverWrapper.connect(DriverWrapper.scala:45)\n\tat org.apache.spark.sql.execution.datasources.jdbc.JdbcUtils$.$anonfun$createConnectionFactory$1(JdbcUtils.scala:70)\n\tat org.apache.spark.sql.execution.datasources.jdbc.JDBCRDD$.resolveTable(JDBCRDD.scala:56)\n\tat org.apache.spark.sql.execution.datasources.jdbc.JDBCRelation$.getSchema(JDBCRelation.scala:226)\n\tat org.apache.spark.sql.execution.datasources.jdbc.JdbcRelationProvider.createRelation(JdbcRelationProvider.scala:35)\n\tat org.apache.spark.sql.execution.datasources.DataSource.resolveRelation(DataSource.scala:342)\n\tat org.apache.spark.sql.DataFrameReader.loadV1Source(DataFrameReader.scala:279)\n\tat org.apache.spark.sql.DataFrameReader.$anonfun$load$2(DataFrameReader.scala:268)\n\tat scala.Option.getOrElse(Option.scala:189)\n\tat org.apache.spark.sql.DataFrameReader.load(DataFrameReader.scala:268)\n\tat org.apache.spark.sql.DataFrameReader.load(DataFrameReader.scala:203)\n\tat com.bytedance.spark.Main.main(Main.java:71)\n\tat sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)\n\tat sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)\n\tat sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)\n\tat java.lang.reflect.Method.invoke(Method.java:498)\n\tat org.apache.spark.deploy.yarn.ApplicationMaster$$anon$2.run(ApplicationMaster.scala:810)\nCaused by: java.io.EOFException\n\tat org.postgresql.core.PGStream.receiveChar(PGStream.java:469)\n\tat org.postgresql.core.v3.ConnectionFactoryImpl.enableSSL(ConnectionFactoryImpl.java:594)\n\tat org.postgresql.core.v3.ConnectionFactoryImpl.tryConnect(ConnectionFactoryImpl.java:195)\n\tat org.postgresql.core.v3.ConnectionFactoryImpl.openConnectionImpl(ConnectionFactoryImpl.java:262)\n\t... 21 more\n"}
      
Sync launch log successfully
Job stacktrace 
2025-08-02T00:30:04.419 INFO  =================================================================
2025-08-02T00:30:04.419 INFO  instance[1872091971] execute finished, result=1
kill 754789436 of instance 1872091971, response kill_job {
  job_id: "754789436"
}

2025-08-02T00:30:04.428 INFO  instance[1872091971] post-execute finished
2025-08-02T00:30:04.428 INFO  execute status: FAILED
2025-08-02T00:30:04.428 INFO  instance: 1872091971 will exit in code: 1
2025-08-02T00:30:04.428 INFO  Shutdown status:FAILED
2025-08-02T00:30:04.433 INFO  Start handling instance action: FINISH_FAILED for instance with id 1872091971
2025-08-02T00:30:04.433 INFO  Start to change instance status from RUNNING to FAILED.
2025-08-02T00:30:04.442 INFO  Starting to send instance 1872091971 to scheduler.
2025-08-02T00:30:04.444 INFO  Instance 1872091971 sent to scheduler.
2025-08-02T00:30:04.447 INFO  Shutdown status:FAILED
2025-08-02T00:30:04.452 INFO  Starting to check and retry instance 1872091971
2025-08-02T00:30:04.455 INFO  Instance 1872091971: max retry (3), current retry (3)
2025-08-02T00:30:04.455 INFO  Instance 1872091971 retry exhausted.
2025-08-02T00:30:14.983 INFO  Instance 1872091971: max retry (3), current retry (3)
2025-08-02T00:30:14.998 INFO  Instance 1872091971: max retry (3), current retry (3)
2025-08-02T00:30:15.028 INFO  Instance 1872091971: max retry (3), current retry (3)
2025-08-02T00:30:15.044 INFO  Instance 1872091971: max retry (3), current retry (3)
2025-08-02T00:30:15.087 INFO  Successfully send alert for alarmInst: 962852441, alarm key: 105676735-1872091971-2203682-4@0802003014989 by sender [mc]
2025-08-02T00:30:15.090 INFO  Alarm instance id [962852441] start re-enqueue with new checkTime [2025-08-02T01:00:14.989]
2025-08-02T00:30:15.092 INFO  Successfully send alert for alarmInst: 962852444, alarm key: 105676735-1872091971-1313373-4@0802003015009 by sender [mc]
2025-08-02T00:30:16.670 INFO  Instance 1872091971: current retry (3)
2025-08-02T00:30:16.859 INFO  Successfully send alert for alarmInst: 962852440, alarm key: 105676735-1872091971-1355693-4@0802003014974 by sender [mc]
2025-08-02T00:30:18.178 INFO  Successfully send alert for alarmInst: 962852439, alarm key: 105676735-1872091971-2092991-4@0802003014961 by sender [mc]
2025-08-02T00:30:18.181 INFO  Alarm instance id [962852439] start re-enqueue with new checkTime [2025-08-02T01:00:14.961]
2025-08-02T01:00:14.978 INFO  Instance 1872091971: max retry (3), current retry (3)
2025-08-02T01:00:15.008 INFO  Instance 1872091971: max retry (3), current retry (3)
2025-08-02T01:00:15.058 INFO  Successfully send alert for alarmInst: 962852439, alarm key: 105676735-1872091971-2092991-4@0802010014961 by sender [mc]
2025-08-02T01:00:15.061 INFO  Alarm instance id [962852439] start re-enqueue with new checkTime [2025-08-02T01:30:14.961]
2025-08-02T01:00:15.064 INFO  Successfully send alert for alarmInst: 962852441, alarm key: 105676735-1872091971-2203682-4@0802010014989 by sender [mc]
2025-08-02T01:30:14.981 INFO  Instance 1872091971: max retry (3), current retry (3)
2025-08-02T01:30:18.291 INFO  Successfully send alert for alarmInst: 962852439, alarm key: 105676735-1872091971-2092991-4@0802013014961 by sender [mc]
"""

    # 提取错误及前后5行上下文（示例用5行更简洁，默认是10行）
    errors_with_context = extract_errors_with_context(sample_spark_log, context_lines=10)

    # 打印结果
    print("提取的错误及上下文：")
    print(errors_with_context)
