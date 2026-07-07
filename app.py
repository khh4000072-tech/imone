import requests
import streamlit as st
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

load_dotenv()

URL = "https://finance.naver.com/sise/sise_quant.naver"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

st.set_page_config(page_title="네이버 거래상위 종목 AI 요약", page_icon="📈")
st.title("📈 네이버 거래상위 종목 AI 요약")
st.write("네이버 증권 '거래상위' 페이지에서 종목 20개를 가져와 AI가 각 기업의 특징을 요약합니다.")

MODEL_NAME = st.sidebar.text_input("모델명", value="gpt-4o")
TEMPERATURE = st.sidebar.slider("temperature", 0.0, 1.0, 0.3, 0.1)

PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "당신은 주식 투자 전문가이자 기업 분석가입니다. 제시된 기업 리스트의 각 기업이 어떤 "
            "비즈니스를 하고 있고, 시장에서 어떤 위치에 있는지 한국어로 핵심만 명확하게 요약해 주세요.",
        ),
        (
            "user",
            "다음 국내 주식 20개 기업에 대해 각각 한 줄~두 줄로 핵심 요약을 작성해 주세요.\n\n"
            "기업 리스트: {stocks}",
        ),
    ]
)


def get_naver_top_20_stocks() -> list[str]:
    response = requests.get(URL, headers=HEADERS, timeout=10)
    response.raise_for_status()
    response.encoding = "euc-kr"

    soup = BeautifulSoup(response.text, "html.parser")
    stock_elements = soup.select("a.tltle")
    return [el.text.strip() for el in stock_elements[:20]]


if st.button("종목 가져오기 + AI 요약", type="primary"):
    with st.spinner("네이버 증권에서 거래상위 20개 종목을 가져오는 중..."):
        try:
            stocks = get_naver_top_20_stocks()
        except Exception as e:
            stocks = []
            st.error(f"네이버 증권 페이지를 가져오는 데 실패했습니다: {e}")

    if stocks:
        st.subheader("조회된 종목 (20개)")
        st.write(", ".join(stocks))

        with st.spinner("AI가 기업 정보를 요약하는 중..."):
            try:
                model = ChatOpenAI(model=MODEL_NAME, temperature=TEMPERATURE)
                chain = PROMPT | model | StrOutputParser()
                result = chain.invoke({"stocks": ", ".join(stocks)})
            except Exception as e:
                st.error(f"AI 요약 중 오류가 발생했습니다: {e}")
            else:
                st.subheader("AI 기업 요약")
                st.markdown(result)
    elif stocks == []:
        st.warning("조회된 종목이 없습니다. 페이지 구조가 변경되었을 수 있습니다.")
