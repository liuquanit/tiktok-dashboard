# https://dataleap-sg.tiktok-row.net/dorado/development/node/304427735?project=sg_150000521&version=-1
import time
from typing import Any

import requests

from constant import VA_TASK_LIST_ALL
from mysql.batch_job_mysql import BatchJobExecutor

# dorado 页面，调度页面随主页面加载生成
#https://dataleap-sg.tiktok-row.net/dorado_sg_api/task/304427735/version/-1?withLookback=false


def init_request(pos,job_id):
    SG_BROWSER_COOKIE = "titan_passport_id=sg/bytedance/5b405a8a-6b3a-4abe-81e7-e20a52ad8f18; bd_sso_3b6da9=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NTQ1NTg3NDAsImlhdCI6MTc1Mzk1Mzk0MCwiaXNzIjoic3NvLnRpa3Rvay1pbnRsLmNvbSIsInN1YiI6InFkMWw4OXFwam12dXY0OXMxNjVqIiwidGVuYW50X2lkIjoiaGdxM3RjY3AzaTFzampuNTh6aWsifQ.hK3HcjuQUsXBUsy9894UqfKVkVmYF8v49kckGnMjyZGFANx023xWJeV4FZu4qFUCaUEajbfG8DDB7DulynIdDUp9nPtvfLzo21m5d4COxIytn_wz-zmfPqHhKJvRgdSGFaUSV4JwicP8myNpEM6H0fDsOdv1fvKu9xDYxzTW2X06Yt5o0HSzI2bhHt4QNMbkh3am2HDmXWLNWtB6mjV0ytQ3RhMsrOzaC9d2jXH1AwIodprjsYPj_94fa-A5KQ3aOVFn5q7mXuWqKFhuL7l6TBZ3Pr0P-0jkIF5jA1FPcBBYpAqPCGF3unFsPBLNeWmKIsJYd4srCg5X7-9hQFjdUQ; locale=zh-cn; _tea_utm_cache_1229=undefined; dataleap_lang=zh_CN"

    VA_BROWSER_COOKIE = "titan_passport_id=sg/bytedance/5b405a8a-6b3a-4abe-81e7-e20a52ad8f18; bd_sso_3b6da9=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NTQ1NTg3NDAsImlhdCI6MTc1Mzk1Mzk0MCwiaXNzIjoic3NvLnRpa3Rvay1pbnRsLmNvbSIsInN1YiI6InFkMWw4OXFwam12dXY0OXMxNjVqIiwidGVuYW50X2lkIjoiaGdxM3RjY3AzaTFzampuNTh6aWsifQ.hK3HcjuQUsXBUsy9894UqfKVkVmYF8v49kckGnMjyZGFANx023xWJeV4FZu4qFUCaUEajbfG8DDB7DulynIdDUp9nPtvfLzo21m5d4COxIytn_wz-zmfPqHhKJvRgdSGFaUSV4JwicP8myNpEM6H0fDsOdv1fvKu9xDYxzTW2X06Yt5o0HSzI2bhHt4QNMbkh3am2HDmXWLNWtB6mjV0ytQ3RhMsrOzaC9d2jXH1AwIodprjsYPj_94fa-A5KQ3aOVFn5q7mXuWqKFhuL7l6TBZ3Pr0P-0jkIF5jA1FPcBBYpAqPCGF3unFsPBLNeWmKIsJYd4srCg5X7-9hQFjdUQ; locale=zh-cn; dataleap_lang=zh_CN"
    REQEST_HEADER = {"content-type": "application/json", "Cookie": VA_BROWSER_COOKIE}
    url=''
    if pos=='SG':
        url = "https://dataleap-sg.tiktok-row.net/dorado_sg_api/task/"+str(job_id)+"/version/-1?withLookback=false"
    else:
        url= "https://dataleap-va.tiktok-row.net/dorado_i18n_api/task/"+str(job_id)+"/version/-1?withLookback=false"

    method = "GET"
    json_data = {
        # 'withLookback':'false'
    }

    session = requests.Session()

    session.headers.update(REQEST_HEADER)

    raw = session.request(method, url, json_data)

    res = raw.json()
    return res


def formatWhatWeWant(res: dict) -> dict[str, str]:
    dic = {}
    if not res or not  res['data']:
        return dic
    dic['id'] = res['data']['id'] if res['data']['id'] else None
    dic['dependencies'] = res['data']['dependencies'] if res['data']['dependencies'] else []
    dic['outerDependencies'] = res['data']['outerDependencies'] if res['data']['outerDependencies'] else []
    # dic['gcp']=res['data']['outerDependencies']['gcp']
    return dic

def compare_result(id):
    try:
        res=init_request('SG',id)
        dic_va=formatWhatWeWant(res)
        res_sg=init_request('VA',id)
        dic_sg=formatWhatWeWant(res_sg)
        # 方法1: 直接使用 == 运算符（最简洁）
        # print(dic_va)
        # print(res_sg)
        return {
            'job_id': id,
            'compare_result':'SUCCESS' if dic_va == dic_sg else "FAILED",
            'va_schedule': str(dic_va)[:1000],
            'sg_schedule': str(dic_sg)[:1000],
            'created_at': time.strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'S',
        }
    except Exception as e:
        print(e)
        return {
            'job_id': id,
            'compare_result': 'FAILED',
            'va_schedule': '',
            'sg_schedule': '',
            'created_at': time.strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'F',
        }


if __name__ == '__main__':
    # 1. 准备数据库表（实际使用时应提前创建）
    # 创建结果表的SQL示例：
    # CREATE TABLE IF NOT EXISTS schedule_compare (
    #     id INT AUTO_INCREMENT PRIMARY KEY,
    #     job_id INT NOT NULL,
    #     compare_result VARCHAR(10),
    #     va_schedule  VARCHAR(2000),
    #     sg_schedule  VARCHAR(2000),
    #     created_at DATETIME NOT NULL
    #     status VARCHAR(20) NOT NULL
    # ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


    jobs = [
            (compare_result, (i,), {})
            for i in VA_TASK_LIST_ALL[:1000]
        ]

        # 初始化执行器，设置最大工作线程数为CPU核心数的2倍
        # 对于IO密集型任务，可以设置更高的值
    executor = BatchJobExecutor(
        max_workers=15,  # 对于IO密集型任务可适当增大
        batch_size=100  # 每1000个任务为一批
    )

    try:
        # 执行任务并将结果写入数据库表
        executor.execute_and_save(
            jobs=jobs,
            result_table='schedule_compare'  # 目标表名
        )
    except Exception as e:
        print(f"执行过程中发生错误: {str(e)}")




