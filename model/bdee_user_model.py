from dataclasses import dataclass
from typing import Optional
from util.log_util import LoggerUtil


@dataclass
class BdeeUserModel:
    doradoTaskId: int
    doradoTaskName: str
    projectId: int
    projectName: str
    bdeeUser: str
    bdeeAuthUser: str

    @staticmethod
    def from_csv(data: str) -> Optional["BdeeUserModel"]:
        """从csv文件读取并转换成对象"""
        cln_list = [str(i).strip() for i in data.split(",")]
        if len(cln_list) < 6:
            return None

        data_model = BdeeUserModel(
            doradoTaskId=int(cln_list[0]),
            doradoTaskName=cln_list[1],
            projectId=int(cln_list[2]),
            projectName=cln_list[3],
            bdeeUser=cln_list[4],
            bdeeAuthUser=cln_list[5]
        )

        return data_model


if __name__ == "__main__":
    logger = LoggerUtil.get_logger()
    f = open("/Users/shazh/Documents/codespace/ws2025/fission_v2/project_dashboard/dim/DIM_Dorado的BDEE联系人.csv")
    for i in f.readlines()[1:]:
        data_model = BdeeUserModel.from_csv(i)
        logger.info(f"data:{data_model}")
        #print(data_model)