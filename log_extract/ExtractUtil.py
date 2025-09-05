import re

from constant import REQEST_HEADER
from utils.http_request_helper import va_get_ddl


def find_keyword_error_line(keyword_pattern,text):
    # 正则表达式模式，匹配包含指定关键字的整行
    pattern = re.compile(keyword_pattern, re.IGNORECASE)
    # 按行分割文本
    lines = text.split('\n')
    # 查找匹配的行
    for line in lines:
        if pattern.match(line):
            return line
    return None

def parse_fission_running_type(running_msg):
    result = ''
    label = ''
    for m in running_msg:
        if "Global ETL 任务需手动上线" in m:
            result =m
            label="Global ETL 任务需手动上线"
            return result, label
        elif "some predecessors is not ready" in m:
            result =m
            label="some predecessors is not ready"
            return result, label
        elif "There are some upstream tasks not found by Fission" in m:
            result =m
            label="There are some upstream tasks not found by Fission"
            return result, label
        elif "上游任务未上线" in m:
            result =m
            label="上游任务未上线"
            return result, label
        # elif "wait parentTask = 104380944 gets its latest instance"
        elif "can not find instance equal or later than" in m:
            result =m
            label="va 任务 delay"
            return result, label
        elif "gets its latest instance" in m:
            result =m
            label="wait parents task gets its latest instance"
            return result, label
        elif "Dorado 任务调试失败" in m:
            result =m
            label="Dorado 任务调试失败"
            return result, label
        elif "映射的目标机房父任务" in m:
            result =m
            label="目标机房父任务未上线"
            return result, label
        elif "Recover from system failure" in m:
            result =m
            label="Recover from system failure"
            return result, label
        elif "的读权限" in m:
            result =m
            label="缺少topic读权限"
            return result, label

    result = str(running_msg)
    label = "未知错误"
    return result,label






def parse_fission_error_type(error_msg,fission_meta,message):

    result = ''
    label = ''
    result, label = error_class(error_msg, error_msg, error_msg)
    if label !="未知错误":
        return result,label
    task_already_exist = re.compile(r"当前项目下已存在同名任务:(\w+)").search(error_msg)
    doris_config_missing = re.compile(r"missing doris psm config for cluster: (\w+)").search(error_msg)
    read_access_missing=re.compile(r"message\[([^\]]+)\]\s*(?:没有|无)\s*(RMQ|kafka)\s*(?:cluster\[([^\]]*)\],)?topic\[([^\]]+)\]\s*的(?:\s*\[(read)\]\s*权限|读权限)").search(error_msg)
    interface_access_missing = re.compile(r"接口权限校验失败,接口所需权限为: '.*?'(?: or '.*?')*").search(error_msg)
    project_access_missing = re.compile(r"message:当前用户没有\[(.+?)\]项目访问权限").search(error_msg)
    bad_response_400=re.compile(r"Retry limit exceeded: bad response, status: 400, body: \{\"code\":\"ERR_ASSERTION\",\"message\":\"could not found info for user: (.+?)\"\}").search(error_msg)
    batch_auth_failed=re.compile(r"batch auth failed, reason:授权失败/Failed to authorize: 未授权的操作/Unauthorized operation: (\w+)").search(error_msg)
    more_than_one_record = re.compile(r"more than one record found in table (\w+)\. SourceRegion: (\w+), TargetRegion: (\w+)").search(error_msg)
    hive_table_ddl_empty=re.compile(r"Hive table:[\w.]+ ddl in offline table is empty").search(error_msg)
    Invalid_Abase=re.compile(r"Invalid Abase \{Storage Region, Database\} pair : \{([^}]+)\}").search(error_msg)
    topic_not_found_in_rmq=re.compile(r"message未在RMQ集群\[([^\]]+)\]中找到Topic\[([^\]]+)\], 请先检查RMQ数据源是否存在").search(error_msg)
    upstream_task_not_found_fission=re.compile(r"There are some upstream tasks not found by Fission. These task names are \[([^\]]+)\]").search(error_msg)
    shadow_table_existed = re.compile(r"shadow table existed, not created by static diff: [\w.]+").search(error_msg)
    clickhouse_detail_error= re.compile(r'.*获取clickhouse表详情失败.*', re.IGNORECASE).search(error_msg)
    queue_not_submit_issue = re.compile(r'instance \[(\d+)\] didn\'t pass quota-check').search(error_msg)
    target_machine_table_not_exist=re.compile(r'(?:目标机房表|表)?([a-zA-Z0-9_.]+)不存在').search(error_msg)
    json_to_object_exception=re.compile(".*Cannot deserialize value of type.*", re.IGNORECASE).search(error_msg)
    p_task_not_online=re.compile(r'当前父任务:(\d+)映射的目标机房父任务(\d+)未上线').search(error_msg)
    same_dependence_task_not_found=re.compile(r'message=无法在目标机房找到同名\(([\w_]+)\)的上游依赖任务\]').search(error_msg)
    lock_template_task=re.compile(r'lack of template task (\d+)').search(error_msg)
    if task_already_exist:
        result = task_already_exist.group(0)
        label = "任务已存在"
    elif 'IDE操作失败' in error_msg:
        result, label="IDE操作失败","IDE操作失败"
    elif doris_config_missing:
        result = doris_config_missing.group(0)
        label = "doris config missing"
    elif read_access_missing:
        result = read_access_missing.group(0)
        label = "缺少读权限"
    elif interface_access_missing:
        result = interface_access_missing.group(0)
        label ="接口权限校验失败"
    elif project_access_missing:
        result = project_access_missing.group(0)
        label ="无项目访问权限"
    elif "NullPointerException" in error_msg:
        result = "NullPointerException"
        label  =  "NullPointerException"
    elif bad_response_400:
        result = bad_response_400.group(0)
        label="user 不存在"


    elif "Retry limit exceeded: java.net.SocketTimeoutException: Read timed out" in error_msg and fission_meta['type']=='hive->abase' :
        result = "Invalid_Abase error (hive->abase) "
        label="Invalid_Abase error"

    elif "手动更新Oceanus任务后将此步骤置成功" in error_msg:
        result = "手动更新Oceanus"
        label="手动更新Oceanus"
    elif "The global task already has a local task in the target region" in error_msg:
        result = "The global task already has a local task in the target region"
        label="The global task already has a local task in the target region"

    elif " you're lack of the auth to create table" in error_msg:
        result = " you're lack of the auth to create table"
        label="lock of auth to create table"
    elif batch_auth_failed:
        result = batch_auth_failed.group(0)
        label="batch auth failed"
    elif "当前用户无任何yarn队列" in error_msg:
        result="当前用户无任何yarn队列"
        label="用户无队列"
    elif "Notebook validation failed" in error_msg:
        result="Notebook validation failed"
        label="Notebook validation failed"
    elif "unsupported task params" in error_msg:
        result="unsupported task params"
        label="unsupported task params"
    elif more_than_one_record:
        result = more_than_one_record.group(0)
        label="more than one record in table"
    elif "doradoFolderDetailEntity is not found in the database" in error_msg:
        result ="dorado not found"
        label="dorado not found"
    elif "当前项目或其他项目下已存在同名流式任务(不区分大小写)" in error_msg:
        result="已存在同名流式任务"
        label="已存在同名流式任务"
    elif hive_table_ddl_empty:
        result = hive_table_ddl_empty.group(0)
        label="hive table ddl empty"
    elif Invalid_Abase:
        result = Invalid_Abase.group(0)
        label="Invalid_Abase error"

    elif "TQS 查询失败" in error_msg:
        result,label=error_class(error_msg,error_msg,error_msg)
    elif "you're lack of the auth to create table" in error_msg:
        result="you're lack of the auth to create table"
        label="lock of auth to create table"
    elif topic_not_found_in_rmq:
        result = topic_not_found_in_rmq.group(0)
        label="topic not found in RMQ"
    elif "查询zeus 任务状态为 failed" in error_msg:
        result="查询zeus failed"
        label="查询zeus failed"
    elif "解析sql异常" in error_msg:
        result="解析sql异常"
        label="解析sql异常"
    # elif "common.enumeration.ErrorCodeMessage.getWorkflowException" in error_msg:
    #     result = "common.enumeration.ErrorCodeMessage.getWorkflowException"
    #     label= "getWorkflowException"
    elif clickhouse_detail_error:
        result=find_keyword_error_line(r'.*获取clickhouse表详情失败.*',error_msg)
        label="获取clickhouse表详情失败"
    elif "batch auth failed" in error_msg:
        result="batch auth failed"
        label="batch auth failed"
    elif upstream_task_not_found_fission :
        result = upstream_task_not_found_fission.group(0)
        label="upstream task not found"
    elif shadow_table_existed:
        result = shadow_table_existed.group(0)
        label="shadow table existed"
    elif queue_not_submit_issue:
        result = find_keyword_error_line(r'instance (\d+) not pass yarn-queue-resource check', error_msg)
        label="instance not pass yarn-queue-resource check"
    elif "partition load result check fail" in error_msg:
        result="partition load result check failed"
        label="分区加载失败"
    elif target_machine_table_not_exist:
        result = target_machine_table_not_exist.group(0)
        label="目标机房表不存在"
    elif json_to_object_exception:
        result = json_to_object_exception.group(0)
        label="json to object exception"
    elif p_task_not_online:
        result = p_task_not_online.group(0)
        label="目标机房父任任务未上线"
    elif same_dependence_task_not_found:
        result = same_dependence_task_not_found.group(0)
        label="同名上游依赖任务找不到"
    elif "get task look back date range error, task may be closed" in error_msg:
        result="get task look back date range error, task may be closed"
        label="look back date range error"
    elif lock_template_task:
        result=lock_template_task.group(0)
        label="lock template task"

    elif "任务版本没有发生改变, 请检查上次上线报错信息及是否成功，下次重试步骤将重新上线" in error_msg:
        for mes in message:
            topic_not_found_in_msg_rmq = re.compile(
                r"message未在RMQ集群\[([^\]]+)\]中找到Topic\[([^\]]+)\], 请先检查RMQ数据源是否存在").search(mes)
            parent_not_online = re.compile(r'message=当前父任务:(\d+)映射的目标机房父任务(\d+)未上线').search(mes)
            same_p_task_no=re.compile(r'message=无法在目标机房找到同名\(([\w.#_]+)\)的上游依赖任务').search(mes)
            operation_no_access = re.compile(r'msg:任务: ([\w_]+) \[.*?\]-\[(\d+)\]的任务操作人\[([\w]+)\]无([a-z]+)库\[([\w_]+)\]读取/写入权限').search(mes)
            no_rmq_topic_access = re.compile(r'message\[([\w.]+)\][^[]+?\[([A-Za-z0-9_]+)\](?:,topic|\])\[([\w_]+)\][^[]+?\[([a-z]+)\]权限').search(mes)
            # user_no_access=re.compile( r'online task:(\d+) failed, msg:任务: ([\w\[\]_]+(?:\s*[\w\[\]_]+)*)(?:\s*\[[^\]]+\]\s*Ignore[^;]*;)?用户\[([\w.]+)\]无([A-Za-z]+)表写权限,?(?: 集群\[([\w_]+)\],)? 库\[([\w_]+)\], 表\[([\w_]+)\]').search(mes)
            if same_p_task_no:
                result = same_p_task_no.group(0)
                label = "上游依赖任务无法找到"
                return result, label
            elif operation_no_access:
                result = operation_no_access.group(0)
                # label = "操作人无权限"
                label="新的无权限"
                return result, label
            elif no_rmq_topic_access:
                result = no_rmq_topic_access.group(0)
                # label = "user no topic 权限"
                label="新的无权限"
                return result, label
            elif "hsql解析失败" in mes:
                result=mes
                label="hsql 解析失败"
                return result, label
            elif  "online stream task" in mes and "权限" in mes :
                result=mes
                label="新的无权限"
            elif "online task" in mes and "权限" in mes:
                result = mes
                label = "新的无权限"
                return result,label
            elif topic_not_found_in_msg_rmq :
                result=topic_not_found_in_msg_rmq.group(0)
                label="topic not found in RMQ"
                return result,label
            elif parent_not_online:
                result=parent_not_online.group(0)
                label="目标机房父任任务未上线"
                return result, label
            else:
                result = str(message)
                label = "重试步骤"


        result = str(message)
        label = "重试步骤"
    else:
        result="未知错误"
        label="未知错误"

    return result,label



def error_class(error_msg, log_list,solution_msg):
    result = ''
    lable = ''
    uptask_column_not_found = re.compile(r"Column '([^']+)' not found").search(log_list)
    # 函数找不到
    function_not_found = re.compile(r"function signature (\w+)\(<").search(log_list)

    queue_not_submit_issue = re.compile(r'instance \[(\d+)\] didn\'t pass quota-check').search(log_list)

    # 用户无队列权限
    user_no_queue_access = re.compile(r'当前作业需要 (\w+)\.(\w+) 具备 (\w+\.\w+) 的权限').search(solution_msg)
    if user_no_queue_access:
        result = user_no_queue_access.group(0)
        lable = "用户没有队列权限"
    elif 'Table not found' in error_msg or 'not found within' in log_list or 'table not found' in log_list:
        pattern = re.compile(r"Sql \d+ ([\w.]+_\w+) table not found")
        match = pattern.search(log_list)
        if match:
            extracted_text = match.group(1)
            result = extracted_text
        else:
            result = extract_object_and_within(error_msg, log_list)
        lable = '表不存在'
        try:
            db_name = result.split('.')[1]
            table_name = result.split('.')[2]
            row = {}
            row['db_name'] = db_name
            row['tb_name'] = table_name
            ddl, is_view = get_table_info(row)
            # ddl,is_view =('table', 'view')
            if is_view:
                lable = '视图不存在'
        except Exception as e:
            print(e)
    elif 'virtual column' in log_list:
        result = '上游表有虚拟列找不到'
        lable = 'virtual column'
    elif 'replica secondary table does not allow insert or add partitions' in log_list:  # 表已经是replica secondary表了，需要明确解决方案不然会成为卡点
        result = "需要决策保留replica任务，还是下线replica任务从而让这个任务上线"
        lable = 'replica写入冲突'
    elif 'No valid privileges' in log_list:
        start_index = log_list.find("No valid privileges")
        end_index = start_index + 300
        msg = log_list[start_index:end_index]
        user,db_tb = extract_object_and_auth(log_list)
        result = user + str(db_tb)
        lable = '缺少权限'
    elif 'ERROR SparkTaskDriver' in log_list:
        start_index = log_list.find("ERROR SparkTaskDriver")
        if start_index != -1:
            end_index = start_index + 500
            result = log_list[start_index:end_index]
        lable = 'ERROR SparkTaskDriver'
    elif 'UDF Exception' in error_msg or function_not_found:
        if function_not_found:
            result = function_not_found.group(1)
        else:
            start_index = log_list.find("UDF Exception")
            end_index = start_index + 500
            result = log_list[start_index:end_index]
        lable = 'UDF找不到'
    elif uptask_column_not_found:  # 上游表缺少字段
        result = uptask_column_not_found.group(1)
        lable = '上游表缺少字段'
    elif ' of INSERT target columns ' in log_list:  # 目标表结构不一致
        result = '需要重新同步VA的表结构到SG'
        lable = 'insert表结构不一致'
    elif 'Please check' in log_list:
        start_index = log_list.find("Please check")
        if start_index != -1:
            end_index = start_index + 200
            result = log_list[start_index:end_index]
            lable = '表达式参数错误'
    elif queue_not_submit_issue:
        result = find_keyword_error_line(r'.*not pass yarn-queue-resource check.*', log_list)
        lable = "instance not pass yarn-queue-resource check"
    else:
        # print(row['target_task_id'])
        result = safe_slice(log_list, 1500)
        lable = '未知错误'
    return result, lable


def safe_slice(text, length):
    return text[:length] if len(text) > length else text


def extract_object_and_auth(error_msg):
    # 定义正则表达式模式
    pattern1 = r'Server=hive->Db=(\S+)->Table='
    pattern2 = r'->Table=(\S+)'
    pattern = re.compile(r'Db=([^->]+)->Table=([^->]+)', re.IGNORECASE)
    # 查找所有匹配项
    matches = pattern.findall(error_msg)
    db_table_set=set()
    # 拼接 db 和 table 为 db.table 格式，并转换为集合去重
    # db_table_set = {f"{db}.{table}" for db, table in matches}
    for db, table in matches:
        if 'at ' not in table:
            db_table_set.add(f'{db}.{table}')
    # for item in db_table_set:
    #     print(item)
    pattern3 = r'User (.*?) does not have privileges'
    # 执行匹配操作
    # match = re.search(pattern1, error_msg)
    # user=''
    # db = error_msg
    # tb = ''
    # if match:
    #     # 提取数据库名和表名
    #     db = match.group(1).split('->')[0]
    # match = re.search(pattern2, error_msg)
    # if match:
    #     # 提取数据库名和表名
    #     # tb = match.group(1).split('->')[0]
    #     pattern=re.compile(r'Table=([^->]+)', re.IGNORECASE)
    #     table_names = pattern.findall(error_msg)
    #     tb = str(list(set(table_names)))

    match = re.search(pattern3, error_msg)
    if match:
        user =match.group(0)
    # print(user,db,tb)
    return "user: "+user+" ", str(db_table_set)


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

def get_table_info(row):
    table_name = row['tb_name']
    db_name = row['db_name']
    try:
        response = va_get_ddl(db_name, table_name, REQEST_HEADER)
        ddl = response['ddl']
    except Exception as e:
        print(e)
        ddl = ""
    is_view = ddl is not None and 'CREATE VIEW' in ddl
    return ddl, is_view