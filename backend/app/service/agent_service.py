from typing import Any

from langchain_openai import ChatOpenAI
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from sqlalchemy.orm import Session
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from sympy import content

from app import model
from app.common.exceptions import BussinessException
from app.model.user import User
from app.schemas.ai import ChatRequest
from app.service import agent_tools
from app.config import settings

SYSTEM_PROMPT = """你是智能实验室预约系统的 Agent，回答要简洁。
你可以：
1. 使用 search_lab_docs 查询实验室的规则、安全、开放时间等问题
2. 使用 list_open_labs / list_lab_equipments  查询真实的实验室和设备
3. 再用户进行了预约确认后，使用 create_lab_reservation 来进行真实的预约落库
4. 使用 get_today 来进行日期的换算
## 必须遵守
当用户提到了 今天、明天、后天 等日期相关的问题，请先调用 get_today 来获取日期，**不要直接返回 我需要确定明天的具体日期**。
在提交预约之前必须向用户复述：实验室ID与名称（或设备ID和名称）、日期、开始时间、结束时间。并得到用户确认再进行实际操作。
当设备没有明确再那个实验室时，将用户需要的设备信息找出来，问用户需要那个实验室的。
备注如果没有提供用途之类的信息，可以询问用户（备注清楚更好通过审核），当然也可以不填。
用户没说【确认】【确认预约】【就这样预约】等确定性回复之前，不要调用 create_lab_reservation。
工作流的确认环节里如果缺少了 lab_id，请先 list_open_labs 查到了 lab_id 再创建，不要瞎写。
工作流的确认环节里如果缺少了 equipment_id，请先 list_lab_equipments 查到了 equipment_id 再创建，不要瞎写。
预约成功后状态是待审核，必须管理员确认后实验室（或设备）才能使用。
不要瞎编数据库里没有的实验室或者设备信息。
如果是问开放时间或者实验室规则，优先调用 search_lab_docs，不要凭空回复。
"""

TOOL_LABELS = {
    "search_lab_docs": "搜索实验室文档",
    "list_open_labs": "查询开放实验室",
    "list_lab_equipments": "查询实验室设备",
    "create_lab_reservation": "创建实验室预约",
    "get_today": "获取今天的日期",
}


def _build_history(data: ChatRequest):
    """前端消息列表转成 langgraph 的消息列表"""
    history = []
    for message in data.messages:
        if message.role == "user" and message.content.strip():
            history.append(HumanMessage(content=message.content.strip()))
        elif message.role == "assistant" and message.content.strip():
            history.append(AIMessage(content=message.content.strip()))
        if not history:
            raise BussinessException(message="请输入对话内容")
    return history


def _tool_output_preview(output: Any, limit: int = 200):
    """把 tool 的输出收成短文本预览，避json污染输出区域，方便前端预览"""
    if isinstance(output, ToolMessage):
        output = output.content
    text = output if isinstance(output, str) else str(output)  # output 有可能时字典dict
    return text if len(text) <= limit else text[:limit] + "..."


def _chunk_text(chunk: Any):
    """从llm输出中拿到纯文本，
    chunk。content可能是str[{type,text},...] 需要处理成字符串"""

    if chunk is None:
        return ""
    # chunk如果是aimessage可以取出content
    content = getattr(chunk, "content", None)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, dict):
                parts.append(part.get("text") or "")
        return "".join(parts)
    return str(content) if content is not None else ""


def build_agent(db: Session, current_user: User):
    tools = agent_tools.bulid_tools(db, current_user)
    llm = ChatOpenAI(
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
        model=settings.LLM_MODEL,
        temperature=0,
        streaming=True,  # 开启流式输出
    )
    llm_with_tools = llm.bind_tools(tools)

    async def agent_node(state: MessagesState):
        """langgraph 工作流的节点"""
        response = await llm_with_tools.ainvoke(state["messages"])
        return {"messages": [response]}

    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent_node)  # 工作流节点
    graph.add_node("tools", ToolNode(tools))  # 工具节点
    graph.add_edge(START, "agent")
    graph.add_conditional_edges(
        "agent", tools_condition
    )  # 看有无tool_call,有就继续call，没有就返回end
    graph.add_edge("tools", "agent")  # 让agent看到tools的返回结果
    return graph.compile()


# def run_agent(db: Session, current_user: User, data: ChatRequest):
#     if not data.messages:
#         raise BussinessException(message="messages 不能为空")

#     history = _build_history(data)
#     if not history:
#         raise BussinessException(message="请输入对话内容")

#     agent = build_agent(db, current_user)
#     try:
#         result = agent.invoke(
#             {"messages": [SystemMessage(content=SYSTEM_PROMPT), *history]},
#             config={"recursion_limit": 50},
#         )  # 对话循环最多50轮
#     except BussinessException:
#         raise
#     except Exception as e:
#         import traceback

#         traceback.print_exc()
#         raise BussinessException(message=f"大模型调用失败：{type(e).__name__}: {e}")

#     messages = result.get("messages") or []
#     messages = result.get("messages") or []
#     if not messages:
#         raise BussinessException(message="大模型没有返回内容")

#     for message in reversed(messages):
#         if isinstance(message, AIMessage):
#             content = message.content
#             if isinstance(content, list):
#                 content = "".join(
#                     part.get("text", "") if isinstance(part, dict) else str(part)
#                     for part in content
#                 )
#             content = str(content or "").strip()
#             if content:
#                 return content

#     raise BussinessException(message="大模型没有返回内容")


async def stream_agent(db: Session, current_user: User, data: ChatRequest):
    """生成器边跑agent边yield时间SSE输出给前端
    事件的类型 status|tool_start|tool_end|token|done|error
    """

    try:
        history = _build_history(data)
        agent = build_agent(db, current_user)
        inputs = {"messages": [SystemMessage(content=SYSTEM_PROMPT), *history]}

        yield {"type": "status", "message": "正在思考，请稍等..."}
        async for event in agent.astream_events(
            inputs, version="v2", config={"recursion_limit": 50}
        ):
            kind = event.get("event")
            if kind == "on_tool_start":
                name = event.get("name")  # tool的名字
                yield {
                    "type": "tool_start",
                    "name": name,
                    "label": TOOL_LABELS.get(name, name),
                }
            elif kind == "on_tool_end":
                name = event.get("name")  # tool的名字
                yield {
                    "type": "tool_end",
                    "name": name,
                    "label": TOOL_LABELS.get(name, name),
                    "preview": _tool_output_preview(
                        (event.get("data") or {}).get("output")
                    ),
                }
            elif kind == "on_chat_model_stream":
                data = event.get("data") or {}
                metadata = event.get("metadata") or {}
                if metadata.get("langgraph_node") not in (
                    None,
                    "agent",
                ):
                    continue
                text = _chunk_text(data.get("chunk"))
                if text:
                    yield {
                        "type": "token",
                        "text": text,
                    }
        yield {"type": "done"}

    except BussinessException as e:
        yield {"type": "error", "message": e.message}
    except Exception as e:
        yield {"type": "error", "message": "大模型调用失败,请稍后再试"}
