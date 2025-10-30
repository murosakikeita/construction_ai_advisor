import os
from dotenv import load_dotenv
import streamlit as st
from openai import OpenAI

# --- .envから環境変数を読み込む ---
load_dotenv()

# --- OpenAIクライアント設定 ---
api_key = os.getenv("OPENAI_API_KEY")  # ← ここが重要
if not api_key:
    st.error("❌ OpenAI APIキーが見つかりません。.envファイルを確認してください。")
    st.stop()

client = OpenAI(api_key=api_key)

# --- アプリのヘッダー ---
st.title("🏗️ 建設業界専門 LLMアドバイザー")
st.write("""
このアプリでは、建設業に特化した3タイプの専門AIがあなたの質問に答えます。  
AIが実際の専門家のように、役割に応じて異なる視点で回答します。
""")

# --- 専門家タイプ選択 ---
expert = st.radio(
    "👷‍♂️ 相談したい専門家を選択してください：",
    ("施工管理技士", "建築設計士", "建設経営コンサルタント")
)

# --- セッション管理 ---
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# --- 専門家ごとのプロンプト設定 ---
def get_system_prompt(role):
    if role == "施工管理技士":
        return (
            "あなたは経験豊富な施工管理技士です。"
            "現場の安全管理・品質・コストに関する課題に、実務的かつ具体的なアドバイスをしてください。"
        )
    elif role == "建築設計士":
        return (
            "あなたは優秀な建築設計士です。"
            "構造・法規・環境設計など、技術的で創造的な助言を行ってください。"
        )
    else:
        return (
            "あなたは建設業経営専門の経営コンサルタントです。"
            "人材不足・原価管理・入札戦略・DX化など経営面からアドバイスをしてください。"
        )

# --- 過去のメッセージを表示 ---
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- ユーザー入力欄（チャット形式） ---
if user_input := st.chat_input("💬 質問を入力してください（例：現場の安全管理を改善したい など）"):
    st.session_state["messages"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    system_prompt = get_system_prompt(expert)
    messages = [{"role": "system", "content": system_prompt}] + st.session_state["messages"]

    try:
        completion = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
        )
        response = completion.choices[0].message.content
    except Exception as e:
        response = f"❌ エラーが発生しました: {e}"

    with st.chat_message("assistant"):
        st.markdown(response)

    st.session_state["messages"].append({"role": "assistant", "content": response})

st.markdown("---")
st.caption("© 2025 建設業界専門AIアドバイザー / OpenAI APIを活用したStreamlitアプリケーション")
