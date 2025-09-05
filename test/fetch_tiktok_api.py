import requests
import json
from bs4 import BeautifulSoup

headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Accept-Language": "zh",
        "Origin": "https://cloud-i18n.bytedance.net",
        "Priority": "u=1, i",
        "Referer": "https://cloud-i18n.bytedance.net/",
        "Sec-Ch-Ua": "\"Not)A;Brand\";v=\"8\", \"Chromium\";v=\"138\", \"Google Chrome\";v=\"138\"",
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": "\"Windows\"",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "cross-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
        "X-Bcgw-Tenant-Id": "bytedance",
        "X-Bcgw-Vregion": "sg",
        # 关键认证信息 - JWT Token
        "X-Jwt-Token": "eyJhbGciOiJSUzI1NiIsImtpZCI6IiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJwYWFzLnBhc3Nwb3J0LmF1dGgiLCJleHAiOjE3NTUwNzM0NTksImlhdCI6MTc1NTA2OTc5OSwidXNlcm5hbWUiOiJ6aG9uZ3poZW5rYWkuYnZxaCIsInR5cGUiOiJwZXJzb25fYWNjb3VudCIsInJlZ2lvbiI6ImkxOG4iLCJ0cnVzdGVkIjp0cnVlLCJ1dWlkIjoiN2Q2MGM2MDQtMWFlOS00ZmI4LTg0ZTktNTgwN2JiNjU5NGZkIiwic2l0ZSI6ImkxOG4iLCJieXRlY2xvdWRfdGVuYW50X2lkIjoiYnl0ZWRhbmNlIiwiYnl0ZWNsb3VkX3RlbmFudF9pZF9vcmciOiJieXRlZGFuY2UiLCJzY29wZSI6ImJ5dGVkYW5jZSIsInNlcXVlbmNlIjoiUkQiLCJvcmdhbml6YXRpb24iOiJEYXRhLeaVsOaNruW5s-WPsC3ms5tUaWtUb2vmlbDmja5CUC1UaWtUb2siLCJ3b3JrX2NvdW50cnkiOiJDSE4iLCJhdmF0YXJfdXJsIjoiaHR0cHM6Ly9zMS1pbWZpbGUuZmVpc2h1Y2RuLmNvbS9zdGF0aWMtcmVzb3VyY2UvdjEvdjNfMDBvbV85YTIxM2VhMS1kNWIzLTQzMzQtOTMzZi0zYzhiZmYyM2JjZWd-P2ltYWdlX3NpemU9bm9vcFx1MDAyNmN1dF90eXBlPVx1MDAyNnF1YWxpdHk9XHUwMDI2Zm9ybWF0PXBuZ1x1MDAyNnN0aWNrZXJfZm9ybWF0PS53ZWJwIiwiZW1haWwiOiJ6aG9uZ3poZW5rYWkuYnZxaEBieXRlZGFuY2UuY29tIiwiZW1wbG95ZWVfaWQiOjY4MDIyODksIm5ld19lbXBsb3llZV9pZCI6NjgwMjI4OSwib2dfbGltaXQiOiJsaW1pdCJ9.cA9RI7xOpE0ySxmnmd_D7aicYQID-vhSJdfHQ0XkpnsqVA23ffd73XAlU56m9oRau3FdJiaL0Z7LsUx6Ygt7YVIPDzhXhHIY5HyclKiQjAqwVmyKw7jasEPc6KR63phNwIF4ABdR_LjJXcmmak1hBTpO4qgtjv535bkwJn2Tw_Q"    }


def fetch_tiktok_cloud_api():
            #"https://cloud-i18n.bytedance.net/megatron/jobs/application_1754894214997_1006184/sg?region=sg"
    # API请求地址
    url = "https://cloud.tiktok-row.net/api/v1/megatron_platform/api/v1/app/application_1754375468997_1779681"
    url = "https://cloud.tiktok-row.net/api/v1/megatron_platform/api/v1/app/application_1754894214997_1006184"
    # url="https://cloud-i18n.bytedance.net/megatron/jobs/application_1754375468997_2445224/sg?region=sg"
    # 请求头信息（从提供的详细信息中提取）


    try:
        # 发送GET请求
        response = requests.get(
            url,
            headers=headers,
            timeout=15,
            verify=True  # 验证SSL证书，生产环境建议开启
        )

        # 检查请求是否成功
        response.raise_for_status()

        # 解析JSON响应
        data = response.json()

        return {
            'status': 'success',
            'status_code': response.status_code,
            'headers': dict(response.headers),  # 响应头信息
            'data': data
        }

    except requests.exceptions.RequestException as e:
        # 处理请求异常
        error_details = {
            'status': 'error',
            'message': str(e)
        }

        # 尝试获取错误响应的详细信息
        if hasattr(e, 'response') and e.response is not None:
            error_details['status_code'] = e.response.status_code
            try:
                error_details['response_data'] = e.response.json()
            except:
                error_details['response_text'] = e.response.text

        return error_details

def catch_last_href_tag(result):
    print(result['data']['data'][0]['am_attempts_container_info'][0]['logsLink'])
    url = result['data']['data'][0]['am_attempts_container_info'][0]['logsLink']
    response = requests.get(
        url,
        headers=headers,
        timeout=15,
        verify=True  # 验证SSL证书，生产环境建议开启
    )
    soup = BeautifulSoup(response.text, 'html.parser')

    # 找到所有a标签，取最后一个
    a_tags = soup.find_all('a')
    if a_tags:
        last_a = a_tags[-1]
        last_href = last_a.get('href')
        print(f"最后一个a标签的href内容: {last_href}")
        return last_href
    else:
        print("页面中没有找到a标签")
        return None


if __name__ == "__main__":
    # 调用API获取数据
    result = fetch_tiktok_cloud_api()

    if result['status'] == 'success':
        hef_tag=catch_last_href_tag(result)
        print(hef_tag)
        url="https://megatron-sg.tiktok-row.net"+hef_tag.split('&start')[0]
        # url="https://megatron-sg.tiktok-row.net/v2/proxy/dc53-p23-t399-n045.byted.org:8092/container_fcbeaeda_e02_1754375468997_1779681_01_000001/default/syslog?file=syslog&pod_name=container_fcbeaeda_e02_1754375468997_1779681_01_000001"
        # url="https://megatron-sg.tiktok-row.net/v2/proxy/dc53-p5-t59-n013.byted.org:8092/container_cd8e7489_e3233_1754375468997_4303429_01_000001/default/syslog?file=syslog&pod_name=container_cd8e7489_e3233_1754375468997_4303429_01_000001"
        response=requests.get(
            url,
            headers=headers,
            timeout=15,
            verify=True )
        print(response.text)
        # 解析HTML
        soup = BeautifulSoup(response.text, 'html.parser')

        # 查找xmp标签
        xmp_tag = soup.find('xmp')

        # 提取并打印xmp标签内的内容
        if xmp_tag:
            xmp_content = xmp_tag.text.strip()
            print("提取到的xmp内容：")
            print(xmp_content)
        else:
            print("未找到xmp标签")