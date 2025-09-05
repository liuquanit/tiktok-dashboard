import lark_oapi as lark
from lark_oapi.api.im.v1 import P2MessageReceiveV1  # 显式导入事件模型

# 事件处理函数（使用直接导入的 P2MessageReceiveV1 类）
def handle_message_event(data: P2MessageReceiveV1) -> None:
    """处理接收消息事件"""
    print(f"Received message: {lark.JSON.marshal(data, indent=4)}")

# 构建事件处理器
event_handler = lark.EventDispatcherHandler.builder("", "") \
    .register_p2_im_message_receive_v1(handle_message_event) \
    .build()

# 创建长连接客户端
client = lark.ws.Client(
    app_id="YOUR_APP_ID",
    app_secret="YOUR_APP_SECRET",
    event_handler=event_handler,
    log_level=lark.LogLevel.DEBUG
)

# 启动长连接
client.start()