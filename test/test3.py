import  re

log_list = """ERROR SparkTaskDriver$: Hoodie table not found in path Unable to find a hudi table for the user provided paths.
2025-08-07T05:31:59.258 INFO  25/08/07 05:31:49 INFO YarnConfiguration: Change cluster to byodel26 (by am_env:YARN_CLUSTER_NAME_FOR_AM_INTERNAL)
2025-08-07T05:32:09.352 INFO  tqs job 611116664 log url: https://tqs-my-etl-download.tiktok-row.net/download/logs/20250807/05/dp-3b90604db2-548f496b54-w7hq4/611116664_x9pHADMgAynBQUNl.submit.log
2025-08-07T05:32:09.352 INFO  The tqs execute id [etl_611116664-1754544491239].
2025-08-07T05:32:09.352 INFO  The tqs [611116664] query finished, the query log url is [https://tqs-my-etl-download.tiktok-row.net/download/results/20250807/05/dp-3b90604db2-548f496b54-w7hq4/611116664_x9pHADMgAynBQUNl.query.log], the log url is [https://tqs-my-etl-download.tiktok-row.net/download/results/20250807/05/dp-3b90604db2-548f496b54-w7hq4/611116664_x9pHADMgAynBQUNl.submit.log].
2025-08-07T05:32:09.352 INFO  The trackUrl is : ["https://byodel26-megarm.tiktok-row.net/proxy/application_1754375468997_1523535/"]
2025-08-07T05:32:09.353 ERROR The tqs [611116664] query failed
2025-08-07T05:32:09.353 ERROR The tqs [611116664] failed with exception : null.
com.bytedance.dorado.executor.instance.spi.datachannel.exception.DataChannelException: TQS 查询失败
	at com.bytedance.dorado.executor.instance.spi.datachannel.base.tqs.TQSExecutor.processIfJobError(TQSExecutor.java:347)
	at com.bytedance.dorado.executor.instance.spi.datachannel.base.tqs.TQSExecutor.realTimeGet(TQSExecutor.java:275)
	at com.bytedance.dorado.executor.instance.spi.processor.hive.HiveProcessor.pollingFromExternal(HiveProcessor.java:203)
	at com.bytedance.dorado.executor.instance.spi.processor.hive.HiveProcessor.polling(HiveProcessor.java:194)
	at com.bytedance.dorado.executor.instance.spi.processor.hive.HiveProcessor.execute(HiveProcessor.java:167)
	at com.bytedance.dorado.executor.instance.spi.processor.HqlJobAdapterProcessor.execute(HqlJobAdapterProcessor.java:70)
	at com.bytedance.dorado.worker.executor.WorkerExecutor.lambda$null$15(WorkerExecutor.java:143)
	at com.bytedance.dorado.common.tenant.TenantHolder.callWithTenant(TenantHolder.java:78)
	at com.bytedance.dorado.worker.executor.WorkerExecutor.lambda$getInternalProcessThread$16(WorkerExecutor.java:141)
	at java.util.concurrent.FutureTask.run(FutureTask.java:266)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1149)
	at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:624)
	at java.lang.Thread.run(Thread.java:748)
2025-08-07T05:32:09.353 INFO  =================================================================
2025-08-07T05:32:09.353 INFO  instance[746240585] execute finished, result=1
2025-08-07T05:32:09.353 INFO  instance[746240585] post-execute finished
2025-08-07T05:32:09.353 INFO  execute status: FAILED
2025-08-07T05:32:09.353 INFO  instance: 746240585 will exit in code: 1
2025-08-07T05:32:09.353 INFO  Shutdown status:FAILED
2025-08-07T05:32:09.373 INFO  Start handling instance action: FINISH_FAILED for instance with id 746240585
2025-08-07T05:32:09.373 INFO  Start to change instance status from RUNNING to FAILED_RETRY.
2025-08-07T05:32:09.430 INFO  Starting to send instance 746240585 to scheduler.
2025-08-07T05:32:09.433 INFO  Instance 746240585 sent to scheduler.
2025-08-07T05:32:09.434 INFO  Exit status:FAILED
	at com.bytedance.dataleap.global.common.enumeration.ErrorCodeMessage.getWorkflowException(ErrorCodeMessage.java:646)
	at com.bytedance.fission.v2.impl.workflow.step.task.debug.CheckDebugResultStep.parseDebugResultLog(CheckDebugResultStep.java:118)
	at com.bytedance.fission.v2.impl.workflow.step.task.debug.CheckDebugResultStep.doExecute(CheckDebugResultStep.java:66)
	at com.bytedance.fission.v2.impl.workflow.step.AbstractDoradoTaskStep.execute(AbstractDoradoTaskStep.java:109)
	at com.bytedance.dataleap.workflow.core.model.task.TaskBase.execute(TaskBase.java:32)
	at com.bytedance.dataleap.workflow.impl.engine.WorkflowEngineImpl.executeTask(WorkflowEngineImpl.java:1792)
	at com.bytedance.dataleap.workflow.impl.engine.WorkflowEngineImpl.preExecuteTask(WorkflowEngineImpl.java:1643)
	at com.bytedance.dataleap.workflow.impl.engine.TaskExecutor.handleOneTask(TaskExecutor.java:66)
	at com.bytedance.dataleap.workflow.impl.engine.TaskExecutor.run(TaskExecutor.java:230)
	at java.util.concurrent.Executors$RunnableAdapter.call(Executors.java:511)
	at java.util.concurrent.FutureTask.run(FutureTask.java:266)
	at java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1142)
	at java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:617)
	at java.lang.Thread.run(Thread.java:745)
"""


error_msg="""com.bytedance.dorado.executor.instance.spi.datachannel.exception.DataChannelException: TQS 查询失败"""

def extract_object_and_within(error_string, log_list):
    """
    从错误信息字符串中提取Object后面的值和within后面的值

    :param error_string: 包含错误信息的字符串
    :return: 包含提取结果的元组 (object_value, within_value)，若未找到则返回None
    """
    # 提取表名
    table_pattern = re.compile(r"Object '([^']+)' not found within")
    table_match = table_pattern.search(log_list)

    # 提取命名空间
    schema_pattern = re.compile(r"not found within '([^']+)'")
    schema_match = schema_pattern.search(log_list)
    table_guid = ''
    if table_match or schema_match:
        table_guid = f'{schema_match.group(1)}.{table_match.group(1)}'
    else:
        # 提取Object后面的值
        object_pattern = r"Object\s+'([^']+)'"
        object_match = re.search(object_pattern, error_string)

        # 提取within后面的值
        within_pattern = r"within\s+'([^']+)'"
        within_match = re.search(within_pattern, error_string)

        # 获取结果
        table_name = object_match.group(1) if object_match else None
        schema_name = within_match.group(1) if within_match else None
        table_guid = f'{schema_name}.{table_name}'

    if table_guid == 'None.None':  # Table not found 'ods_mysql_logistics_cost_simulation_period_cost_df_ttp2va_fordes'\"}"
        pattern = re.compile(r"Table not found '([^']+)'")
        match = pattern.search(log_list)
        if match:
            table_guid = match.group(1)
        else:
            pattern = re.compile(r"Table '([^']+)' not found")
            match = pattern.search(log_list)
            if match:
                table_guid = match.group(1)
            else:
                pattern = re.compile(r'^.*table not found.*$', re.IGNORECASE | re.MULTILINE)
                match=pattern.search(log_list)
                if match:
                    table_guid = match.group(0)

    return table_guid

pattern = re.compile(r"Sql \d+ ([\w.]+_\w+) table not found")
match = pattern.search(log_list)
if match:
    extracted_text = match.group(1)
    result = extracted_text
else:
    result = extract_object_and_within(error_msg, log_list)
lable = '表不存在'

print(result)