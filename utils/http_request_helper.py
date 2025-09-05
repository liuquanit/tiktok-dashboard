
import requests
import re

from bs4 import BeautifulSoup

from constant import REQEST_HEADER
headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Accept-Language": "zh",
        "Origin": "https://cloud-i18n.bytedance.net",
        "Priority": "u=1, i",
        "Referer": "https://cloud-i18n.bytedance.net/",
        "Sec-Ch-Ua": "\"Not)A;Brand\";v=\"99\", \"Chromium\";v=\"139\", \"Google Chrome\";v=\"139\"",
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": "\"Windows\"",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "cross-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
        "X-Bcgw-Tenant-Id": "bytedance",
        "X-Bcgw-Vregion": "sg",
        # 关键认证信息 - JWT Token
        "x-jwt-token": "eyJhbGciOiJSUzI1NiIsImtpZCI6IiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJwYWFzLnBhc3Nwb3J0LmF1dGgiLCJleHAiOjE3NTYwMjIwNjMsImlhdCI6MTc1NjAxODQwMywidXNlcm5hbWUiOiJsaXVxdWFuLnVwZ3giLCJ0eXBlIjoicGVyc29uX2FjY291bnQiLCJyZWdpb24iOiJpMThuIiwidHJ1c3RlZCI6dHJ1ZSwidXVpZCI6IjM0Njk5MDRhLTBjYjEtNDhhZC05NjEyLTI0OTRlODA4MDBhMyIsInNpdGUiOiJpMThuIiwiYnl0ZWNsb3VkX3RlbmFudF9pZCI6ImJ5dGVkYW5jZSIsImJ5dGVjbG91ZF90ZW5hbnRfaWRfb3JnIjoiYnl0ZWRhbmNlIiwic2NvcGUiOiJieXRlZGFuY2UiLCJzZXF1ZW5jZSI6IlJEIiwib3JnYW5pemF0aW9uIjoiRGF0YS3mlbDmja7lubPlj7At5rObVGlrVG9r5pWw5o2uQlAtVGlrVG9rIiwid29ya19jb3VudHJ5IjoiQ0hOIiwiYXZhdGFyX3VybCI6Imh0dHBzOi8vczEtaW1maWxlLmZlaXNodWNkbi5jb20vc3RhdGljLXJlc291cmNlL3YxL3YzXzAwcDlfZTllOWJhOTktZTA0MC00NTAyLTgzNDItYWZjYjQ3NGU1N2Rnfj9pbWFnZV9zaXplPW5vb3BcdTAwMjZjdXRfdHlwZT1cdTAwMjZxdWFsaXR5PVx1MDAyNmZvcm1hdD1wbmdcdTAwMjZzdGlja2VyX2Zvcm1hdD0ud2VicCIsImVtYWlsIjoibGl1cXVhbi51cGd4QGJ5dGVkYW5jZS5jb20iLCJlbXBsb3llZV9pZCI6NzMwNzk1MCwibmV3X2VtcGxveWVlX2lkIjo3MzA3OTUwLCJvZ19saW1pdCI6ImxpbWl0In0.nK7p1aclpyMUdORjPg2WfreRtyrjgiWVNlHYKpORYKOC2Uy_lflXXGxhhiqbjozPW3BkZOJaMzTwRZHEMPPosBuI_QGVvipiVXgQW5zJY8rvErIsBSW4-PRTcbmzUSthW7LCYafSNPjiI1fMZdvN_9DIyTP-ogCHUIy-9WmhmPc"
}
def va_get_ddl(dbname, table_name, headers):
    # Define the base URL
    url = "https://dataleap-va.tiktok-row.net/new_coralng_va_rcp_api/v2/bridge/hive/ddl"
    # Define the query parameters
    params = {
        'cid': '1',
        'dbName': dbname,
        'tableName': table_name,
        'cluster': 'default'
    }
    # Specify the request headers
    # Send the GET request
    response = requests.get(url, headers=headers, params=params)
    return response.json()['data']

def get_real_url(sg_task_id):
    redirect_url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/{}".format(sg_task_id)

    # 禁用重定向，手动追踪每一步
    response = requests.get(redirect_url,headers=REQEST_HEADER, allow_redirects=False)
    if response.status_code in [301, 302, 307, 308]:  # 常见重定向状态码
        redirect_url = response.headers.get('Location')
        # 递归追踪直到无重定向
        return get_real_url(redirect_url) if redirect_url else redirect_url
    elif response.status_code in [500]:
        return redirect_url
        # 无重定向时，当前URL即为真实地址
    else:
        return redirect_url.split("project=sg_")[1]

def extract_application_id(url):
    # 正则模式：匹配以application_开头，后跟数字和下划线的ID
    pattern = r'application_\d+_\d+'
    match = re.search(pattern, url)
    if match:
        return match.group()
    else:
        return None

def fetch_tiktok_cloud_api(application_id):
    url = "https://cloud.tiktok-row.net/api/v1/megatron_platform/api/v1/app/{}".format(application_id)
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


def get_yarn_log(application_url):
    # application_url="https://cloud-i18n.bytedance.net/megatron/jobs/application_1754894214997_1006184/sg?region/sg"
    application_id=extract_application_id(application_url)
    if application_id:
        result=fetch_tiktok_cloud_api(application_id)
        if result['status'] == 'success':
            hef_tag = catch_last_href_tag(result)
            print(hef_tag)
            if hef_tag:
                url = "https://megatron-sg.tiktok-row.net" + hef_tag.split('&start')[0]
                response = requests.get(
                    url,
                    headers=headers,
                    timeout=15,
                    verify=True)
                # print(response.text)
                # 解析HTML
                soup = BeautifulSoup(response.text, 'html.parser')

                # 查找xmp标签
                xmp_tag = soup.find('xmp')

                # 提取并打印xmp标签内的内容
                if xmp_tag:
                    xmp_content = xmp_tag.text.strip()
                    print("提取到的xmp内容：")
                    # print(xmp_content)
                    return xmp_content
                else:
                    print("未找到xmp标签")
                    return None
            return None
        return None
    return None