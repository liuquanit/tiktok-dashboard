from typing import List

import pandas as pd
from flask import redirect

from common.utils import extract_keys
from constant import VA_TASK_LIST_ALL, ID_MAPPING_QUERY, fission_label_set, ids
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
from impl.handlers import FISSIONApiV2GetFissionRunningHandler
from log_extract.ExtractUtil import error_class, parse_fission_error_type, parse_fission_running_type
from mysql.batch_job_mysql import BatchJobExecutor

from impl.handlers import FISSIONApiV2GetAllListHandler
from mysql.mysql_query import MySQLClient

from utils.http_request_helper import get_real_url, get_yarn_log
from typing import Dict, Optional, Tuple





class DebugErrorCatch:
    def __init__(self):
        self.http=HttpClient()

    def get_id_set_from_excel(self,file_path, sheet_name=None):
        """
        从Excel文件中获取id列的集合

        参数:
            file_path: Excel文件路径
            sheet_name: 工作表名称，默认为第一个工作表

        返回:
            id列的集合，如果没有id列则返回空集合
        """
        try:
            # 读取Excel文件
            df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')

            # 检查是否存在'id'列（不区分大小写）
            id_column = None
            for col in df.columns:
                if str(col).lower() == 'va_task_id':
                    id_column = col
                    break

            if id_column is None:
                print("Excel中未找到'id'列")
                return set()

            # 提取id列的值并转换为集合（自动去重）
            id_set = set(df[id_column].dropna())  # dropna() 移除空值

            return id_set

        except FileNotFoundError:
            print(f"错误：文件 '{file_path}' 未找到")
            return set()
        except Exception as e:
            print(f"发生错误：{str(e)}")
            return set()



    def fission_mark_tag(self,f_d_dict:dict):
        tag_input = {"name": f_d_dict['fission_log_label'], "assetId": str(f_d_dict['va_task_id']),
                     "sourceRegion": "US_EAST",
                     "targetRegion": "SINGAPORE_CENTRAL",
                     "businessLineId": 4}
        tag_list = get_handler("fission_api_v2_tag_list", http=self.http).process(tag_input)
        if tag_list and len(tag_list) > 0:
            print("tag 存在")
            exists = any(item['name'] == f_d_dict['fission_log_label'] for item in tag_list)
            if exists:
                print("存在，不需要操作 最好检查下有没有以前的标签")
                for item in tag_list:
                    if item['name'] in fission_label_set and item['name'] != f_d_dict['fission_log_label']:
                        # 做删除操作
                        print("deleting ")
                        delete_item = {'assetId': f_d_dict['va_task_id'], 'id': item['id']}
                        del_status = get_handler("fission_api_v2_del_tag", http=self.http).process(delete_item)
                        print(del_status)
            else:
                print("不存在")
                # 需要检查下 fission 的标签是否存在，如果存在需要删除的
                for item in tag_list:
                    if item['name'] in fission_label_set:
                        # 做删除操作
                        print("deleting ")
                        delete_item = {'assetId': f_d_dict['va_task_id'], 'id': item['id']}
                        del_status = get_handler("fission_api_v2_del_tag", http=self.http).process(delete_item)
                        print(del_status)
                # 不存在要检查存在的删除后，做insert
                tag_result = get_handler("fission_api_v2_set_tag", http=self.http).process(tag_input)
                if tag_result['message'] == 'success':
                    print("success")
                else:
                    print(tag_result['message'])
                    # exit(-1)
        else:
            print("tag 不存在 可以直接插入 inserting")
            tag_result = get_handler("fission_api_v2_set_tag", http=self.http).process(tag_input)
            if tag_result['message'] == 'success':
                print("success")
            else:
                print(tag_result['message'])


    def get_fission_list(self):
        used_list = ['id','migrationPlanId','migrationPlanName','name','targetLink','type']
        total_list=[]
        # json_data={"pageNo":1,"pageSize":200,"assetType":"doradoTask","sourceRegion":"US_EAST","targetRegion":"SINGAPORE_CENTRAL","businessLineId":4,"planIdList":[8429,8436,8430,8431,8432,8435,8437,8438,8439,9220],"sourceAssetIdList":["105992916","104202460","105819613","105793263","104504719","106337884","105937262","105456365","105038620","105038021","105383905","104446886","106435838","106026939","105566479","105303978","105093405","105072002","105051038","104583661","104484658","104412805","104145133","103466930","103318105","106171012","105890733","105628142","105516328","105553579","105488795","105420584","105403023","103890453","103901506","103901522","103623625","103446006","103314681","102576127","101119794","106363138","106287574","106161388","106029372","106027642","106006767","105921305","105520785","105462091","105281326","105285035","105038461","105019834","104968824","105006489","104514048","104455170","104338559","103817323","102828341","101779609","101268267","105342466","106201002"],"assetSubTypeList":["101","201","701","3","4","107","109","113","115","116","117","118","119","120","121","122","126","127","204","205","206","226","301","303","401","402","403","404","501","602","603","604","605","606","607","608","609","610","611","612","613","614","615","616","617","621","630","631","640","641","650","651","652","691","692","693","694","695","702","703","704","801","901","1010","211","-1111","106","2","1","203","202"],"migrationStageList":["INIT","FINISHED","VERIFY","VERIFY_DONE","TASK_MIGRATION","RESOURCE_MIGRATION","REPLICA_CREATION","AUTH_GRANT","TASK_DEBUG","DATA_MIGRATION","TASK_METADATA_UPDATE","SECONDARY_MIGRATION_PREPARE","MULTIPLE_PARTITION_MIGRATION_PREPARE","TASK_ONLINE","ROLL_BACK","SUBFLOW","SWITCH"]}
        json_data={"pageNo":1,"pageSize":20000,"assetType":"doradoTask","sourceRegion":"US_EAST","targetRegion":"SINGAPORE_CENTRAL","businessLineId":4,"planIdList":[8429,8436,8430,8431,8432,8435,8437,8438,8439],"assetSubTypeList":["101","201","701","3","4","107","109","113","115","116","117","118","119","120","121","122","126","127","204","205","206","226","301","303","401","402","403","404","501","602","603","604","605","606","607","608","609","610","611","612","613","614","615","616","617","621","630","631","640","641","650","651","652","691","692","693","694","695","702","703","704","801","901","1010","211","-1111","106","2","1","203","202"],"migrationStageList":["INIT","FINISHED","VERIFY","VERIFY_DONE","TASK_MIGRATION","RESOURCE_MIGRATION","REPLICA_CREATION","AUTH_GRANT","TASK_DEBUG","DATA_MIGRATION","TASK_METADATA_UPDATE","SECONDARY_MIGRATION_PREPARE","MULTIPLE_PARTITION_MIGRATION_PREPARE","TASK_ONLINE","ROLL_BACK","SUBFLOW","SWITCH"]}
        # json_data = {"pageNo":1,"pageSize":30,"businessLineId":4,"filterByMyWorkItems":'false',"doradoTaskName":""}
        # json_data={"pageNo":1,"pageSize":40,"businessLineId":4,"filterByMyWorkItems":'false',"taskTypeList":["211","201"],"migrationPlanIdList":[8431,8432,8435,8436,8437,8438,8439,8429]}
        fission_list=get_handler("fission_api_v2_get_all_list_query",http=self.http).process(json_data)
        for va_sg_task in fission_list['data']['list']:
            n_dict = {}
            n_dict['id'] = va_sg_task['asset']['id']
            n_dict['migrationPlanId'] = va_sg_task['planId']
            n_dict['migrationPlanName'] = va_sg_task['planName']
            n_dict['name'] = va_sg_task['asset']['name']
            n_dict['targetLink'] = va_sg_task['asset']['targetLink']
            n_dict['type'] = va_sg_task['asset']['assetSubTypeName']
            total_list.append(n_dict)
            # total_list.append(extract_keys(va_sg_task['asset'],used_list))
        total_size=fission_list['data']['total']
        while int(json_data['pageNo']) * int(json_data['pageSize']) < total_size:
            print(json_data['pageNo'])
            json_data['pageNo']=json_data['pageNo'] +1
            # fission_list = self.getfission_post(json_data)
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
        print(len(single_id_results))
        if task_dic['sg_task_id'] =="304601871":
            print('in')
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
        if fission_asset['id'] =="105793263":
            print("testing")
        error_message=""
        message=""
        stage_name=""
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
                        message = step_sub_task['messages']
                        status_code= step_sub_task['stepStatusAlias']
                    elif step_sub_task['stepStatusAlias'] =="等待调度":
                        stage_name = step_sub_task['stageName']
                        error_message = step_sub_task['messages']
                        message = step_sub_task['messages']
                        status_code = step_sub_task['stepStatusAlias']
                        print("获取调度的信息")
        return error_message,message,stage_name,status_code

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

    def catch_dorado_fission(self, fission_meta: Dict) -> Dict:
        """
        处理fission元数据，捕获错误信息并构建返回字典

        参数:
            fission_meta: 包含fission信息的元数据字典

        返回:
            处理后的fission信息字典
        """
        # 初始化返回字典并设置基础信息
        f_d_dict = {
            'running_status': None,
            'va_task_id': fission_meta['id'],
            'task_name': fission_meta['name'],
            'stage_name': None,
            'sg_task_id': self._extract_sg_task_id(fission_meta),
            'dorado_exception_reason': None,
            'dorado_exception_solution': None,
            'dorado_log_detail': None,
            'dorado_log_result': None,
            'dorado_log_label': None,
            'error_type': None,
            'fission_log_detail': None,
            'fission_log_result': None,
            'fission_log_label': None,
        }

        print(f"正在处理：{fission_meta['id']}")

        # 获取错误信息和状态
        error_message, message, stage_name, status_code = self.catch_error_by_fission(fission_meta)
        f_d_dict['running_status'] = status_code
        f_d_dict['stage_name'] = stage_name
        f_d_dict['fission_log_detail'] = str(error_message)

        # 根据不同状态码处理
        if status_code == "执行失败":
            self._handle_failure_status(f_d_dict, fission_meta, error_message, message)
        elif status_code == "等待调度":
            self._handle_pending_status(f_d_dict, fission_meta, error_message)
        else:
            print("未匹配到的状态")

        return f_d_dict

    def _extract_sg_task_id(self, fission_meta: Dict) -> str:
        """提取sg任务ID"""
        target_link = fission_meta.get('targetLink')
        return target_link.split('/')[-1] if target_link else "没有sg dorado 链接"

    def _handle_failure_status(self, f_d_dict: Dict, fission_meta: Dict,
                               error_message: Optional[str], message: str) -> None:
        """处理执行失败状态"""
        # 解析错误类型
        if error_message is not None:
            fission_log_result, fission_log_label = parse_fission_error_type(
                error_message, fission_meta, message)
        else:
            fission_log_result, fission_log_label = "未知错误", "未知错误"

        f_d_dict.update({
            'fission_log_result': fission_log_result,
            'fission_log_label': fission_log_label if f_d_dict['stage_name'] != '资源迁移' else "建表问题"
        })

        # 处理dorado日志
        if f_d_dict['sg_task_id'] != "没有sg dorado 链接":
            dorado_dic = self.catch_dorado_log(f_d_dict)
            if dorado_dic:
                self._update_with_dorado_data(f_d_dict, dorado_dic, fission_log_result, fission_log_label)
                return

        # 如果没有dorado数据，设置为fission错误
        f_d_dict['error_type'] = "fission_error"

        # 打标签
        if f_d_dict['fission_log_label'] is not None:
            print("暂时不需要打标签")
            self.fission_mark_tag(f_d_dict)

    def _handle_pending_status(self, f_d_dict: Dict, fission_meta: Dict, error_message: str) -> None:
        """处理等待调度状态"""
        print("checking")
        print(fission_meta['id'])
        print("checking")

        fission_log_result, fission_log_label = parse_fission_running_type(error_message)
        f_d_dict.update({
            'fission_log_result': fission_log_result,
            'fission_log_label': fission_log_label,
            'error_type': "fission_running"
        })

        # 处理资源迁移特殊情况
        if f_d_dict['stage_name'] == '资源迁移':
            f_d_dict['fission_log_label'] = "建表问题"

        # 处理dorado日志
        if f_d_dict['sg_task_id'] != "没有sg dorado 链接":
            dorado_dic = self.catch_dorado_log(f_d_dict)
            if dorado_dic:
                self._update_with_dorado_data(f_d_dict, dorado_dic, fission_log_result, fission_log_label)

    def _update_with_dorado_data(self, f_d_dict: Dict, dorado_dic: Dict,
                                 fission_log_result: str, fission_log_label: str) -> None:
        """用dorado数据更新字典"""
        f_d_dict.update(dorado_dic)
        f_d_dict['error_type'] = "dorado_error"
        f_d_dict['fission_log_result'] = fission_log_result

        # 处理标签优先级
        if f_d_dict['stage_name'] == '资源迁移':
            f_d_dict['fission_log_label'] = "建表问题"
        else:
            f_d_dict['fission_log_label'] = dorado_dic['dorado_log_label']
            # 如果dorado标签是未知错误但fission标签不是，则使用fission标签
            if f_d_dict['fission_log_label'] == "未知错误" and fission_log_label != "未知错误":
                f_d_dict['fission_log_label'] = fission_log_label


if __name__ == '__main__':

    client = DebugErrorCatch()

    # mapping_list = client.get_id_mapping()


    fission_meta= {'id': '105945210', 'migrationPlanId': 8429, 'migrationPlanName': 'GEC_Q3_DS_862_1733_2282_3597_0806', 'name': 'dm_ops_scenario_btm_traffic_order', 'targetLink': "https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304602664",'type': 'hsql'}

    # fission_meta= {'id': '106275251', 'migrationPlanId': 8430, 'migrationPlanName': 'GEC_Q3_DE_3377_0806', 'name': 'ods_s2s_ops_sf_solution_hi', 'targetLink': "https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304608471",'type': 'stream_channel_rocketmq_hive'}
    #104387442	8435	GEC_Q3_DE_Business_0806	app_prm_user_device_voucher_page_zone_day	https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304600700	hsql
    # fission_meta={'id': '105465896', 'migrationPlanId': 8432, 'migrationPlanName': 'GEC_Q3_DE_Comprehensive_0806', 'name': 'app_pnl_msm_exp_turn_exist_usr_replay_df', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304599945', 'type': 'hsql'}
    # fission_meta={'id': '104471300', 'migrationPlanId': 8432, 'migrationPlanName': 'GEC_Q3_DE_Comprehensive_0806', 'name': 'app_algo_room_author_filter_reason_hi', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304599753', 'type': 'hsql'}
    # fission_meta= {'id': '104387442', 'migrationPlanId': 8435, 'migrationPlanName': 'GEC_Q3_DE_Business_0806', 'name': 'app_prm_user_device_voucher_page_zone_day', 'targetLink': "https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304600700",'type': 'hsql'}
    # fission_meta= {'id': '105093893', 'migrationPlanId': 8429, 'migrationPlanName': 'GEC_Q3_DS_862_1733_2282_3597_0806', 'name': 'VN_PV_AOV_Uplift_Prediction_Result', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304605982','type': 'notebook'}
    fission_list=[]
    fission_list.append(fission_meta)

    # fission_meta= {'id': '105524627', 'migrationPlanId': 8432, 'migrationPlanName': 'GEC_Q3_DE_Comprehensive_0806', 'name': 'app_con_rec_live_room_filter_day_global', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304605968','type': 'global_hsql'}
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
    #
    # fission_list = client.get_fission_list()
    # for fission_meta in fission_list: # 103347779    105875832  105578636    105271295   105135594  103277163  105079404  105618163
    #     if fission_meta['id'] =="104471300":
    #         print(fission_meta)
            # client.catch_dorado_fission(fission_meta)



    # for fission_meta in fission_list: # 103347779    105875832  105578636    105271295   105135594  103277163  105079404  105618163
    #     if fission_meta['id'] =='105069496':
    #         print(fission_meta)
    #         client.catch_dorado_fission(fission_meta)

    # used_list = {'id', 'migrationPlanId', 'migrationPlanName', 'name', 'targetLink'}
    #
    # jobs = [
    #     (client.catch_dorado_fission, (i,), {})
    #     for i in fission_list
    # ]
    #
    # executor = BatchJobExecutor(
    #     max_workers=35,  # 对于IO密集型任务可适当增大
    #     batch_size=300  # 每1000个任务为一批
    # )
    #
    # try:
    #     # 执行任务并将结果写入数据库表
    #     executor.execute_and_save(
    #         jobs=jobs,
    #         result_table='fission_dorado_error_details4', # 目标表名
    #         truncate_before_insert = True
    #     )
    # except Exception as e:
    #     print(f"执行过程中发生错误: {str(e)}")
