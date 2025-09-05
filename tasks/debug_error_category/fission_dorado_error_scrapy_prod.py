from typing import List

from flask import redirect

from common.utils import extract_keys
from constant import VA_TASK_LIST_ALL, ID_MAPPING_QUERY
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
from log_extract.ExtractUtil import error_class, parse_fission_error_type
from mysql.batch_job_mysql import BatchJobExecutor

from impl.handlers import FISSIONApiV2GetAllListHandler
from mysql.mysql_query import MySQLClient
from utils.http_request_helper import get_real_url, get_yarn_log


class DebugErrorCatch:
    def __init__(self):
        self.http= HttpClient()

    def get_fission_list(self):
        used_list = ['id','migrationPlanId','migrationPlanName','name','targetLink','type']
        total_list=[]
        json_data = {"pageNo":1,"pageSize":20,"businessLineId":4,"filterByMyWorkItems":'false',"doradoTaskName":""}
        fission_list=get_handler("fission_api_v2_get_all_list_query",http=self.http).process(json_data)
        for va_sg_task in fission_list['data']['list']:
            total_list.append(extract_keys(va_sg_task['asset'],used_list))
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
                    need_dic['dorado_log_detail']=log_detail
                    need_dic['dorado_log_result'],need_dic['dorado_log_label']=None,None

            return need_dic

    def catch_error_by_fission(self,fission_asset:dict):
        error_message=None
        stage_name=None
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

        return error_message,stage_name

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

    def catch_dorado_fission(self,fission_meta):
        f_d_dict={}
        error_message,stage_name=self.catch_error_by_fission(fission_meta)
        if error_message is not None:
            fission_log_result,fission_log_label=parse_fission_error_type(error_message,fission_meta)
            f_d_dict['va_task_id']=fission_meta['id']
            f_d_dict['task_name']=fission_meta['name']
            f_d_dict['stage_name']=stage_name
            if fission_meta['targetLink'] is not None:
                f_d_dict['sg_task_id']=fission_meta['targetLink'].split('/')[-1]
                dorado_dic=self.catch_dorado_log(f_d_dict)
                if dorado_dic:
                    f_d_dict.update(dorado_dic)
                    f_d_dict['error_type']="dorado_error"
                    f_d_dict['fission_log_detail']=error_message
                    f_d_dict['fission_log_result']=fission_log_result
                    f_d_dict['fission_log_label']=dorado_dic['dorado_log_label']

                else:
                    f_d_dict['dorado_exception_reason']=None
                    f_d_dict['dorado_exception_solution']=None
                    f_d_dict['dorado_log_detail']=None
                    f_d_dict['dorado_log_result']=None
                    f_d_dict['dorado_log_label']=None

                    f_d_dict['error_type']="fission_error"
                    f_d_dict['fission_log_detail']=error_message
                    f_d_dict['fission_log_result']=fission_log_result
                    f_d_dict['fission_log_label']=fission_log_label if f_d_dict['stage_name']!='资源迁移' else "建表问题"

            else:
                f_d_dict['sg_task_id']="没有sg dorado 链接"
                f_d_dict['dorado_exception_reason'] = None
                f_d_dict['dorado_exception_solution'] = None
                f_d_dict['dorado_log_detail'] = None
                f_d_dict['dorado_log_result'] = None
                f_d_dict['dorado_log_label'] = None
                f_d_dict['error_type'] = "fission_error"
                f_d_dict['fission_log_detail'] = error_message
                f_d_dict['fission_log_result'] = fission_log_result
                f_d_dict['fission_log_label'] = fission_log_label
            print(f_d_dict)
            return f_d_dict
        else:
            print()

if __name__ == '__main__':

    client = DebugErrorCatch()

    mapping_list=client.get_id_mapping()
    # fission_meta= {'id': '105044444', 'migrationPlanId': 8429, 'migrationPlanName': 'GEC_Q3_DS_862_1733_2282_3597_0806', 'name': 'UK商品诊断数据集2', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304603362'}


    fission_meta={'id': '105578636', 'migrationPlanId': 8429, 'migrationPlanName': 'GEC_Q3_DS_862_1733_2282_3597_0806', 'name': 'SEA_HLTI_category_price_assortment', 'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304603354'}
    # client.catch_dorado_fission(fission_meta)

    fission_list = client.get_fission_list()
    for fission_meta in fission_list: # 103347779    105875832
        if fission_meta['id'] =='105578636':
            print(fission_meta)
            client.catch_dorado_fission(fission_meta)

    # used_list = {'id', 'migrationPlanId', 'migrationPlanName', 'name', 'targetLink'}

    # jobs = [
    #     (client.catch_dorado_fission, (i,), {})
    #     for i in fission_list
    # ]
    #
    # executor = BatchJobExecutor(
    #     max_workers=20,  # 对于IO密集型任务可适当增大
    #     batch_size=400  # 每1000个任务为一批
    # )
    #
    # try:
    #     # 执行任务并将结果写入数据库表
    #     executor.execute_and_save(
    #         jobs=jobs,
    #         result_table='fission_dorado_error_details_test3', # 目标表名
    #         truncate_before_insert = True
    #     )
    # except Exception as e:
    #     print(f"执行过程中发生错误: {str(e)}")
