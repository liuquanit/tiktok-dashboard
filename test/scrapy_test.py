from impl.core import HttpClient
from impl.registry import get_handler
from common.utils import extract_keys
from impl.handlers import FissionApiV2TagListHandler

class Demo:
    def __init__(self):
        self.http = HttpClient()


    def test_connect(self,):
        tag_input = {"assetId": "105135594",
                     "sourceRegion": "US_EAST",
                     "targetRegion": "SINGAPORE_CENTRAL",
                     "businessLineId": 4}

        tag_list = get_handler("fission_api_v2_tag_list", http=self.http).process(tag_input)

        print(tag_list)

    def get_fission_list(self):
        used_list = ['id','migrationPlanId','migrationPlanName','name','targetLink','type']
        total_list=[]
        json_data = {"pageNo":1,"pageSize":20,"businessLineId":4,"filterByMyWorkItems":'false',"doradoTaskName":""}
        fission_list=get_handler("fission_api_v2_get_all_list_query",http=self.http).process(json_data)
        print(fission_list)
        exit()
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

if __name__ == '__main__':
    client = Demo()

    fission_meta = {'id': '105135594', 'migrationPlanId': 8429,
                    'migrationPlanName': 'GEC_Q3_DS_862_1733_2282_3597_0806',
                    'name': 'SEA_HLTI_category_price_assortment',
                    'targetLink': 'https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304603354'}
    client.test_connect()
    fission_list = client.get_fission_list()
    print(fission_list)



