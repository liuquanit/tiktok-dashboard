from dataclasses import dataclass

from typing import Optional


@dataclass
class OwnerAssetModel:
    owner: str
    classFirst: str
    tlName: str
    classSecond: str
    poc: str

    @staticmethod
    def from_csv(data: str) -> Optional["OwnerAssetModel"]:
        """从csv文件读取并转换成对象"""
        cln_list = [str(i).strip() for i in data.split(",")]
        if len(cln_list) < 5:
            return None
        data_model = OwnerAssetModel(
            owner=cln_list[0],
            classFirst=cln_list[1],
            tlName=cln_list[2],
            classSecond=cln_list[3],
            poc=cln_list[4]
        )

        return data_model


if __name__ == "__main__":
    f = open("/Users/shazh/Documents/codespace/ws2025/fission_v2/project_dashboard/dim/DIM_人员和组织关系.csv")
    for i in f.readlines()[1:]:
        data_model = OwnerAssetModel.from_csv(i)
        print(data_model)