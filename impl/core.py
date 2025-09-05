# core.py
import abc
import json
import logging
from typing import TypeVar, Generic, Dict
import requests
from typing import Any, Dict, Optional

from requests.adapters import HTTPAdapter
from urllib3 import Retry

from constant import *

T = TypeVar("T")


class HttpClient:
    """简单封装 requests，可扩展重试、超时、限流等"""

    # def __init__(self, endpoint,tool,timeout=5):

    def __init__(self, timeout=100):
        self.session = requests.Session()
        self.timeout = timeout
        # self.session.headers.update(endpoint+"_"+tool+"_headers")

    def request(self, method: str, url: str, json_body: dict) -> dict:
        self.session.headers.update(REQEST_HEADER)
        resp_json = {}

        try:
            if method.upper() == "GET":
                resp = self.session.request(method, url, params=json_body, timeout=self.timeout)
            elif method.upper() == "DELETE":
                resp = self.session.delete(url, timeout=self.timeout)
            else:  # POST, PUT, etc.
                retries = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
                self.session.mount("https://", HTTPAdapter(max_retries=retries))
                resp = self.session.post(url, json=json_body, timeout=self.timeout)
            resp.raise_for_status()
            resp_json = resp.json()
        except requests.exceptions.HTTPError as e:
            print(f"HTTP 错误：{e}")
            print("响应内容：", e.response.text)
        except requests.exceptions.RequestException as e:
            print(f"请求异常：{e}")

        return resp_json


class BaseApiHandler(Generic[T], metaclass=abc.ABCMeta):
    """模板方法：固定流程，前后置留给子类"""

    def __init__(self, http: HttpClient):
        self.http = http
        self.logger = logging.getLogger(self.__class__.__name__)

    def process(self, json_data: dict) -> T:
        """处理流程，带入 json_data"""
        self.logger.debug("开始处理 %s", self.__class__.__name__)
        params = self.pre_handle(json_data)
        raw = self.do_request(params)
        result = self.post_handle(raw, json_data) if raw else None

        self.logger.debug("结束处理 %s", self.__class__.__name__)
        return result

    @abc.abstractmethod
    def pre_handle(self, json_data) -> dict:
        """根据 input_data 准备请求参数 JSON"""

    def do_request(self, params: dict) -> dict:
        """统一发送 HTTP 请求"""
        return self.http.request(
            method=self.method,
            url=self.url,
            json_body=params,
        )

    @abc.abstractmethod
    def post_handle(self, raw: dict, json_data: dict) -> T:
        """解析响应并落库／写文件"""
        ...

    # 子类需要提供这两个属性
    @property
    @abc.abstractmethod
    def method(self) -> str: ...

    @property
    @abc.abstractmethod
    def url(self) -> str: ...


if __name__ == "__main__":
    method = "POST"
    url = "https://dataleap-va.tiktok-row.net/newmanta_i18n_api/v1/comparison/instance-list"
    json_data = {
        "limit": 10,
        "offset": 0,
        "query": 'ods_oec_alpha_test_user_df_va',  # "ecom.ods_oec_alpha_test_user_df_va",
        "is_myself": False,
        "business_date": []
    }
    client = HttpClient()
    raw = client.request(method, url, json_data)
    data = raw["data"]["instance_list"] if raw and raw["data"] and raw["data"]["instance_list"] else []
    last_instance = [i["id"] for i in data if
                     i["region_old"] == "va" and i["region_new"] == "sg" and i["operator"] == "chenxingzhao"]
    last_instance_id = sorted(last_instance)[-1] if last_instance else None
    print("last_instance_id:", last_instance_id)
