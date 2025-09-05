from typing import List

from common.utils import extract_keys, format_fields_from_dict, flatten_nested_list
from constant import status_mapping
from excel.save_to_excel import save_dict_list_to_excel_strict_order, save_dict_to_excel_strict_order
from impl.core import HttpClient
from impl.registry import get_handler
from impl.handlers import MantaApiV2ComparisonListHandler
from impl.handlers import MantaApiV2ComparisonResultOverviewHandler
from impl.handlers import MantaApiV2ComparisonResultInfoHandler
from impl.handlers import MantaApiV2ComparisonLogInfoHandler
from mysql.mysql_insert import insert_dict_list_to_mysql
from mysql.pymysql_dict_inserter import insert_dict_list


def beautify_json(result_detail)->List[dict]:
    new_result_detail = []
    if  result_detail is not None and len(result_detail['field_detail_res'])>0 :
        for field_dic in result_detail['field_detail_res']:
            new_dic= {}
            new_dic['column_a_b'] = field_dic['column_old'] +"/"+field_dic['column_new']
            new_dic['type_a_b'] = field_dic['column_type_old'] +"/"+field_dic['column_type_new']
            new_dic['diff_value']="不等行数:"+field_dic['diff_details']['absolute_equal_num']
            new_dic['diff_percent']=field_dic['diff_details']['absolute_equal_perc']
            new_result_detail.append(new_dic)
        return new_result_detail
    else:
        error_dic = {}
        error_dic['column_a_b'] = ""
        error_dic['type_a_b'] = ""
        error_dic['diff_value'] = ""
        error_dic['diff_percent'] = ""
        new_result_detail.append(error_dic)
        return new_result_detail
class MantaCompareClient:
    def __init__(self):
        self.http = HttpClient(timeout=10)



    def get_all_manta_list(self):
        total_list=[]
        json_data={"limit":50,"offset":0,"query":"","is_myself":'false',
                   "business_date":["20250814","20250814"]}

        manta_compare_list=get_handler("manta_api_v2_comparison_list_query",self.http).process(json_data)
        total_list.extend(manta_compare_list['data']['instance_list'])
        total_size=manta_compare_list['data']['total']
        while json_data['offset'] +json_data['limit'] < int(total_size):
            json_data['offset']=json_data['offset'] +json_data['limit']
            manta_compare_list = get_handler("manta_api_v2_comparison_list_query", self.http).process(json_data)
            total_list.extend(manta_compare_list['data']['instance_list'])

        print(len(total_list))
        return total_list


    def get_single_manta_compare_details(self,task:dict):
        json_data = {"task_id": task['id']}
        print(json_data.get('task_id'))
        result_overview,result_detail = get_handler("manta_api_v2_comparison_result_overview_query", self.http).process(json_data)
        if result_overview:
            formated_str=format_fields_from_dict(result_overview)
            print(formated_str)
            task['result_overview']=formated_str
        else:
            task['result_overview']=""

        compare_detail_list=beautify_json(result_detail)
        task['compare_detail_list']=compare_detail_list


        result_info=get_handler("manta_api_v2_comparison_result_info_query",self.http).process(json_data)
        # task['result_info']=result_info
        # print(task)
        log_info =get_handler("manta_api_v2_comparison_result_log_query",self.http).process(json_data)
        print(log_info)
        task['error_detail']=str(log_info.get('error_list',[]))
        task['exec_detail']=str(log_info.get('tracking_url',[]))
        task['log_detail']=log_info.get('detail_log')

        if task['comparison_type']=='table':
            task['source_a']=f"A: {task['db_name_old']}.{task['tb_name_old']}"
            task['source_b']=f"B: {task['db_name_new']}.{task['tb_name_new']}"
            task['compare_partition']=f"A {task['partition_name_old']} \n B : {task['partition_name_new']}"
        elif task['comparison_type']=='sql':
            task['source_a']=f"A: {task['sql_alias_old']}"
            task['source_b']=f"B: {task['sql_alias_new']}"
            task['compare_partition']=''
        # 运行失败 4  提交失败  6  运行成功 3  运行中  2
        task['status']=status_mapping.get(task['status'])
        used_list=['id','comparison_type','namespace','source_a','source_b','compare_partition','operator','schedule_type','create_time','status','result_overview','error_detail','exec_detail','log_detail','compare_detail_list']
        used_dic = extract_keys(task, used_list)
        print(used_dic)
        return  used_dic

if __name__ == '__main__':
    mantaClient=MantaCompareClient()

    total_list=mantaClient.get_all_manta_list()

    res_list=[]
    for task in total_list:
        res_list.append(mantaClient.get_single_manta_compare_details(task))

    flattern_list=flatten_nested_list(res_list, 'compare_detail_list')
    print(flattern_list)

    # 保存到excel
    save_dict_to_excel_strict_order(
        sheet_name="20250814",
        data_str_list=flattern_list,
        excel_path="D://work//Manta_compare_3.xlsx"
    )

    # 保存到mysql
    insert_dict_list("manta_compare_result", flattern_list)



