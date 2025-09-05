from typing import List

from flask import redirect

from common.utils import extract_keys
from constant import VA_TASK_LIST_ALL, ID_MAPPING_QUERY, fission_label_set
from excel.save_to_excel import save_dict_to_excel_strict_order
from impl.core import BaseApiHandler, HttpClient
from impl.registry import get_handler
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from constant import REQEST_HEADER
from impl.handlers import DoradoApiV2DebugErrorHistoryHandler
from impl.handlers import DoradoApiV2DebugErrorHistorySummaryHandler
from impl.handlers import DoradoApiV2DebugErrorHistorySummaryHeaderHandler
from impl.handlers import FISSIONApiV2GetFissionErrorHandler
from impl.handlers import FissionApiV2SetTagHandler
from impl.handlers import FissionApiV2TagListHandler
from impl.handlers import FissionApiV2DelTagHandler
from log_extract.ExtractUtil import error_class, parse_fission_error_type
from mysql.batch_job_mysql import BatchJobExecutor

from impl.handlers import FISSIONApiV2GetAllListHandler
from mysql.mysql_query import MySQLClient
from utils.http_request_helper import get_real_url, get_yarn_log





class DebugErrorCatch:
    def __init__(self):
        self.http= HttpClient()

    def fission_mark_tag(self,f_d_dict:dict):
        tag_input = {"name": f_d_dict['fission_log_label'], "assetId": f_d_dict['va_task_id'],
                     "sourceRegion": "US_EAST",
                     "targetRegion": "SINGAPORE_CENTRAL",
                     "businessLineId": 4}
        tag_list = get_handler("fission_api_v2_tag_list", http=self.http).process(tag_input)
        if tag_list and len(tag_list) > 0:
            print("tag 存在")
            exists = any(item['name'] == f_d_dict['fission_log_label'] for item in tag_list)
            if exists:
                print("存在，不需要操作")
            else:
                print("不存在")
                # 需要检查下 fission 的标签是否存在，如果存在需要删除的
                for item in tag_list:
                    if item['name'] in fission_label_set:
                        # 做删除操作
                        print("deleting ")
                        del_status = get_handler("fission_api_v2_del_tag", http=self.http).process(item)
                        print(del_status)
                # 不存在要检查存在的删除后，做insert
                tag_result = get_handler("fission_api_v2_set_tag", http=self.http).process(tag_input)
                if tag_result['message'] == 'success':
                    print(f_d_dict)
                else:
                    print(tag_result['message'])
                    exit(-1)
        else:
            print("tag 不存在 可以直接插入 inserting")
            tag_result = get_handler("fission_api_v2_set_tag", http=self.http).process(tag_input)
            if tag_result['message'] == 'success':
                print(f_d_dict)
            else:
                print(tag_result['message'])
                exit(-1)

    def get_fission_list(self):
        used_list = ['id','migrationPlanId','migrationPlanName','name','targetLink','type']
        total_list=[]
        json_data = {"pageNo":1,"pageSize":2000,"businessLineId":4,"filterByMyWorkItems":'false',"doradoTaskName":""}
        fission_list=get_handler("fission_api_v2_get_all_list_query",http=self.http).process(json_data)
        for va_sg_task in fission_list['data']['list']:
            total_list.append(extract_keys(va_sg_task['asset'],used_list))
        total_size=fission_list['data']['total']
        while int(json_data['pageNo']) * int(json_data['pageSize']) < total_size:
            print(json_data['pageNo'])
            json_data['pageNo']=json_data['pageNo'] +1
            fission_list = get_handler("fission_api_v2_get_all_list_query", http=self.http).process(json_data)
            for va_sg_task in fission_list['data']['list']:
                total_list.append(extract_keys(va_sg_task['asset'], used_list))
        print(len(total_list))
        return total_list
    def getfission_post(self,json_data:dict):
        url = "https://dataleap-fission.tiktok-row.net/fission/api/v2/workbench/fixTab/list"
        headers = REQEST_HEADER
        json_data = json_data
        # 2. 配置会话和重试策略
        session = requests.Session()
        retries = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
        session.mount("https://", HTTPAdapter(max_retries=retries))

        # 3. 发送请求
        try:
            response = session.post(url, json=json_data, headers=headers, timeout=100)
            response.raise_for_status()
            data = response.json()
            print("请求成功：", data)
            return data
        except requests.exceptions.HTTPError as e:
            print(f"HTTP 错误：{e}")
            print("响应内容：", e.response.text)
            return {}
        except requests.exceptions.RequestException as e:
            print(f"请求异常：{e}")
            return {}



    def catch_dorado_log(self, task_dic:dict):
        need_dic = {}  #  304597945
        project_id = get_real_url(task_dic['sg_task_id'])
        json_data = {'sg_task_id':task_dic['sg_task_id'],'project_id':project_id}
        single_id_results=get_handler("dorado_api_v2_debug_error_history_query",http=self.http).process(json_data)
        for single_id_result in single_id_results[:1]:
            if single_id_result['statusAlias']=='failed':
                json_data.update({'id':single_id_result['id']})
                summary_detail = get_handler("dorado_api_v2_debug_error_history_summary_query", http=self.http).process(json_data)
                if summary_detail is not None:
                    need_dic['dorado_exception_reason']=summary_detail['exception']['reason']
                    need_dic['dorado_exception_solution']=summary_detail['exception']['solution']
                else:
                    need_dic['dorado_exception_reason']=None
                    need_dic['dorado_exception_solution']=None
                # summary_header=get_handler("dorado_api_v2_debug_error_history_summary_header_query",http=self.http).process(json_data)
                # need_dic['summary_header']=str(summary_header)
                log_detail=get_handler("dorado_api_v2_debug_error_history_log_query",http=self.http).process(json_data)
                if log_detail is not None:
                    need_dic['dorado_log_detail']=log_detail
                    need_dic['dorado_log_result'],need_dic['dorado_log_label']=error_class(summary_detail['exception']['reason'],log_detail,summary_detail['exception']['solution'])
                    if need_dic['dorado_log_label']=="未知错误" and len(summary_detail['trackingUrls'])>0:
                        # 因为 dorado 界面的log 不是最详细的日志，有些需要去yarn上面拉取，下面方法展示的如何获取yarn log 的方式，
                        # 由于 抓取页面存在两个问题可能抓取不到：
                        # 1. 抓取页面的token 一直变化，大概几分钟变化一次
                        # 2. 可能 log 日志已经过期了抓取不到
                        print("in start test")
                        yarn_log=get_yarn_log(summary_detail['trackingUrls'][0])
                        if yarn_log:
                            need_dic['dorado_log_result'], need_dic['dorado_log_label'] = error_class(
                                summary_detail['exception']['reason'], yarn_log,
                                summary_detail['exception']['solution'])
                        else:
                            need_dic['dorado_log_result'], need_dic['dorado_log_label']="yarn 链接不存在（可能已经过期）","未知错误"
                else:
                    need_dic['dorado_log_detail']=log_detail
                    need_dic['dorado_log_result'],need_dic['dorado_log_label']=None,None

            return need_dic

    def catch_error_by_fission(self,fission_asset:dict):
        error_message=None
        stage_name=None
        status_code="RUNNING"
        migrationPlanId= fission_asset['migrationPlanId']
        id = fission_asset['id']
        input_json={"migrationPlanId":migrationPlanId,"id":id}
        fission_error_detail=get_handler("fission_api_v2_get_fission_error_query",http=self.http).process(input_json)
        fission_task_list = fission_error_detail['data']['list']
        for fission_sub_task in fission_task_list:
            if fission_sub_task['statusAlias']=='已完成':
                continue
            else:
                for step_sub_task in fission_sub_task['steps']:
                    if step_sub_task['stepStatusAlias']=='执行失败':
                        stage_name=step_sub_task['stageName']
                        error_message=step_sub_task['errorMessage']
                        status_code= step_sub_task['stepStatusAlias']
        return error_message,stage_name,status_code

    def get_id_mapping(self):
        mapping_list=[]
        mysql_client = MySQLClient()
        try:
            print("=== 查询示例 ===")  # and sg_task_id='304601258'  and sg_task_id='304599368'
            sql = ID_MAPPING_QUERY
            mapping_list = mysql_client.query(sql)
            if mapping_list:
                print(f"查询到 {len(mapping_list)} 条记录")
                print("第一条记录:", mapping_list[0] if mapping_list else None)
        except Exception as e:
            print(f"操作失败: {str(e)}")

        return  mapping_list

    def catch_dorado_fission(self, fission_meta):
        f_d_dict = {}
        # 获取错误信息、阶段名称和状态码
        error_message, stage_name, status_code = self.catch_error_by_fission(fission_meta)

        # 处理非运行状态
        if status_code != "RUNNING":
            # 初始化基础字段
            f_d_dict.update({
                'va_task_id': fission_meta['id'],
                'task_name': fission_meta['name'],
                'stage_name': stage_name,
                # 初始化dorado相关字段为None
                'dorado_exception_reason': None,
                'dorado_exception_solution': None,
                'dorado_log_detail': None,
                'dorado_log_result': None,
                'dorado_log_label': None
            })

            # 处理sg_task_id
            target_link = fission_meta.get('targetLink')
            f_d_dict['sg_task_id'] = target_link.split('/')[-1] if target_link else "没有sg dorado 链接"

            # 解析fission错误类型
            if error_message is not None:
                fission_log_result, fission_log_label = parse_fission_error_type(error_message, fission_meta)
            else:
                fission_log_result, fission_log_label = "未知错误", "未知错误"

            # 检查是否有dorado日志
            dorado_dic = self.catch_dorado_log(f_d_dict) if target_link else None

            # 确定错误类型和日志标签
            is_resource_migration = (stage_name == '资源迁移')
            if dorado_dic:
                f_d_dict.update(dorado_dic)
                f_d_dict['error_type'] = "dorado_error"
                f_d_dict['fission_log_detail'] = error_message
                f_d_dict['fission_log_result'] = dorado_dic['dorado_log_result']
                f_d_dict['fission_log_label'] = "建表问题" if is_resource_migration else dorado_dic['dorado_log_label']
            else:
                f_d_dict['error_type'] = "fission_error"
                f_d_dict['fission_log_detail'] = error_message
                f_d_dict['fission_log_result'] = fission_log_result
                f_d_dict['fission_log_label'] = "建表问题" if is_resource_migration else fission_log_label

            # 打标签（如果有必要的标签信息）
            if f_d_dict.get('fission_log_label') is not None:
                self.fission_mark_tag(f_d_dict)

            return f_d_dict

        # 处理运行状态（删除标签）
        else:
            # 准备标签查询参数
            tag_input = {
                "assetId": fission_meta['id'],
                "sourceRegion": "US_EAST",
                "targetRegion": "SINGAPORE_CENTRAL",
                "businessLineId": 4
            }

            # 获取标签列表并删除相关标签
            tag_list = get_handler("fission_api_v2_tag_list", http=self.http).process(tag_input)
            if tag_list:
                for item in tag_list:
                    if item['name'] in fission_label_set:
                        print(f"删除标签: {fission_meta['id']} - {item['name']}")
                        # 执行删除操作（注释保持原样）
                        # del_status = get_handler("fission_api_v2_del_tag", http=self.http).process(item)
                        # print(del_status)


if __name__ == '__main__':

    client = DebugErrorCatch()

    mapping_list=client.get_id_mapping()
    fission_meta= {'id': '105545169', 'migrationPlanId': 8432, 'migrationPlanName': 'GEC_Q3_DE_Comprehensive_0806', 'name': 'dm_flw_domain_standard_user_stats_hi_v2', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304600426','type': 'hsql'}
    # fission_meta={'id': '105578636', 'migrationPlanId': 8429, 'migrationPlanName': 'GEC_Q3_DS_862_1733_2282_3597_0806', 'name': 'SEA_HLTI_category_price_assortment', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304603354'}
    # fission_meta={'id': '105271295', 'migrationPlanId': 8438, 'migrationPlanName': 'GEC_Q3_DE_GS_0806', 'name': 'va_sg_replica_app_s_user_product_buy_x_user_device_day', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304598761'}
    # fission_meta={'id': '105135594', 'migrationPlanId': 8429, 'migrationPlanName': 'GEC_Q3_DS_862_1733_2282_3597_0806', 'name': 'SEA的可售商品全量表（比宽表小）', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304602102'}
    # fission_meta={'id': '103277163', 'migrationPlanId': 8431, 'migrationPlanName': 'GEC_Q3_DE_1518_0806', 'name': 'hive2abase[va]_app_crtcmps_livediagnosis_gpm_interaction_day', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304621315', 'type': 'hive->abase'}
    # fission_meta={'id': '105079404', 'migrationPlanId': 8432, 'migrationPlanName': 'GEC_Q3_DE_Comprehensive_0806', 'name': 'app_pearl_nova_schema_stats_hi_hive2ck', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304610057', 'type': 'hive->clickhouse'}
    # fission_meta={'id': '105618163', 'migrationPlanId': 8432, 'migrationPlanName': 'GEC_Q3_DE_Comprehensive_0806', 'name': 'app_rec_con_dist_funnel_hybrid_day_global', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304600356', 'type': 'global_hsql'}
    # fission_meta={'id': '105069496', 'migrationPlanId': 8429, 'migrationPlanName': 'GEC_Q3_DS_862_1733_2282_3597_0806', 'name': '731-Promotion-User-Profile', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304602066', 'type': 'hsql'}
    # fission_meta={'id': '104439624', 'migrationPlanId': 8430, 'migrationPlanName': 'GEC_Q3_DE_3377_0806', 'name': 'hive2abase[va]_app_crtcmps_livediagnosis_gpm_interaction_day', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304598069', 'type': 'hsql'}
    # fission_meta={'id': '105895334', 'migrationPlanId': 8437, 'migrationPlanName': 'GEC_Q3_DE_Infrastructure_0806', 'name': 'ods_ug_admkt_corp_impact_eu_ad_di', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304597811', 'type': 'notebook'}

    print(client.catch_dorado_fission(fission_meta))

    fission_list = client.get_fission_list()


    # for fission_meta in fission_list: # 103347779    105875832  105578636    105271295   105135594  103277163  105079404  105618163
    #     if fission_meta['id'] =='105069496':
    #         print(fission_meta)
    #         client.catch_dorado_fission(fission_meta)

    # used_list = {'id', 'migrationPlanId', 'migrationPlanName', 'name', 'targetLink'}
    #
    jobs = [
        (client.catch_dorado_fission, (i,), {})
        for i in fission_list
    ]

    executor = BatchJobExecutor(
        max_workers=20,  # 对于IO密集型任务可适当增大
        batch_size=400  # 每1000个任务为一批
    )

    try:
        # 执行任务并将结果写入数据库表
        executor.execute_and_save(
            jobs=jobs,
            result_table='fission_dorado_error_details_test3', # 目标表名
            truncate_before_insert = True
        )
    except Exception as e:
        print(f"执行过程中发生错误: {str(e)}")
