from dataclasses import dataclass, field
from typing import Optional, Any, Dict
import json
from datetime import datetime


@dataclass
class DoradoProject:
    assetSubType: Optional[str]
    assetSubTypeName: Optional[str]
    doradoProject: Optional[Any]
    id: str
    link: str
    name: str
    owner: Optional[str]
    targetLink: Optional[str]
    type: str


@dataclass
class Asset:
    assetSubType: str
    assetSubTypeName: str
    doradoProject: DoradoProject
    id: str
    link: str
    name: str
    owner: str
    targetLink: str
    type: str


@dataclass
class DebugInstanceInfo:
    id: int
    jobId: int
    name: str
    taskTime: str  # 可以使用 datetime 类型，根据需要转化格式
    startTime: str
    curTime: str
    submitTime: str
    endTime: str
    statusAlias: str
    status: int
    operator: str
    operatorDisplayName: Optional[str]
    dtsDebugRun: bool
    type: int
    ide3: bool
    targetTaskId: Optional[Any]
    targetProjectId: Optional[Any]
    sourceTaskId: Optional[Any]
    sourceProjectId: Optional[Any]

@dataclass
class StepInput:
    sourceTaskId: int
    sourceRegion: str
    region: str
    projectId: int
    taskId: int

@dataclass
class StepOutput:
    doradoDebugInstanceInfo: DebugInstanceInfo


@dataclass
class FissionTaskModel:
    asset: Asset
    blockMsgId: Optional[Any]
    businessLineId: Optional[Any]
    createTime: str  # 根据需求也可转换为 datetime
    endTime: Optional[str]
    flowId: str
    migrationStatus: int
    migrationStatusAlias: str
    planId: int
    planName: str
    qaDetailList: Optional[Any]
    qaStaticDetailList: Optional[Any]
    sourceRegion: str
    stage: str
    stageName: str
    standardizedErrorCode: Optional[str]
    standardizedErrorMessage: Optional[str]
    stepAlias: str
    stepErrorMessage: Optional[str]
    stepId: str
    stepInput: str
    stepName: str
    stepOutput: str
    stepStatus: int
    stepStatusAlias: str
    successorsCountInFission: Optional[Any]
    tags: Optional[Any]
    targetRegion: str
    updateTime: str

    @staticmethod
    def from_json(data: json) -> "FissionTaskModel":
        """从 JSON 对象反序列化为 DataModel 对象"""
        data = json.loads(data)
        # 注意：这里仅做简单转换，复杂类型（如 stepOutput 内嵌 JSON）可根据需求进一步解析
        data_model = FissionTaskModel(
            asset=Asset(
                assetSubType=data["asset"]["assetSubType"],
                assetSubTypeName=data["asset"]["assetSubTypeName"],
                doradoProject=DoradoProject(
                    assetSubType=data["asset"]["doradoProject"]["assetSubType"],
                    assetSubTypeName=data["asset"]["doradoProject"]["assetSubTypeName"],
                    doradoProject=data["asset"]["doradoProject"]["doradoProject"],
                    id=data["asset"]["doradoProject"]["id"],
                    link=data["asset"]["doradoProject"]["link"],
                    name=data["asset"]["doradoProject"]["name"],
                    owner=data["asset"]["doradoProject"]["owner"],
                    targetLink=data["asset"]["doradoProject"]["targetLink"],
                    type=data["asset"]["doradoProject"]["type"],
                ),
                id=data["asset"]["id"],
                link=data["asset"]["link"],
                name=data["asset"]["name"],
                owner=data["asset"]["owner"],
                targetLink=data["asset"]["targetLink"],
                type=data["asset"]["type"],
            ),
            blockMsgId=data.get("blockMsgId"),
            businessLineId=data.get("businessLineId"),
            createTime=data["createTime"],
            endTime=data.get("endTime"),
            flowId=data["flowId"],
            migrationStatus=data["migrationStatus"],
            migrationStatusAlias=data["migrationStatusAlias"],
            planId=data["planId"],
            planName=data["planName"],
            qaDetailList=data.get("qaDetailList"),
            qaStaticDetailList=data.get("qaStaticDetailList"),
            sourceRegion=data["sourceRegion"],
            stage=data["stage"],
            stageName=data["stageName"],
            standardizedErrorCode=data.get("standardizedErrorCode"),
            standardizedErrorMessage=data.get("standardizedErrorMessage"),
            stepAlias=data["stepAlias"],
            stepErrorMessage=data.get("stepErrorMessage"),
            stepId=data["stepId"],
            stepInput=data.get("stepInput"),
            stepName=data["stepName"],
            stepOutput=data["stepOutput"],
            stepStatus=data["stepStatus"],
            stepStatusAlias=data["stepStatusAlias"],
            successorsCountInFission=data.get("successorsCountInFission"),
            tags=data.get("tags"),
            targetRegion=data["targetRegion"],
            updateTime=data["updateTime"],
        )
        return data_model


# 示例用法
if __name__ == '__main__':
    sample_json = r'''{
        "asset": {
            "assetSubType": "201",
            "assetSubTypeName": "hsql",
            "doradoProject": {
                "assetSubType": null,
                "assetSubTypeName": null,
                "doradoProject": null,
                "id": "521",
                "link": "https://dataleap-va.tiktok-row.net/dorado/settings/project/config?project=i18n_521",
                "name": "xxx",
                "owner": null,
                "targetLink": null,
                "type": "doradoProject"
            },
            "id": "105435691",
            "link": "https://dataleap-va.tiktok-row.net/dorado_i18n_api/redirect_task/105435691",
            "name": "dwm_flw_con_video_user_local_app_type_1d",
            "owner": "liuzhiqiang.work",
            "targetLink": "https://dataleap-sg.tiktok-row.net/dorado_sg_api/redirect_task/304355393",
            "type": "doradoTask"
        },
        "blockMsgId": null,
        "businessLineId": null,
        "createTime": "2025-03-06 22:34:53",
        "endTime": null,
        "flowId": "1080558",
        "migrationStatus": 2,
        "migrationStatusAlias": "进行中",
        "planId": 663,
        "planName": "GEC_HSQL_Q1_DWM_BATCH_1",
        "qaDetailList": null,
        "qaStaticDetailList": null,
        "sourceRegion": "US_EAST",
        "stage": "TASK_DEBUG",
        "stageName": "任务调试",
        "standardizedErrorCode": null,
        "standardizedErrorMessage": null,
        "stepAlias": "检查任务调试结果",
        "stepErrorMessage": null,
        "stepId": "3760703",
        "stepInput": "{\"sourceTaskId\":105435691,\"sourceRegion\":\"va\",\"region\":\"sg\",\"projectId\":150000521,\"taskId\":304355393}",
        "stepName": "CheckDebugResultStep",
        "stepOutput": "{\"doradoDebugInstanceInfo\":{\"id\":374277,\"jobId\":631694286,\"name\":\"调试_2024_04_03_00_00\",\"taskTime\":\"2024-04-03 00:00:00\",\"startTime\":\"2025-04-03 07:14:06\",\"curTime\":\"2025-04-15 07:30:00\",\"submitTime\":\"2025-04-03 07:14:06\",\"endTime\":\"2025-04-03 07:14:20\",\"statusAlias\":\"failed\",\"status\":5,\"operator\":\"liuzhiqiang.work\",\"operatorDisplayName\":null,\"dtsDebugRun\":false,\"type\":1,\"ide3\":true,\"targetTaskId\":null,\"targetProjectId\":null,\"sourceTaskId\":null,\"sourceProjectId\":null}}",
        "stepStatus": 4,
        "stepStatusAlias": "执行失败",
        "successorsCountInFission": null,
        "tags": null,
        "targetRegion": "SINGAPORE_CENTRAL",
        "updateTime": "2025-04-15 15:29:58"
    }'''
    # 转换 JSON 为数据类实例
    data_model = FissionTaskModel.from_json(sample_json)
    print(data_model)
