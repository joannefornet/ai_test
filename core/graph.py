from langgraph.graph import StateGraph, END
from core.state import AgentState
from core.nodes import (
    input_node,
    retrieve_node,
    inner_monologue_node,
    response_generation_node,
    output_node
)

def create_agent_graph():
    """
    LangGraphを用いて、AITuberの思考と行動のワークフローを構築します。
    """
    # 状態の型を指定してグラフを初期化
    workflow = StateGraph(AgentState)

    # ノード（各処理ステップ）の登録
    workflow.add_node("Input_Node", input_node)
    workflow.add_node("Retrieve_Node", retrieve_node)
    workflow.add_node("Inner_Monologue_Node", inner_monologue_node)
    workflow.add_node("Response_Node", response_generation_node)
    workflow.add_node("Output_Node", output_node)

    # エントリーポイント（処理の開始地点）を設定
    workflow.set_entry_point("Input_Node")

    # ノード間のエッジ（遷移フロー）を定義
    workflow.add_edge("Input_Node", "Retrieve_Node")
    workflow.add_edge("Retrieve_Node", "Inner_Monologue_Node")
    workflow.add_edge("Inner_Monologue_Node", "Response_Node")
    workflow.add_edge("Response_Node", "Output_Node")
    
    # 終了地点へのルーティング
    workflow.add_edge("Output_Node", END)

    # グラフのコンパイル（実行可能な状態にする）
    app = workflow.compile()
    
    return app
