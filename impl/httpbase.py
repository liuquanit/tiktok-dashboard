import time
import requests
class HttpBase(object):
    def __init__(self):
        pass
    def make_header(self):
        return {
            'Content-Type': 'application/json;charset=UTF-8'
        }
    def http_get_origin(self, url: str, headers=None, retry=3):
        """
        未经加工的 HTTP GET。返回原始结果，封装了重试3次的逻辑
        :param url:
        :param headers:
        :param retry:
        :return:
        """
        if headers is None or len(headers) == 0:
            headers = self.make_header()
        rq = None
        for i in range(retry):
            rq = requests.request(method='GET', url=url, headers=headers)
            if rq.status_code == 200:
                return rq
            time.sleep(0.3 * retry + 0.3)
        return rq
    def http_put_origin(self, url: str, payloads=None, headers=None, retry=3):
        """
        未经加工的 HTTP PUT。返回原始结果，封装了重试3次的逻辑
        :param url:
        :param headers:
        :param retry:
        :return:
        """
        if headers is None or len(headers) == 0:
            headers = self.make_header()
        rq = None
        for i in range(retry):
            rq = requests.request(method='PUT', url=url, data=payloads, headers=headers)
            if rq.status_code == 200:
                return rq
            time.sleep(0.3 * retry + 0.3)
        return rq
    def http_put(self, url: str, payloads=None, headers=None, retry=3, print_msg=False):
        """
        返回成功 HTTP PUT 的 JSON
        :param payloads:
        :param url:
        :param headers:
        :param retry:
        :param print_msg:
        :return:
        """
        if headers is None or len(headers) == 0:
            headers = self.make_header()
        rq = self.http_put_origin(url, payloads, headers, retry)
        if rq.status_code == 200:
            return rq.json()
        if print_msg:
            print(rq.text)
        return None
    def http_get(self, url: str, headers=None, retry=3, print_msg=False):
        """
        返回成功 HTTP GET 的 JSON
        :param url:
        :param headers:
        :param retry:
        :param print_msg:
        :return:
        """
        if headers is None or len(headers) == 0:
            headers = self.make_header()
        rq = self.http_get_origin(url, headers, retry)
        if rq.status_code == 200:
            return rq.json()
        if print_msg:
            print(rq.text)
        return None
    def http_post(self, url: str, payloads, headers=None, retry=3, print_msg=False):
        if headers is None or len(headers) == 0:
            headers = self.make_header()
        rq = None
        for i in range(retry):
            rq = requests.request(method='POST', url=url, headers=headers, data=payloads)
            if rq.status_code == 200:
                return rq.json()
            time.sleep(0.3 * retry + 0.3)
        if print_msg:
            print(rq.text)
        return None