# client.py
import ast
import json
from typing import Optional, List

from sqlalchemy.orm import make_transient

from constant import MANTA_STATUS_MAPPING, L4_TASK_LIST, NOTBOOK_TASK_LIST
from impl.core import HttpClient
from common.db_pool import get_db_session
from model.dorado_bdee_contact_model import DoradoBDEEContactModel
from model.fission_asset_list_model import FissionAssetListModel
from model.task_check_detail_model import TaskCheckDetailModel
from model.task_lineage_info_model import TaskLineageInfoModel
from model.task_metadata_model import TaskMetadataModel
from model.user_org_mapping_model import UserOrgMappingModel
from impl.registry import get_handler
from impl.handlers import FissionApiV2AssetListHandler
from impl.handlers import Newmantai18nApiv1ComparisonInstanceListHandler
from impl.handlers import FissionApiv2MigrationStepsHandler


class ApiClient:
    def __init__(self):
        self.http = HttpClient(timeout=10)

    def execute(self, api_key: str):
        handler = get_handler(api_key, self.http)
        return handler.process({})

    def get_all_tasks(self, task_list: Optional[List[int]] = None, page_no: int = 1, page_size: int = 800) -> List[
        FissionAssetListModel]:
        """
        获取所有待处理的task,可以从接口查询也可以从数据库或本地文件读取,根据具体情况实现
        """
        json_data = {
            "pageNo": page_no,
            "pageSize": page_size,
            "assetType": "doradoTask",
            "sourceRegion": "US_EAST",
            "targetRegion": "SINGAPORE_CENTRAL",
            "sourceAssetIdList": task_list,
            "businessLineId": 4
        }

        if task_list:
            json_data["sourceAssetIdList"] = task_list

        all_tasks = get_handler("fission_api_v2_asset_list_handler", self.http).process(json_data)
        return all_tasks

    def get_tasks_by_plan(self, plan: str, page_no: int = 1, page_size: int = 600) -> List[FissionAssetListModel]:
        """
        获取所有待处理的task,可以从接口查询也可以从数据库或本地文件读取,根据具体情况实现
        """
        json_data = {
            "pageNo": page_no,
            "pageSize": page_size,
            "assetType": "doradoTask",
            "sourceRegion": "US_EAST",
            "targetRegion": "SINGAPORE_CENTRAL",
            "planIdList": [plan],
            "businessLineId": 4
        }

        all_tasks = get_handler("fission_api_v2_asset_list_handler", self.http).process(json_data)
        return all_tasks

    def execute_by_taskid(self, taskId: int, source: int = 0):
        msg = ""
        result = True
        task_updated = None

        session = get_db_session()
        # 1.0 首先从列表中过滤并获取指定taskid基本信息
        task = None
        if source:
            task = session.query(FissionAssetListModel).filter_by(asset_id=taskId).first()
        else:
            all_tasks = self.get_all_tasks(task_list=[taskId])
            task = all_tasks[0] if all_tasks else None
        if not task:
            msg = "无数据"
            return result, msg, task_updated

        taskName = task.asset_name
        targetTaskId = task.asset_targetLink.split("/")[-1] if task.asset_targetLink else -99
        planId = int(task.planId) if task.planId else None
        flowId = int(task.flowId) if task.flowId else None
        stepId = int(task.stepId) if task.stepId else None
        projectId = int(
            json.loads(task.stepInput)["projectId"]) if task.stepInput and "projectId" in task.stepInput else None
        taskType = task.asset_assetSubTypeName
        fission_stage_name = task.stageName
        fission_migration_status = task.migrationStatusAlias
        downstream_count = task.successorsCountInFission if task.successorsCountInFission else -1
        fission_status = fission_migration_status
        fission_step_status = task.stepStatusAlias
        fission_level = task.level
        fission_data_qa_status_list = [int(i["status"]) for i in
                                       ast.literal_eval(task.qaDetailList)] if task.qaDetailList else None
        fission_data_qa_static_status_list = [int(i["status"]) for i in ast.literal_eval(
            task.qaStaticDetailList)] if task.qaStaticDetailList else None

        data = ast.literal_eval(task.qaDetailList) if task.qaDetailList else None
        task_table = data[0]["dbTableName"] if data and data[0] and "dbTableName" in data[0].keys() else None
        diff_list = data[0]["statusAlias"] if data and data[0] and "statusAlias" in data[0].keys() else None

        json_data = {"query": task_table}
        manta_last_instance_id, last_instance_status = get_handler(
            "newmanta_i18n_api_v1_comparison_instance-list_handler", self.http).process(json_data)
        manta_compare_progress = MANTA_STATUS_MAPPING[int(last_instance_status)] if last_instance_status and int(
            last_instance_status) in MANTA_STATUS_MAPPING.keys() else None

        json_data = {"stepId": stepId}
        detailed_reason = get_handler("fission_api_v2_migration_steps_handler", self.http).process(json_data)

        bdee = session.query(DoradoBDEEContactModel).filter_by(task_id=taskId).first()
        uo = session.query(UserOrgMappingModel).filter_by(asset_owner=bdee.bdee_user).first() if bdee else None
        tm = session.query(TaskMetadataModel).filter_by(dorado_task_id=taskId).first()

        bdee_user = bdee.bdee_user if bdee and bdee.bdee_user else "NA"
        category_first = uo.category_first if uo and uo.category_first else "NA"
        task_priority_name = tm.task_priority_name if tm else None

        # fission任务的场景:
        # 1. 无上级任务依赖,且本任务已完成 -> P0
        # 2. 有上级任务依赖,且上级依赖任务至少一个未完成,且本任务未完成 -> P3
        # 3. 有上级任务依赖,且上级依赖任务至少一个未完成,且本任务完成 -> P0  (依赖任务有未完成但是本任务完成按说不存在)
        # 4. 有上级任务依赖,且上级依赖任务全部完成,且本任务完成 -> P0
        # 5. 有上级任务依赖,且上级依赖任务全部完成,且本任务未完成 -> P3
        acceptance_priority = 0
        father_task_status = None
        acceptance_status = "未完成"
        if task.stageName == "迁移完成":
            acceptance_priority = 1
            father_task_status = "本级已完成"
            acceptance_status = '待修复'
        else:
            tl = session.query(TaskLineageInfoModel).filter_by(task_id=taskId).first()
            direct_predecessor_task_ids = json.loads(
                tl.direct_predecessor_task_ids) if tl and tl.direct_predecessor_task_ids != '[]' else None
            up_tasks = self.get_all_tasks(direct_predecessor_task_ids) if direct_predecessor_task_ids else []
            if not up_tasks:
                acceptance_priority = 1
                father_task_status = "已完成本级未完成"
                acceptance_status = '待修复'
            else:
                for tk in up_tasks:
                    acceptance_priority = 1
                    father_task_status = "已完成本级未完成"
                    acceptance_status = '待修复'
                    if tk.stageName != "迁移完成" and task and task.migrationStatus and int(task.migrationStatus) != 4:
                        acceptance_priority = 0
                        father_task_status = "未完成"
                        acceptance_status = '上游修复中'
                        break
        acceptance_priority = 'P0' if acceptance_priority == 1 else 'P3'

        fission_progress = fission_stage_name + "-" + diff_list if diff_list else fission_stage_name

        fission_exception = None
        if taskType == "doradoTask" and fission_status in [1, 2, 3, 5, 6, 7] and fission_step_status in [4]:
            fission_exception = 1
        if taskType == "doradoTask" and fission_status in [1, 2, 3, 5, 6, 7] and [i for i in fission_data_qa_status_list
                                                                                  if int(i) >= 2] and [i for i in
                                                                                                       fission_data_qa_static_status_list
                                                                                                       if int(i) >= 2]:
            fission_exception = 2

        extend_flag = []
        if taskId in L4_TASK_LIST:
            extend_flag.append("L4秘级任务")
        if taskId in NOTBOOK_TASK_LIST:
            extend_flag.append("NOTBOOK任务")
        extend_flag = ",".join(extend_flag) if extend_flag else None

        taskCheckDetail = session.query(TaskCheckDetailModel).filter_by(task_id=taskId).first()
        current_acceptance_status = taskCheckDetail.acceptance_status if taskCheckDetail else None
        task_updated = taskCheckDetail
        newTaskCheckDetail = TaskCheckDetailModel(
            task_id=taskId,
            task_name=taskName,
            target_task_id=targetTaskId,
            acceptance_status=acceptance_status,
            father_task_status=father_task_status,
            # reason_explanation=reason_explanation,
            detailed_reason=detailed_reason,
            downstream_count=downstream_count,
            owner_name=bdee_user,
            owner_team=category_first,
            fission_progress=fission_progress,
            fission_status=fission_migration_status,
            fission_exception=fission_exception,
            fission_level=fission_level,
            manta_compare_progress=manta_compare_progress,
            manta_last_instance_id=manta_last_instance_id,
            acceptance_priority=acceptance_priority,
            task_priority=task_priority_name,
            task_type=taskType,
            extend_flag=extend_flag
            # assigned_user='userA',
            # assigned_time=datetime.utcnow(),
            # last_operator='operatorA',
            # operate_time=datetime.utcnow(),
            # operator_desc='初始化记录'
        )

        if taskCheckDetail:
            taskCheckDetail.acceptance_status = newTaskCheckDetail.acceptance_status if current_acceptance_status != '是' else current_acceptance_status
            taskCheckDetail.father_task_status = newTaskCheckDetail.father_task_status
            taskCheckDetail.detailed_reason = newTaskCheckDetail.detailed_reason
            taskCheckDetail.fission_progress = newTaskCheckDetail.fission_progress
            taskCheckDetail.fission_status = newTaskCheckDetail.fission_status
            taskCheckDetail.fission_exception = newTaskCheckDetail.fission_exception
            taskCheckDetail.fission_level = newTaskCheckDetail.fission_level
            taskCheckDetail.manta_compare_progress = newTaskCheckDetail.manta_compare_progress
            taskCheckDetail.acceptance_priority = newTaskCheckDetail.acceptance_priority
            taskCheckDetail.manta_last_instance_id = newTaskCheckDetail.manta_last_instance_id
            taskCheckDetail.downstream_count = newTaskCheckDetail.downstream_count
            taskCheckDetail.extend_flag = newTaskCheckDetail.extend_flag
        else:
            session.add(newTaskCheckDetail)
            task_updated = newTaskCheckDetail
        session.commit()
        session.expunge_all()
        session.close()

        return result, msg, task_updated


# 用法
if __name__ == "__main__":
    # taskId = 105435691
    source = 1
    check_item = {105737198: "P0", 105437154: "P0", 105336471: "P0", 105336593: "P0", 104449814: "P0", 104404681: "P0",
                  100594385: "P3", 104145647: "P0", 105935845: "P3", 105433949: "P0", 105441020: "P3", 105238318: "P0",
                  105384156: "P0", 105441834: "P0", 101297083: "P0", 103585355: "P3", 101778384: "P0", 104380460: "P0",
                  104826311: "P0", 100270775: "P3", 101010971: "P0", 105664412: "P0", 100933147: "P0", 100933528: "P0",
                  103593406: "P3", 102432629: "P3", 101236317: "P0", 101465611: "P0", 100364808: "P3", 100245800: "P0",
                  101984843: "P3", 104993605: "P0", 104083553: "P3", 106042281: "P0", 106042151: "P0", 105389083: "P3",
                  101007667: "P0", 102317908: "P3", 105439489: "P0", 105444681: "P0", 105440825: "P0", 104960080: "P0",
                  104959913: "P0", 104805158: "P3", 104928340: "P0", 104676056: "P3", 104411448: "P3", 104661960: "P3",
                  105364582: "P0", 105098007: "P3"}
    client = ApiClient()
    count = 0
    tasks = list(check_item.keys()) + [102963760]

    if source:
        client.get_all_tasks(tasks)

    for task in tasks:
        try:
            # data = client.execute_by_taskid(int(task.asset_id), source)  # 返回原始 dict
            data = client.execute_by_taskid(102963760, source)  # 返回原始 dict
            print(
                f"任务计数:{count}, 任务:{task}, 任务详情:{data[2].acceptance_priority}#{data[2].acceptance_status},{check_item[task]}")
        except Exception as e:
            print(e)

        count += 1
