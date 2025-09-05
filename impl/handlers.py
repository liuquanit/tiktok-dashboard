from sqlalchemy.exc import SQLAlchemyError

from constant import MSG_LABEL_LIST
from impl.core import BaseApiHandler
from impl.registry import register


# sed email
@register("lark_api_v2_get_send_email_info")
class LarkApiV2GetSendEmailInfoHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://fsopen.bytedance.net/open-apis/im/v1/messages?receive_id_type=email"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://fsopen.bytedance.net/open-apis/im/v1/messages?receive_id_type=email"
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


# 发送邮件信息
@register("lark_api_v2_get_user_id")
class LarkApiV2GetUserIdHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://fsopen.bytedance.net/open-apis/contact/v3/users/batch_get_id?user_id_type=user_id"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://fsopen.bytedance.net/open-apis/contact/v3/users/batch_get_id?user_id_type=user_id"
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


@register("dorado_api_v2_get_taskid_mapping_va_query")
class DoradoApiV2GetQueryRealTaskIDVaHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/datalab/v1/node-relations"

    def pre_handle(self, json_data: dict) -> dict:
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


# 获取依赖任务
@register("dorado_api_v2_get_dependPreview")
class DoradoApiV2GetDependPreviewHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/task/104890776/dependPreview"

    def pre_handle(self, json_data: dict) -> dict:
        # self.url="https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/{}?businessLineId=4".format(json_data['id'])
        self.url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/task/{}/dependPreview".format(json_data['id'],
                                                                                                     json_data[
                                                                                                         'assetId'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


# Pending acceptance
@register("dorado_api_v2_get_pending_acceptance_task")
class DoradoApiV2GetPendingAcceptanceHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/workbench/verificationTab/list"

    def pre_handle(self, json_data: dict) -> dict:
        # self.url="https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/{}?businessLineId=4".format(json_data['id'])
        self.url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/workbench/verificationTab/list"
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


# 获取运维实例任务
@register("dorado_api_v2_get_all_instance_task")
class DoradoApiV2GetAllInstanceTaskHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/lists/v3?projectId=862"

    def pre_handle(self, json_data: dict) -> dict:
        # self.url="https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/{}?businessLineId=4".format(json_data['id'])
        self.url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/lists/v3?projectId=862"
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


# 获取全部运维任务
@register("dorado_api_v2_get_all_operations_task")
class DoradoApiV2GetAllOperationsTaskHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/task/v2/lists?projectId=150000521&runtimeEnv=online"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/task/v2/lists?projectId=150000521&runtimeEnv=online"
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


# 获取运维任务
@register("dorado_api_v2_get_operations_task")
class DoradoApiV2GetAllOperationsTaskHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/task/v2/lists?projectId=521&runtimeEnv=online"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/task/v2/lists?projectId=521&runtimeEnv=online"
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


# 提交回溯请求1
@register("dorado_api_v2_get_instance_task_trace1")
class DoradoApiV2GetInstanceTaskTraceHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://dataleap-sg.tiktok-row.net/dorado-api/backfill/v1/backfills?projectId=150000521"

    def pre_handle(self, json_data: dict) -> dict:
        # self.url="https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/{}?businessLineId=4".format(json_data['id'])
        self.url = "https://dataleap-sg.tiktok-row.net/dorado-api/backfill/v1/backfills?projectId=150000521"
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


# 提交回溯请求2
@register("dorado_api_v2_get_instance_task_trace2_2")
class DoradoApiV2GetInstanceTaskTraceHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://dataleap-sg.tiktok-row.net/dorado-api/backfill/v1/backfills/314138/calculate-instance?projectId=150000521"

    def pre_handle(self, json_data: dict) -> dict:
        # self.url="https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/{}?businessLineId=4".format(json_data['id'])
        self.url = "https://dataleap-sg.tiktok-row.net/dorado-api/backfill/v1/backfills/{}/calculate-instance?projectId=150000521".format(json_data['data'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


# 提交回溯请求2
@register("dorado_api_v2_get_instance_task_trace2_1")
class DoradoApiV2GetInstanceTaskTraceHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://dataleap-sg.tiktok-row.net/dorado-api/backfill/v1/backfills/314480/calculate-task?projectId=150000521"

    def pre_handle(self, json_data: dict) -> dict:
        # self.url="https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/{}?businessLineId=4".format(json_data['id'])
        self.url = "https://dataleap-sg.tiktok-row.net/dorado-api/backfill/v1/backfills/{}/calculate-task?projectId=150000521".format(json_data['data'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


# 提交回溯请求3
@register("dorado_api_v2_get_instance_task_trace3")
class DoradoApiV2GetInstanceTaskTraceHandler(BaseApiHandler[dict]):
    method = "POST"

    url = "https://dataleap-sg.tiktok-row.net/dorado-api/backfill/v1/backfills/314138/launch?projectId=150000521"

    def pre_handle(self, json_data: dict) -> dict:
        # self.url="https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/{}?businessLineId=4".format(json_data['id'])
        self.url = "https://dataleap-sg.tiktok-row.net/dorado-api/backfill/v1/backfills/{}/launch?projectId=150000521".format(json_data['data'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


@register("dorado_api_v2_get_taskid_va_query")
class DoradoApiV2GetQueryTaskIDVaHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/datalab/v1/ide/521/tree-nodes/advanced-search"

    def pre_handle(self, json_data: dict) -> dict:
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        if 'data' in raw and len(raw['data']) > 0:
            for item in raw['data']:
                if item['name'] == json_data['keyword'] and item['type'] != 'dir':
                    return item['uid']
        else:
            return ""


@register("dorado_api_v2_get_taskid_mapping_query")
class DoradoApiV2GetQueryRealTaskIDHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/datalab/v1/node-relations"

    def pre_handle(self, json_data: dict) -> dict:
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


@register("dorado_api_v2_get_taskid_query")
class DoradoApiV2GetQueryTaskIDHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/datalab/v1/ide/150000521/tree-nodes/advanced-search"

    def pre_handle(self, json_data: dict) -> dict:
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


@register("fission_api_v2_del_tag")
class FissionApiV2DelTagHandler(BaseApiHandler[dict]):
    method = "DELETE"
    # url="https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/8889?businessLineId=4"
    url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/8937?businessLineId=4&assetId=103648428"

    def pre_handle(self, json_data: dict) -> dict:
        # self.url="https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/{}?businessLineId=4".format(json_data['id'])
        self.url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/tags/{}?businessLineId=4&assetId={}".format(
            json_data['id'], json_data['assetId'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


@register("fission_api_v2_tag_list")
class FissionApiV2TagListHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/tags?assetId=105135594&businessLineId=4"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/tags?assetId={}&businessLineId=4".format(
            json_data['assetId'])
        return {}

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        if raw['message'] == "success":
            return raw['data']
        else:
            return None


@register("fission_api_v2_set_tag")
class FissionApiV2SetTagHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/tags?businessLineId=4"

    def pre_handle(self, json_data: dict) -> dict:
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


@register("fission_api_v2_get_fission_running_query")
class FISSIONApiV2GetFissionRunningHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/migration/steps/10015533"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/migration/steps/{}".format(
            json_data['stepId'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        if "data" in json_data and "messages" in json_data["data"]:
            return raw.get("data").get("messages")
        else:
            return None


@register("fission_api_v2_get_fission_error_query")
class FISSIONApiV2GetFissionErrorHandler(BaseApiHandler[dict]):
    method = "GET"
    url = ("https://dataleap-fission.tiktok-row.net/fission/api/v2/asset/detail/progress"
           "?pageNo=1&pageSize=20&assetId=105499752&assetType=doradoTask&sourceRegion=US_EAST&targetRegion"
           "=SINGAPORE_CENTRAL&businessLineId=4&migrationPlanId=8429")

    def pre_handle(self, json_data: dict) -> dict:
        self.url = ("https://dataleap-fission.tiktok-row.net/fission/api/v2/asset/detail/progress"
                    "?pageNo=1&pageSize=20&assetId={}&assetType=doradoTask&sourceRegion=US_EAST&targetRegion"
                    "=SINGAPORE_CENTRAL&businessLineId=4&migrationPlanId={}").format(json_data['id'],
                                                                                     json_data['migrationPlanId'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


from common.db_pool import get_db_session, remove_db_session


@register("fission_api_v2_get_all_list_query")
class FISSIONApiV2GetAllListHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/workbench/fixTab/list"

    # url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/asset/list?businessLineId=4"

    def pre_handle(self, json_data: dict) -> dict:
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw


@register("dorado_api_v2_debug_error_history_log_query")
class DoradoApiV2DebugErrorHistoryLogHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/instance/debug/574595/log?projectId=150000521"

    # url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/debug/{}/log?projectId=521"
    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/instance/debug/{}/log?projectId={}".format(
            json_data["id"], json_data['project_id'])
        # self.url="https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/debug/{}/log?projectId=521".format(json_data["id"])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        if raw is None:
            return raw
        elif raw['data']:
            return raw.get('data', {}).get('logContent', str)


@register("dorado_api_v2_debug_error_history_summary_header_query")
class DoradoApiV2DebugErrorHistorySummaryHeaderHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/log/v1/instance/hsql/567719/run?projectId=150000521&runMode=debug"

    # url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/log/v1/instance/hsql/{}/run?projectId=521&runMode=debug"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/log/v1/instance/hsql/{}/run?projectId=150000521&runMode=debug".format(
            json_data["id"])
        # self.url="https://dataleap-va.tiktok-row.net/dorado_i18n_api/log/v1/instance/hsql/{}/run?projectId=521&runMode=debug".format(json_data["id"])

        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw.get('data', {})


@register("dorado_api_v2_debug_error_history_summary_query")
class DoradoApiV2DebugErrorHistorySummaryHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/instance/debug/564497/log/summary?taskId=304527318&projectId=150000521&fetchRule=1"

    # url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/debug/564497/log/summary?taskId=100339275&projectId=521&fetchRule=1"
    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/instance/debug/{}/log/summary?taskId={}&projectId={}&fetchRule=1".format(
            json_data["id"], json_data['sg_task_id'], json_data['project_id'])
        # self.url="https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/debug/{}/log/summary?taskId=100339275&projectId=521&fetchRule=1".format(json_data["id"])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw.get('data', {})


@register("dorado_api_v2_debug_error_history_query")
class DoradoApiV2DebugErrorHistoryHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/instance/{}/debug/history?projectId=150000521&pageNo=1&pageSize=200&insStatus=default+for+debug&onlyQuerySelf=false"

    # url="https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/{}/debug/history?projectId=521&pageNo=1&pageSize=200&insStatus=default+for+debug&onlyQuerySelf=false"
    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/instance/{}/debug/history?projectId={}&pageNo=1&pageSize=200&insStatus=default+for+debug&onlyQuerySelf=false".format(
            json_data['sg_task_id'], json_data['project_id'])
        # self.url="https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/{}/debug/history?projectId=521&pageNo=1&pageSize=200&insStatus=default+for+debug&onlyQuerySelf=false".format(json_data['projectId'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        if raw.get('data') is not None:
            return raw.get('data', {}).get('list', [])
        else:
            return []


# https://dataleap-sg.tiktok-row.net/newmanta_sg_api/v1/comparison/log?instance_id=40042
@register("manta_api_v2_comparison_result_log_query")
class MantaApiV2ComparisonLogInfoHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-sg.tiktok-row.net/newmanta_sg_api/v1/comparison/log?instance_id=40042"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-sg.tiktok-row.net/newmanta_sg_api/v1/comparison/log?instance_id={}".format(
            json_data['task_id'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        return raw.get('data', {})


# https://dataleap-sg.tiktok-row.net/newmanta_sg_api/v1/comparison/result-info?instance_id=39982
@register("manta_api_v2_comparison_result_info_query")
class MantaApiV2ComparisonResultInfoHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-sg.tiktok-row.net/newmanta_sg_api/v1/comparison/result-info?instance_id=39982"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-sg.tiktok-row.net/newmanta_sg_api/v1/comparison/result-info?instance_id={}".format(
            json_data['task_id'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        if raw:
            del raw.get('data')['executed_sql']
            return raw
        else:
            return {}


# https://dataleap-sg.tiktok-row.net/newmanta_sg_api/v1/comparison/result-overview?instance_id=39982
@register("manta_api_v2_comparison_result_overview_query")
class MantaApiV2ComparisonResultOverviewHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-sg.tiktok-row.net/newmanta_sg_api/v1/comparison/result-overview?instance_id=39982"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-sg.tiktok-row.net/newmanta_sg_api/v1/comparison/result-overview?instance_id={}".format(
            json_data['task_id'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        if raw.get('data', {}):
            return ({'table_line_old': raw['data']['table_line_old'],
                     'table_line_new': raw['data']['table_line_new'],
                     'line_diff_perc': raw['data']['line_diff_perc'],
                     'matched_line': raw['data']['matched_line'],
                     'matched_line_old_perc': raw['data']['matched_line_old_perc'],
                     'matched_line_new_perc': raw['data']['matched_line_new_perc']}, raw['data'])
        else:
            return None, None


@register("manta_api_v2_comparison_list_query")
class MantaApiV2ComparisonListHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-sg.tiktok-row.net/newmanta_sg_api/v1/comparison/instance-list"

    def pre_handle(self, json_data: dict) -> dict:

        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        if raw:
            return raw
        else:
            return {}


@register("dorado_api_v2_error_log_details_query")
class DoradoApiV2ErrorLogDetailsHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/log/1870263979?projectId=3377"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/log/{}?projectId=3377".format(
            json_data["task_id"])
        print(self.url)
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        res = {}
        log_detail = raw.get('data', {}).get('logContent', str)
        res['log_detail'] = log_detail
        return res


@register("dorado_api_v2_error_log_diagnostics_query")
class DoradoApiV2ErrorLogDiagnosticsHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/log/v1/instance/shell/1870485287/run?projectId=3377&runMode=system"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/log/v1/instance/" + json_data[
            'type'] + "/" + str(json_data["task_id"]) + "/run?projectId=3377&runMode={}".format(
            json_data['runTypeAlias'])
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        res = {}
        diagnostics = raw.get('data', {})
        res['diagnostics'] = diagnostics
        return res


@register("dorado_api_v2_error_log_summary_query")
class DoradoApiV2ErrorLogSummaryHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/log/summary/1870167528?fetchRule=2&projectId=3377"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/log/summary/" + str(
            json_data["task_id"]) + "?fetchRule=2&projectId=3377"
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        res = {}
        exception = raw.get('data', {}).get('exception', {})
        trackingUrls = raw.get('data', {}).get('trackingUrls', [])
        res['exception'] = exception
        res['trackingUrls'] = trackingUrls
        return res


@register("dorado_api_v2_error_details_query")
class DoradoApiV2ErrorDetailsHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-va.tiktok-row.net/dorado_i18n_api/instance/lists/v3?projectId=3377"

    def pre_handle(self, json_data: dict) -> dict:
        return json_data

    def post_handle(self, raw: dict, json_data: dict):
        # 解析出数据然后先删除后插入
        items = raw.get('data', {}).get('list', [])
        return raw


@register("newmanta_i18n_api_v1_comparison_instance-list_handler")
class Newmantai18nApiv1ComparisonInstanceListHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-va.tiktok-row.net/newmanta_i18n_api/v1/comparison/instance-list"
    max_depth = 1

    def pre_handle(self, json_data: dict) -> dict:
        return {
            "limit": 10,
            "offset": 0,
            "query": json_data["query"],  # "ecom.ods_oec_alpha_test_user_df_va",
            "is_myself": False,
            "business_date": []
        }

    def post_handle(self, raw: dict, json_data: dict):
        last_instance_id, last_instance_status = None, None
        if raw:
            data = raw["data"]["instance_list"] if raw and raw["data"] and raw["data"]["instance_list"] else []
            last_instance = [i["id"] for i in data if
                             i["region_old"] == "va" and i["region_new"] == "sg"]  # i["operator"] == "chenxingzhao"
            last_instance_id = sorted(last_instance)[-1] if last_instance else None
            last_instance_status = [i["status"] for i in data if i["id"] == last_instance_id][
                0] if last_instance_id else None
        # 假设写入 DB
        return last_instance_id, last_instance_status


@register("fission_api_v2_migration_steps_handler")
class FissionApiv2MigrationStepsHandler(BaseApiHandler[dict]):
    method = "GET"
    # https://dataleap-fission.tiktok-row.net/fission/api/v2/migration/steps/3430556
    url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/migration/steps"

    def pre_handle(self, json_data: dict) -> dict:
        self.url = self.url + "/" + str(json_data["stepId"])
        return {}

    def post_handle(self, raw: dict, json_data: dict):
        label = None
        msgs = raw["data"]["messages"] if raw and raw["data"] and raw["data"]["messages"] else []
        for msg in msgs:
            for (rk, rv) in MSG_LABEL_LIST.items():
                if rk.search(msg):
                    label = rv
                    break
            if label:
                break
        return label


@register("fission_api_v2_asset_detail_progress_handler")
class FissionApiV2AssetDetailProgressHandler(BaseApiHandler[dict]):
    method = "GET"
    url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/asset/detail/progress"
    max_depth = 2

    def pre_handle(self, input_data: dict) -> dict:
        return {
            "pageNo": 1,
            "pageSize": 20,
            "assetId": input_data["assetId"],
            "assetType": "doradoTask",
            "sourceRegion": "US_EAST",
            "targetRegion": "SINGAPORE_CENTRAL",
            "businessLineId": 4,
            "migrationPlanId": input_data["migrationPlanId"]
        }

    def post_handle(self, raw: dict, json_data: dict):
        data = raw
        # 假设写入 DB
        # db.session.add(user); db.session.commit()
        return data


@register("dorado_sg_api_instance_log_summary_handler")
class DoradoSgApiInstanceLogSummaryHandler(BaseApiHandler[dict]):
    method = "GET"
    # https://dataleap-sg.tiktok-row.net/dorado_sg_api/instance/log/summary/403122?
    # taskId=304421417&projectId=150000521&fetchRule=1
    url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/instance/log/summary/"
    max_depth = 1

    def pre_handle(self, json_data: dict) -> dict:
        return {
            "taskId": 1,
            "projectId": 20,
            "fetchRule": 1
        }

    def post_handle(self, raw: dict):
        data = raw
        # 假设写入 DB
        # db.session.add(user); db.session.commit()
        return data


@register("dorado_sg_api_instance_log_handler")
class DoradoSgApiInstanceLogHandler(BaseApiHandler[dict]):
    method = "GET"
    # https://dataleap-sg.tiktok-row.net/dorado_sg_api/instance/log/403122?projectId=150000521
    url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/instance/log/"
    max_depth = 1

    def pre_handle(self, json_data: dict) -> dict:
        return {
            "projectId": 20
        }

    def post_handle(self, raw: dict):
        data = raw
        # 假设写入 DB
        # db.session.add(user); db.session.commit()
        return data


@register("fission_api_v2_migrationplan_query")
class FissionApiV2MigrationplanQueryHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/migrationPlan/query?businessLineId=4"

    def pre_handle(self, json_data: dict) -> dict:
        return {
            "pageNo": 1,
            "pageSize": 500,
            "sourceRegion": "US_EAST",
            "targetRegion": "SINGAPORE_CENTRAL",
            "businessLineId": 4,
            "orderField": "updateTime",
            "orderType": "desc",
            "name": json_data['name'] if json_data and "name" in json_data else None,
            "statusList": json_data['statusList'] if json_data and "statusList" in json_data else [20],  # 默认是待审批
        }

    def post_handle(self, raw: dict, json_data: dict):
        data = raw["data"]["list"] if raw and raw["data"] and raw["data"]["list"] else []
        # 假设写入 DB
        # db.session.add(user); db.session.commit()
        return data


@register("fission_api_v2_migrationplan_audit")
class FissionApiV2MigrationplanAuditHandler(BaseApiHandler[dict]):
    method = "POST"
    url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/migrationPlan/###/audit"

    def pre_handle(self, json_data: dict) -> dict:
        plan_id = json_data["planId"] if "planId" in json_data else None
        self.url = self.url.replace("###", str(plan_id))

        return {
            "errorCode": "01-200-C00000",
            "code": 0,
            "version": "v2",
            "message": "success",
            "data": None,
            "logId": "202506160710154208F6DB69A639003E85"
        }

    def post_handle(self, raw: dict, json_data: dict):
        data = raw
        # 假设写入 DB
        # db.session.add(user); db.session.commit()
        return data
