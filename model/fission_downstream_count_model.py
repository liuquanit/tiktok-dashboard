from dataclasses import dataclass
from typing import Optional


@dataclass
class FissionDownstreamCountModel:
    assetId:int
    assetSubTypeName:str
    level:int
    downStreamCount:int

    @staticmethod
    def from_csv(data:str) -> Optional["FissionDownstreamCountModel"]:
        """从csv文件读取并转换成对象"""
        cln_list = [str(i).strip() for i in data.split(",")]
        if len(cln_list) < 4:
            return None
        data_model = FissionDownstreamCountModel(
            assetId=int(cln_list[0]),
            assetSubTypeName=cln_list[1],
            level=int(cln_list[2]) if cln_list[2] else -99,
            downStreamCount=int(cln_list[3]) if cln_list[3] else -99
        )

        return data_model


if __name__ == "__main__":
    f = open("/Users/shazh/Documents/codespace/ws2025/fission_v2/project_dashboard/dim/Fission_下游影响深度.csv")
    for i in f.readlines()[1:]:
        fission_downstream_count_model = FissionDownstreamCountModel.from_csv(i)
        print(fission_downstream_count_model)
