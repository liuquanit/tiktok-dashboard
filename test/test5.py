from excel.save_to_excel import get_column_as_set
from tasks.debug_error_category.fission_dorado_error_scrapy import DebugErrorCatch

excel_file = "D:\\work\\fission_0923.xlsx"
# 替换为你要提取的列名
target_column = "va_task_id"
# 可选：指定工作表名称，不指定则默认第一个
sheet = "20250923_all"

# 获取列值集合
result_set = get_column_as_set(excel_file, target_column, sheet)

print(f"{target_column}列的集合内容：")
print(result_set)
print(f"集合大小（去重后）：{len(result_set)}")

client = DebugErrorCatch()
fission_list = client.get_fission_list()
for fission_meta in fission_list: # 103347779    105875832  105578636    105271295   105135594  103277163  105079404  105618163
    if int(fission_meta['id']) not in result_set:
        print(fission_meta['id'])


