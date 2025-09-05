import logging
from typing import Optional, Dict, Any
from impl.registry import register
from impl.core import BaseApiHandler  # 替换为实际的基类导入路径

# 配置日志
logger = logging.getLogger(__name__)


@register("fission_api_v2_tag_list")
class FissionApiV2TagListHandler(BaseApiHandler[dict]):
    """
    获取Fission资产标签列表的API处理器
    用于查询指定资产ID对应的标签信息
    """
    method: str = "GET"
    # 默认URL模板，使用占位符便于动态替换
    _url_template: str = "https://dataleap-fission.tiktok-row.net/fission/api/v2/tags?assetId={}&businessLineId=4"

    def pre_handle(self, json_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        预处理：动态生成请求URL
        :param json_data: 包含请求参数的字典，必须包含'assetId'键
        :return: 预处理结果（此处无额外数据需返回）
        :raises ValueError: 当缺少必要的'assetId'参数时
        """
        try:
            # 提取并验证必要参数
            asset_id = json_data['assetId']
            if not asset_id:
                raise ValueError("assetId不能为空")

            # 生成完整URL
            self.url = self._url_template.format(asset_id)
            logger.debug(f"生成API请求URL: {self.url}")
            return {}

        except KeyError as e:
            logger.error(f"预处理失败：缺少必要参数{e}")
            raise ValueError(f"请求参数不完整，缺少: {e}") from e

    def post_handle(self, raw: Dict[str, Any], json_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        后处理：解析响应结果并返回有效数据
        :param raw: API返回的原始响应数据
        :param json_data: 原始请求参数
        :return: 解析后的标签数据，失败时返回None
        """
        try:
            logger.debug(f"开始处理API响应，原始数据: {raw}")

            # 验证响应状态
            if raw.get('message') == "success":
                data = raw.get('data', {})
                logger.info(f"成功获取assetId={json_data.get('assetId')}的标签数据，共{len(data)}条")
                return data
            else:
                error_msg = raw.get('message', '未知错误')
                logger.warning(f"API请求失败: {error_msg}，assetId={json_data.get('assetId')}")
                return None

        except Exception as e:
            logger.error(f"响应处理失败: {str(e)}", exc_info=True)
            return None
