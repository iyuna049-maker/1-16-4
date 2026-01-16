import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import platform

# -----------------------------------------------------------------------------
# [1] 한글 폰트 자동 설정 (깨짐 방지)
# -----------------------------------------------------------------------------
system_name = platform.system()
if system_name == 'Windows':
    plt.rc('font', family='Malgun Gothic')
elif system_name == 'Darwin':  # Mac
    plt.rc('font', family='AppleGothic')
else:
    plt.rc('font', family='NanumGothic') # Streamlit Cloud (Linux)

plt.rcParams['axes.unicode_minus'] = False 

# -----------------------------------------------------------------------------
# [2] 페이지 기본 설정
# -----------------------------------------------------------------------------
st.set_page_config(page_title="해외취업 통계 분석", layout="wide")
st.title("🌏 한국산업인력공단 해외취업 통계 분석기")

# 파일 이름 (요청하신 파일명)
file_path = '한국산업인력공단_해외취업 통계정보_20241231.csv'

# -----------------------------------------------------------------------------
# [3] 데이터 로드 함수 (인코딩 자동 해결 + 숫자 쉼표 처리)
# -----------------------------------------------------------------------------
@st.cache_data
def load_data_robust(path):
    # 공공데이터에서 자주 쓰이는 인코딩 목록
    encodings = ['cp949', 'euc-kr', 'utf-8', 'utf-8-sig']
    
    for enc in encodings:
        try:
            # thousands=',' 옵션: 숫자 사이에 있는 쉼표(예: 3,000)를 제거하고 숫자로 읽음
            df = pd.read_csv(path, encoding=enc, thousands=',')
            return df, enc
        except:
            continue
    return None, None

# -----------------------------------------------------------------------------
# [4] 메인 분석 로직
# -----------------------------------------------------------------------------
try:
    df, applied_enc = load_data_robust(file_path)

    if df is None:
        st.error(f"❌ '{file_path}' 파일을 찾을 수 없습니다.")
        st.warning("팁: 파일이 app.py와 같은 폴더에 있는지 확인해주세요.")
    else:
        st.success(f"✅ 데이터 로드 성공! (적용된 인코딩: {applied_enc})")

        # 1. 데이터 미리보기
        with st.expander("📄 데이터 원본 보기 (클릭)", expanded=True):
            st.dataframe(df.head(10), use_container_width=True)
            st.caption(f"총 데이터: {len(df)}건 / 컬럼: {len(df.columns)}개")

        st.divider()

        # 2. 데이터 컬럼 자동 분류
        # 문자열(국가, 직종 등)과 숫자(연봉, 나이 등)를 분리
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()

        # 화면 레이아웃 분할 (좌: 문자열 분석 / 우: 수치 분석)
        col_left, col_right = st.columns([1, 1])

        # [왼쪽] 범주형 데이터 (예: 국가별 취업자 수, 직종별 통계)
        with col_left:
            st.subheader("📊 항목별 통계 (순위)")
            if len(categorical_cols) > 0:
                selected_cat = st.selectbox("분석할 항목(문자)을 선택하세요:", categorical_cols)
                
                # 상위 N개 보기 슬라이더
                top_n = st.slider("상위 몇 개까지 볼까요?", 5, 20, 10)
                
                # 데이터 집계 (빈도수 계산)
                chart_data = df[selected_cat].value_counts().nlargest(top_n)
                
                # 막대 그래프 그리기
                fig1, ax1 = plt.subplots(figsize=(8, 5))
                sns.barplot(x=chart_data.values, y=chart_data.index, ax=ax1, palette="viridis")
                
                ax1.set_title(f"[{selected_cat}] 상위 {top_n}개 분포")
                ax1.set_xlabel("건수 (명)")
                
                st.pyplot(fig1)
            else:
                st.info("문자로 된 데이터(예: 국가명)가 없습니다.")

        # [오른쪽] 수치형 데이터 (예: 연봉 분포, 연도별 추이)
        with col_right:
            st.subheader("💰 수치 데이터 분포")
            if len(numeric_cols) > 0:
                selected_num = st.selectbox("분석할 항목(숫자)을 선택하세요:", numeric_cols)
                
                # 히스토그램 그리기
                fig2, ax2 = plt.subplots(figsize=(8, 5))
                sns.histplot(df[selected_num], ax=ax2, kde=True, color="#ff6347")
                
                ax2.set_title(f"[{selected_num}] 분포 확인")
                ax2.set_ylabel("빈도수")
                
                # x축 숫자가 너무 클 경우(과학적 표기법 방지)
                ax2.ticklabel_format(style='plain', axis='x')
                plt.xticks(rotation=45)
                
                st.pyplot(fig2)
            else:
                st.info("숫자로 된 데이터가 없습니다.")

except Exception as e:
    st.error(f"❌ 예기치 못한 오류가 발생했습니다: {e}")