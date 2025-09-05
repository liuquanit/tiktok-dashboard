import time

import requests


def post_with_retry(host, body, header, max_retries=3, retry_interval=10):
    """
    使用给定的host和body发起POST请求，并在失败时进行重试。

    参数:
    host (str): 请求的目标主机地址，包含协议和端口等，例如"https://example.com/api"
    body (dict): POST请求的请求体数据，以字典形式表示
    max_retries (int): 最大重试次数，默认值为3
    retry_interval (int): 每次重试的间隔时间（秒），默认值为5
    """
    retries = 0
    while retries < max_retries:
        try:
            response = requests.post(host, json=body,headers=header, timeout=60)
            response.raise_for_status()  # 如果响应状态码不是200系列，抛出异常
            return response
        except requests.RequestException as e:
            print(f"请求失败: {e}")
            retries += 1
            if retries < max_retries:
                print(f"正在进行第{retries + 1}次重试，等待 {retry_interval} 秒...")
                time.sleep(retry_interval)
            else:
                print("达到最大重试次数，放弃重试。")
    return None


def get_with_retry(host, params=None, header=None, max_retries=1, retry_interval=5):
    """
    使用给定的host和params发起GET请求，并在失败时进行重试。

    参数:
    host (str): 请求的目标主机地址，包含协议和端口等，例如"https://example.com/api"
    params (dict): GET请求的查询参数，以字典形式表示，默认为None
    header (dict): 请求头信息，以字典形式表示，默认为None
    max_retries (int): 最大重试次数，默认值为3
    retry_interval (int): 每次重试的间隔时间（秒），默认值为5
    """
    retries = 0
    while retries < max_retries:
        try:
            response = requests.get(host, params=params, headers=header)
            response.raise_for_status()  # 如果响应状态码不是200系列，抛出异常
            return response
        except requests.RequestException as e:
            print(f"请求失败: {e}")
            retries += 1
            if retries < max_retries:
                print(f"正在进行第{retries + 1}次重试，等待 {retry_interval} 秒...")
                time.sleep(retry_interval)
            else:
                print("达到最大重试次数，放弃重试。")
    return None


