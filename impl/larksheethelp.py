import time
import json
import re
import requests
from pytz import timezone
import sys
import os
# 添加项目根目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from httpbase import HttpBase

tz = timezone('Asia/Shanghai')
IS_PRINT = False


# 装饰器，用于统计函数运行时长
def timer(fn):
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = fn(*args, **kwargs)
        end_time = time.time()
        if IS_PRINT:
            print(f"函数 {fn.__name__} 运行时间: {end_time - start_time} 秒")
        return result

    return wrapper


def parse_address(addr):
    """将'A1'格式地址转换为(行号, 列号)元组"""
    match = re.match(r"^([A-Za-z]+)(\d+)$", addr)
    if not match:
        raise ValueError(f"Invalid address format: {addr}")
    col_str, row_str = match.groups()
    return int(row_str), letters_to_number(col_str)


def to_address(row, col):
    """将数字行列转换为'A1'格式地址"""
    return f"{number_to_letters(col)}{row}"


def letters_to_number(letters):
    """字母列标转数字（A->1, Z->26, AA->27）"""
    num = 0
    for c in letters.upper():
        num = num * 26 + (ord(c) - ord('A') + 1)
    return num


def number_to_letters(n):
    """数字转字母列标（原问题的实现）"""
    chars = []
    while n > 0:
        n -= 1
        chars.append(chr(n % 26 + ord('A')))
        n = n // 26
    return ''.join(reversed(chars))


class LarkHelper(HttpBase):
    def __init__(self, app_id, app_secret, tenant_access_token=None, tenant_access_token_expire=None):
        super().__init__()
        self.app_id = app_id
        self.app_secret = app_secret
        if tenant_access_token is None or tenant_access_token_expire is None:
            self.tenant_access_token, self.tenant_access_token_expire = self.__get_tenant_access_token_from_server__(
                self.app_id, self.app_secret)
        else:
            self.tenant_access_token = tenant_access_token
            self.tenant_access_token_expire = tenant_access_token_expire

    def make_header(self):
        return {
            'Authorization': 'Bearer ' + self.get_tenant_access_token()
        }

    # this cell is to get tenant access token to be identified as a bot
    @timer
    def __get_tenant_access_token_from_server__(self, app_id: str, app_secret: str):
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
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
                return data['tenant_access_token'], time.time() + data['expire']
            else:
                print('Bot message acquisition failed')
                # raise Exception('')...
        else:
            print('Bot message acquisition failed')
            # raise Exception('')...

    def update_token(self):
        # 若 token 还有 100s 过期，则先刷新 token
        if time.time() > self.tenant_access_token_expire - 100:
            self.tenant_access_token, self.tenant_access_token_expire = self.__get_tenant_access_token_from_server__(
                self.app_id, self.app_secret)

    def get_tenant_access_token(self):
        self.update_token()
        return self.tenant_access_token

    # 获取飞书表格的元数据
    @timer
    def get_lks_meta(self, lks_token: str, sht_id: str):
        url = "".join(["https://open.feishu.cn/open-apis/sheets/v3/spreadsheets/", lks_token, "/sheets/", sht_id])
        payload = ''
        headers = self.make_header()
        response = requests.request("GET", url, headers=headers, data=payload)
        print(response.text)
        data = json.loads(response.text)
        return data['data']['sheet']['grid_properties']

    # 获取数据
    @timer
    def get_data(self, lks_token: str, sht_id: str, left_range: str, right_range: str) -> list:
        """
        获取对应 larksheet 的数据，给定 range 范围。例如 A1:B10.
        :param lks_token: 飞书浏览器链接路径 sheets/{lks_token}?sheet={sht_id}
        :param sht_id: 飞书浏览器链接路径 sheets/{lks_token}?sheet={sht_id}
        :param left_range: 表格范围为 A1:B10, left_range 为 A1
        :param right_range: 表格范围为 A1:B10, right_range 为 B10
        :return: 返回对应数据
        """
        # 使用的是路径参数，因此把需要的参数拼起来 接口文档读取单个范围 - 服务端 API - 开发文档 - 飞书开放平台
        url = "".join(
            ['https://open.feishu.cn/open-apis/sheets/v2/spreadsheets/', lks_token, '/values/', sht_id, '!', left_range,
             ':', right_range])
        # 这个接口参数不是必须的
        payload = ''
        headers = self.make_header()
        # 通过 requests 包发请求获取对应数据
        response = requests.request("GET", url, headers=headers, data=payload)
        resp = json.loads(response.text)
        #print(resp)
        return resp['data']['valueRange']['values']

    @timer
    def get_plain_data(self, lks_token: str, sht_id: str, left_range: str, right_range: str) -> list:
        """
        获取对应 larksheet 的数据, 如有公式, 只获取值, 给定 range 范围。例如 A1:B10.
        :param lks_token: 飞书浏览器链接路径 sheets/{lks_token}?sheet={sht_id}
        :param sht_id: 飞书浏览器链接路径 sheets/{lks_token}?sheet={sht_id}
        :param left_range: 表格范围为 A1:B10, left_range 为 A1
        :param right_range: 表格范围为 A1:B10, right_range 为 B10
        :return: 返回对应数据
        """
        # 使用的是路径参数，因此把需要的参数拼起来 接口文档读取单个范围 - 服务端 API - 开发文档 - 飞书开放平台
        url = f'https://fsopen.bytedance.net/open-apis/sheets/v3/spreadsheets/{lks_token}/sheets/{sht_id}/values/batch_get_plain'
        read_range = f'{sht_id}!{left_range}:{right_range}'
        payload = json.dumps({
            'ranges': [read_range]
        })
        headers = self.make_header()
        headers['Content-Type'] = 'application/json'
        resp = self.http_post(url, payload, headers=headers)
        # 通过 requests 包发请求获取对应数据
        if resp is not None:
            return resp['data']['value_ranges'][0]['values']
        else:
            return []

    @timer
    def overwrite_larksheet_data(self, lks_token: str, sht_id: str, data: list, left_range: str, right_range: str):
        # 使用的是路径参数，因此把需要的参数拼起来 接口文档 URL_ADDRESS
        url = "".join(['https://open.larkoffice.com/open-apis/sheets/v2/spreadsheets/', lks_token, '/values/'])
        payload = json.dumps({
            "valueRange": {
                "range": "".join([sht_id, '!', left_range, ':', right_range]),
                "values": data
            }
        })
        headers = self.make_header()
        response = requests.request("PUT", url, headers=headers, data=payload)
        resp = json.loads(response.text)
        print(resp)
        return resp['code']
    

    

    @timer
    def overwrite_data_batch(self, lks_token: str, sht_id: str, data: list, left_range: str, right_range: str, batch_size=3000):
        """
        批量写入 lark sheet。当前单次接口调用最多写入 5000 行/列，因此需要手工分页。
        该 api 主要通过拆分 left_range, right_range 然后批量调用 overwrite_larksheet_data 来实现
        :param lks_token: 要写入的 Larksheet Token
        :param sht_id: 要写入的 SHEET ID
        :param data: 二维数组，形状和传入的 left_range, right_range 相同
        :param left_range: 待写入矩形区域的左上角格子，如 A1
        :param right_range: 待写入矩形区域的右下角格子，如 D3
        :return: 无
        """
        # 空数据无需处理
        if not data or len(data) == 0 or len(data[0]) == 0:
            return
        # 解析坐标
        start_row, start_col = parse_address(left_range)
        end_row, end_col = parse_address(right_range)

        # 计算数据维度
        rows = end_row - start_row + 1
        cols = end_col - start_col + 1

        # 验证数据形状
        if len(data) != rows or (rows > 0 and len(data[0]) != cols):
            raise ValueError(f"Data shape {len(data)}x{len(data[0]) if data else 0} "
                             f"not match range {rows}x{cols}")

        # 检查列数限制
        if cols > batch_size:
            raise ValueError(f"列数 {cols} 超过批量限制 {batch_size}")

        # 计算批次参数
        batch_rows = batch_size // cols  # 每批行数
        total_batches = (rows + batch_rows - 1) // batch_rows  # 总批次数
        print(f"batch_rows:{batch_rows},total_batches:{total_batches}")
        # 分批写入
        for i in range(total_batches):
            # 计算当前批次的行范围
            batch_start = i * batch_rows
            batch_end = min((i + 1) * batch_rows, rows)

            # 生成新坐标
            new_start_row = start_row + batch_start
            new_end_row = start_row + batch_end - 1
            new_left = to_address(new_start_row, start_col)
            new_right = to_address(new_end_row, end_col)

            # 切割数据并写入
            batch_data = data[batch_start:batch_end]

            # 调用原始API
            time.sleep(1)
            self.overwrite_larksheet_data(lks_token, sht_id, data=batch_data, left_range=new_left, right_range=new_right)
            print('invoke batch')

    @timer
    def copy_larksheet_data(self, lks_token: str, sht_id: str, title: str):
        # 拷贝一个sheet页
        # curl -i -X POST
        # 'https://fsopen.bytedance.net/open-apis/sheets/v3/spreadsheets/:spreadsheet_token/sheets/:sheet_id/copy'
        url = "".join(
            ['https://fsopen.bytedance.net/open-apis/sheets/v3/spreadsheets/', lks_token, '/sheets/', sht_id,
             '/copy'])

        headers = {
            'Authorization': 'Bearer ' + self.get_tenant_access_token(),
            'Content-Type': '"application/json; charset=utf-8"'
        }
        # json_str = "{\"index\":0,\"title\":\"abc\"}"
        payload = json.dumps({
            "index": 0,
            "title": title
        })

        print(payload)
        response = requests.request("POST", url, headers=headers, data=payload)
        resp = json.loads(response.text)
        print(resp['code'])
        return resp

    @timer
    def get_lark_open_id(self, email: []):
        url = 'https://open.larkoffice.com/open-apis/contact/v3/users/batch_get_id'
        payload = json.dumps({
            "emails": email
        })
        headers = {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer ' + self.get_tenant_access_token()  # tn_accs_token
        }
        response = requests.request("POST", url, headers=headers, data=payload)
        print(response.text)
        if response.status_code != 200 or response.json()['code'] != 0:
            return []
        return response.json()['data']['user_list']
    
    def find_lark_with_id(self, index_id: int,search_id_range: str,lks_token: str, sht_id: str):
        # 只支持精确查找
        url = "".join(['https://open.larkoffice.com/open-apis/sheets/v3/spreadsheets/',lks_token,'/sheets/',sht_id,'/find'])
        payload = json.dumps({
            "find_condition": {
                "range":  f'{sht_id}!{search_id_range}',
                "match_case": True,
                "match_entire_cell": False,
                "search_by_regex": False,
                "include_formulas": False
            },
            "find": index_id
        })
        headers = headers = {
            'Content-Type': 'application/json; charset=utf-8',
            'Authorization': 'Bearer ' + self.get_tenant_access_token()  # tn_accs_token
        }
        print(url)
        response = requests.request("POST", url, headers=headers, data=payload)
        resp = json.loads(response.text)
        print(resp)
        return resp['data']['find_result']['matched_cells']

    @timer
    def get_lark_open_id_map(self, emails: []):
        # 获取对应邮箱的 open_id。返回 {email: open_id} 的映射
        user_list = self.get_lark_open_id(emails)
        map_ = {}
        for item in user_list:
            map_[item['email']] = item['user_id']
        return map_

    @timer
    def get_lark_open_id_list(self, emails: []):
        # 获取对应邮箱的 open_id。不一定按顺序
        map_ = self.get_lark_open_id_map(emails)
        open_id_list = []
        for key in map_.keys():
            open_id_list.append(map_[key])
        return open_id_list

    @timer
    def buzz(self, message_id: str, open_ids: list, buzz_type='app'):
        """
        加急信息给对应的用户，采取 buzz_type 的加急方式

        :param message_id: 需要加急的 message_id
        :param open_ids: 需要加急的用户的 open_id
        :param buzz_type: 加急类型：app/sms/phone
        :return: 无
        """
        if buzz_type == 'app':
            url = f'https://open.larkoffice.com/open-apis/im/v1/messages/{message_id}/urgent_app?user_id_type=open_id'
        elif buzz_type == 'sms':
            url = f'https://open.larkoffice.com/open-apis/im/v1/messages/{message_id}/urgent_sms?user_id_type=open_id'
        elif buzz_type == 'phone':
            url = f'https://open.larkoffice.com/open-apis/im/v1/messages/{message_id}/urgent_phone?user_id_type=open_id'
        else:
            return
        payload = json.dumps({
            'user_id_list': open_ids
        })
        headers = {
            'Content-Type': 'application/json;charset=utf-8',
            'Authorization': 'Bearer ' + self.get_tenant_access_token()
        }
        result = requests.patch(url=url, headers=headers, data=payload)
        print(result.text)

    @timer
    def send_card(self, card: dict, receive_id: str, receive_type='email'):
        url = 'https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type={}'.format(receive_type)
        payload = json.dumps({
            "receive_id": receive_id,
            "content": json.dumps(card),  # 必须先 dump 一次否则无法解析。
            "msg_type": "interactive"
        })
        headers = {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer ' + self.get_tenant_access_token()  # tn_accs_token
        }
        # get respond
        response = requests.request("POST", url, headers=headers, data=payload)
        if response.status_code == 200:
            return response.json()
        else:
            print(response.status_code)
            print(response.text)
            return {'response_text': response.text}

    @timer
    def send_card_and_buzz(self, card: dict, receive_id: str, receive_type='email', buzz_type='app', buzz_emails=None):
        """
        发送消息卡片给 receive_id 对应的人/群组，并根据 buzz_type 可选加急 buzz_emails 里的人.

        :param card:消息卡片。类型为 dict，具体格式可见官网.
        :param receive_id: 对应接收人的 id.
        :param receive_type: email, chat_id, open_id, user_id.
        :param buzz_type: 加急类型，app/sms/phone.
        :param buzz_emails: 加急人的邮箱.
        :return: :class:`Response <requests.Response>` object 返回发送卡片的 response.
        :rtype: requests.Response
        """
        # 发送消息
        if buzz_emails is None:
            buzz_emails = []
        send_respond = self.send_card(card, receive_id, receive_type)
        if send_respond['code'] == 0:
            message_id = send_respond['data']['message_id']
        else:
            return send_respond
        # 若 receive_type 为邮箱 或者 open_id，则是加急给发送人
        if receive_type == 'email' or receive_type == 'open_id':
            open_id = self.get_lark_open_id([receive_id])[0]['user_id'] if receive_type == 'email' else receive_id
            # 发送加急消息
            self.buzz(message_id, [open_id], buzz_type=buzz_type)
            return send_respond
        elif receive_type == 'chat_id' and buzz_emails is not None and len(buzz_emails) > 0:
            # 若传入的是 chat_id，则需要用到参数
            buzz_open_id_list = self.get_lark_open_id_list(buzz_emails)
            self.buzz(message_id, buzz_open_id_list, buzz_type=buzz_type)
        return send_respond


# 定义默认的 larkbot helper
default_lark_helper = LarkHelper(app_id='cli_a2aa33382979d00b', app_secret='xCE1Vh9YoPeB46WRih41WhKGVuaAuFzR')

if __name__ == '__main__':
    # data = default_lark_helper.get_plain_data(
    #     lks_token='G6lrsfl5xhNxFXthIMpcjw40nhh', sht_id='XAs2FZ', left_range='A2', right_range='R10'
    # )
    # print(data)
    default_lark_helper.overwrite_data_batch(
        lks_token='RLMLs5eO1h3VegtyrZ9cX6BpnIb',
        sht_id='mgKPNS',
        data=[[1, 2], [3, 4], [5, 6], [7, 8], [9, 10], [11, 12]],
        left_range='C4',
        right_range='D9',
        batch_size=100
    )