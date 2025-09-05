import requests

from constant import REQEST_HEADER
import re

def get_real_url(sg_task_id):
    redirect_url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/{}".format(sg_task_id)

    # 禁用重定向，手动追踪每一步
    response = requests.get(redirect_url,headers=REQEST_HEADER, allow_redirects=False)
    if response.status_code in [301, 302, 307, 308]:  # 常见重定向状态码
        redirect_url = response.headers.get('Location')
        # 递归追踪直到无重定向
        return get_real_url(redirect_url) if redirect_url else redirect_url
    else:
        # 无重定向时，当前URL即为真实地址
        return redirect_url

# 示例：获取初始重定向URL的真实地址
initial_url = "304609446"
real_url = get_real_url(initial_url)
print("真实地址：", real_url)

print(real_url.split("project=sg_")[1])