from impl.core import HttpClient, BaseApiHandler
import requests
import json
from impl.registry import get_handler
from impl.handlers import LarkApiV2GetUserIdHandler

import time
import json
from impl.httpbase import HttpBase
import re
import requests
from pytz import timezone
import sys
import os

# 添加项目根目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

tz = timezone('Asia/Shanghai')
IS_PRINT = False


class LarkOffice:
    def __init__(self):
        self.http = HttpClient()

    # 获取tenant_access_token
    def get_tenant_access_token_from_server(self, app_id: str, app_secret: str):
        # url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        url = "https://open.larkoffice.com/open-apis/auth/v3/tenant_access_token/internal"
        payload = json.dumps({
            "app_id": app_id,
            "app_secret": app_secret
        })
        headers = {
            'Content-Type': 'application/json'
        }
        response = requests.request("POST", url, headers=headers, data=payload)
        if IS_PRINT:
            print(response.text)
        if response.status_code == 200:
            data = json.loads(response.content)
            if data['code'] == 0:
                # return data['tenant_access_token'], time.time() + data['expire']
                return data
            else:
                print('Bot message acquisition failed')
                # raise Exception('')...
        else:
            print('Bot message acquisition failed')
            # raise Exception('')...

    # 获取用户的user的openid
    def get_user_id(self, tenant_access_token: str, email):
        url = "https://open.larkoffice.com/open-apis/contact/v3/users/batch_get_id"
        payload = json.dumps({
            "emails": [email],
            "user_id_type": "user_id"
        })
        headers = {
            'Content-Type': 'application/json',
            'Authorization': tenant_access_token
        }
        response = requests.request("POST", url, headers=headers, data=payload)
        if IS_PRINT:
            print(response.text)
        if response.status_code == 200:
            data = json.loads(response.content)
            print(data)
            if data['code'] == 0:
                # return data['tenant_access_token'], time.time() + data['expire']
                return data
            else:
                print('Bot message acquisition failed')
                # raise Exception('')...
        else:
            print('Bot message acquisition failed')
            # raise Exception('')..

    # 发送消息
    def send_info(self, user_id: str, content: str, tenant_access_token: str):
        url = "https://fsopen.bytedance.net/open-apis/im/v1/messages?receive_id_type=open_id"
        payload = json.dumps({
            "content": "{\"text\":\"" + content + "\"}",
            "msg_type": "text",
            "receive_id": user_id,
        })
        headers = {
            'Content-Type': 'application/json',
            'Authorization': tenant_access_token
        }
        response = requests.request("POST", url, headers=headers, data=payload)
        print(response)
        if IS_PRINT:
            print(response.text)
        if response.status_code == 200:
            data = json.loads(response.content)
            print(content)
            if data['code'] == 0:
                # return data['tenant_access_token'], time.time() + data['expire']
                return data
            else:
                print('Bot message acquisition failed')
                # raise Exception('')...
        else:
            print('Bot message acquisition failed')
            # raise Exception('')..

    def start_task(self, owner: str, content: str):
        # 获取Token
        tenant_access_token_json = self.get_tenant_access_token_from_server("cli_a83bfa050077d013",
                                                                            "iLR8cstJsxN3S35aQI4gDengCP50SFQ7")
        tenant_access_token = "Bearer " + tenant_access_token_json["tenant_access_token"]
        print("获取Token:", tenant_access_token)
        # 获取user_id
        user_id_json = self.get_user_id(tenant_access_token, owner)
        user_id = user_id_json["data"]["user_list"][0]["user_id"]
        print("user_id:", user_id)
        print(user_id, tenant_access_token)
        self.send_info(user_id, content, tenant_access_token)


if __name__ == '__main__':
    Lark = LarkOffice()
    Lark.start_task("liuquan.upgx@bytedance.com",
                    "测试信息")
