"""
충청북도 건축착공 통계 대시보드
Streamlit 웹 애플리케이션
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import seaborn as sns
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
import os
import platform
from pathlib import Path

warnings.filterwarnings('ignore')

# 페이지 설정
st.set_page_config(
    page_title="충청북도 건축착공 통계",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================
# 한글 폰트 설정 (완벽 해결!)
# =====================
def set_korean_font():
    """한글 폰트 자동 설정"""
    system = platform.system()
    
    # 사용 가능한 한글 폰트 목록
    korean_fonts = [
        'AppleGothic', 'NanumGothic', 'NanumBarunGothic', 
        'Malgun Gothic', 'Apple SD Gothic Neo', 'NanumSquare',
        'Noto Sans KR', 'Noto Sans CJK KR'
    ]
    
    # 시스템에 설치된 폰트 목록
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    
    # 첫 번째로 사용 가능한 한글 폰트 찾기
    selected_font = None
    for font in korean_fonts:
        if font in available_fonts:
            selected_font = font
            break
    
    # 폰트 설정
    if selected_font:
        plt.rcParams['font.family'] = selected_font
        st.success(f"✅ 한글 폰트: {selected_font}")
    else:
        # 기본 폰트 설정
        if system == 'Darwin':  # macOS
            plt.rcParams['font.family'] = 'AppleGothic'
        elif system == 'Windows':
            plt.rcParams['font.family'] = 'Malgun Gothic'
        else:  # Linux
            plt.rcParams['font.family'] = 'NanumGothic'
        st.warning("⚠️ 최적의 한글 폰트를 찾지 못했습니다. 기본 폰트를 사용합니다.")
    
    plt.rcParams['axes.unicode_minus'] = False
    return selected_font

# 폰트 설정 실행
set_korean_font()

# =====================
# 데이터 로드 함수
# =====================
@st.cache_data
def load_data(file_path, sheet_name, header_row):
    """엑셀 데이터 로드"""
    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name, header=header_row)
        df = df.dropna(how='all')
        return df
    except Exception as e:
        st.error(f"데이터 로드 오류: {e}")
        return pd.DataFrame()

# =====================
# 메인 앱
# =====================
def main():
    # 타이틀
    st.title("🏗️ 충청북도 건축착공 통계 대시보드")
    st.markdown("### 2025년 6월 건축 통계 인터랙티브 분석")
    st.markdown("---")
    
    # 파일 업로드
    uploaded_file = st.file_uploader(
        "📁 엑셀 파일 업로드",
        type=['xlsx', 'xls'],
        help="충청북도_건축착공_통계_20250630.xlsx 파일을 업로드하세요"
    )
    
    if uploaded_file is None:
        st.info("👆 엑셀 파일을 업로드하면 분석이 시작됩니다!")
        
        # 사용 방법 안내
        with st.expander("📖 사용 방법"):
            st.markdown("""
            1. **파일 업로드**: 위에서 엑셀 파일을 업로드하세요
            2. **사이드바 메뉴**: 왼쪽 사이드바에서 원하는 분석을 선택하세요
            3. **필터링**: 각 분석 페이지에서 지역, 용도 등을 필터링할 수 있습니다
            4. **인터랙티브**: 그래프 위에 마우스를 올리면 상세 정보를 볼 수 있습니다
            5. **다운로드**: 각 그래프와 데이터를 다운로드할 수 있습니다
            """)
        return
    
    # 데이터 로드
    st.success("✅ 파일 업로드 완료!")
    
    # 사이드바 메뉴
    st.sidebar.title("📊 분석 메뉴")
    menu = st.sidebar.radio(
        "분석 유형 선택",
        [
            "🏠 홈 (개요)",
            "🏙️ 지역별 분석",
            "🏗️ 건축물 유형별",
            "👥 사업주체별",
            "📍 교차 분석",
            "📐 연면적 분석",
            "📊 종합 대시보드",
            "📥 데이터 다운로드"
        ]
    )
    
    # 데이터 로드
    df_construction = load_data(uploaded_file, '건축종별', 9)
    df_region_purpose = load_data(uploaded_file, '시군용도별', 8)
    df_business = load_data(uploaded_file, '사업주체별', 8)
    df_purpose = load_data(uploaded_file, '용도별', 9)
    
    # 메뉴별 페이지
    if menu == "🏠 홈 (개요)":
        show_home(df_construction, df_region_purpose, df_business)
    
    elif menu == "🏙️ 지역별 분석":
        show_region_analysis(df_construction, df_region_purpose)
    
    elif menu == "🏗️ 건축물 유형별":
        show_building_type_analysis(df_construction, df_purpose)
    
    elif menu == "👥 사업주체별":
        show_business_analysis(df_business)
    
    elif menu == "📍 교차 분석":
        show_cross_analysis(df_region_purpose)
    
    elif menu == "📐 연면적 분석":
        show_area_analysis(df_construction)
    
    elif menu == "📊 종합 대시보드":
        show_comprehensive_dashboard(df_construction, df_region_purpose, df_business)
    
    elif menu == "📥 데이터 다운로드":
        show_download_page(df_construction, df_region_purpose, df_business, df_purpose)

# =====================
# 홈 페이지
# =====================
def show_home(df_construction, df_region_purpose, df_business):
    """홈 페이지 - 개요"""
    st.header("📋 데이터 개요")
    
    # KPI 카드
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_count = len(df_construction[df_construction['Measures'] == '건수'])
        st.metric("총 착공 건수", f"{total_count}건")
    
    with col2:
        region_count = df_construction['시군구코드명'].nunique()
        st.metric("시군구 수", f"{region_count}개")
    
    with col3:
        area_df = df_construction[df_construction['Measures'] == '연면적(㎡)']
        numeric_cols = area_df.select_dtypes(include=[np.number]).columns
        total_area = area_df[numeric_cols].sum().sum()
        st.metric("총 연면적", f"{total_area:,.0f}㎡")
    
    with col4:
        dong_count = len(df_construction[df_construction['Measures'] == '동수'])
        st.metric("총 동수", f"{dong_count}동")
    
    st.markdown("---")
    
    # 데이터 미리보기
    st.subheader("📊 데이터 미리보기")
    
    tab1, tab2, tab3 = st.tabs(["건축종별", "시군용도별", "사업주체별"])
    
    with tab1:
        st.dataframe(df_construction.head(10), use_container_width=True)
    
    with tab2:
        st.dataframe(df_region_purpose.head(10), use_container_width=True)
    
    with tab3:
        st.dataframe(df_business.head(10), use_container_width=True)

# =====================
# 지역별 분석
# =====================
def show_region_analysis(df_construction, df_region_purpose):
    """지역별 분석 페이지"""
    st.header("🏙️ 지역별 건축 현황 분석")
    
    # 필터
    measure_type = st.selectbox(
        "측정 지표 선택",
        ["건수", "동수", "연면적(㎡)"]
    )
    
    # 데이터 필터링
    filtered_df = df_construction[df_construction['Measures'] == measure_type].copy()
    
    if not filtered_df.empty and '시군구코드명' in filtered_df.columns:
        # 지역별 집계
        region_counts = filtered_df.groupby('시군구코드명').size().sort_values(ascending=False)
        
        # 차트 유형 선택
        chart_type = st.radio(
            "차트 유형",
            ["막대 그래프", "파이 차트", "트리맵"],
            horizontal=True
        )
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if chart_type == "막대 그래프":
                # Plotly 막대 그래프
                fig = px.bar(
                    x=region_counts.index,
                    y=region_counts.values,
                    labels={'x': '시군구', 'y': measure_type},
                    title=f'시군구별 {measure_type}',
                    color=region_counts.values,
                    color_continuous_scale='Blues'
                )
                fig.update_layout(height=500, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            
            elif chart_type == "파이 차트":
                # Plotly 파이 차트
                fig = px.pie(
                    values=region_counts.values,
                    names=region_counts.index,
                    title=f'시군구별 {measure_type} 비율'
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(height=500)
                st.plotly_chart(fig, use_container_width=True)
            
            else:  # 트리맵
                # Plotly 트리맵
                fig = px.treemap(
                    names=region_counts.index,
                    parents=[""] * len(region_counts),
                    values=region_counts.values,
                    title=f'시군구별 {measure_type} 트리맵'
                )
                fig.update_layout(height=500)
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("📊 통계 요약")
            st.metric("최대", f"{region_counts.max()}")
            st.metric("최소", f"{region_counts.min()}")
            st.metric("평균", f"{region_counts.mean():.1f}")
            st.metric("중앙값", f"{region_counts.median():.1f}")
            
            st.markdown("---")
            st.subheader("🏆 Top 5")
            for idx, (region, value) in enumerate(region_counts.head(5).items(), 1):
                st.write(f"{idx}. **{region}**: {value}")

# =====================
# 건축물 유형별 분석
# =====================
def show_building_type_analysis(df_construction, df_purpose):
    """건축물 유형별 분석"""
    st.header("🏗️ 건축물 유형별 분석")
    
    # 건수 데이터만
    count_df = df_construction[df_construction['Measures'] == '건수'].copy()
    
    # 숫자형 컬럼 (건축 유형)
    numeric_cols = count_df.select_dtypes(include=[np.number]).columns.tolist()
    
    if numeric_cols:
        # 유형별 총합
        building_types = {}
        for col in numeric_cols:
            total = count_df[col].sum()
            if total > 0:
                building_types[col] = total
        
        if building_types:
            # 정렬
            building_series = pd.Series(building_types).sort_values(ascending=False)
            
            # Top N 선택
            top_n = st.slider("표시할 상위 항목 수", 5, min(30, len(building_series)), 15)
            top_data = building_series.head(top_n)
            
            # 차트 유형
            chart_type = st.radio(
                "차트 유형",
                ["수평 막대", "수직 막대", "도넛 차트"],
                horizontal=True
            )
            
            if chart_type == "수평 막대":
                fig = px.bar(
                    x=top_data.values,
                    y=top_data.index,
                    orientation='h',
                    labels={'x': '건수', 'y': '건축물 유형'},
                    title=f'건축물 유형별 착공 건수 (상위 {top_n}개)',
                    color=top_data.values,
                    color_continuous_scale='Oranges'
                )
                fig.update_layout(height=600, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            
            elif chart_type == "수직 막대":
                fig = px.bar(
                    x=top_data.index,
                    y=top_data.values,
                    labels={'x': '건축물 유형', 'y': '건수'},
                    title=f'건축물 유형별 착공 건수 (상위 {top_n}개)',
                    color=top_data.values,
                    color_continuous_scale='Viridis'
                )
                fig.update_layout(height=600, showlegend=False)
                fig.update_xaxes(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
            
            else:  # 도넛 차트
                fig = go.Figure(data=[go.Pie(
                    labels=top_data.index,
                    values=top_data.values,
                    hole=.4
                )])
                fig.update_layout(
                    title=f'건축물 유형별 비율 (상위 {top_n}개)',
                    height=600
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # 데이터 테이블
            with st.expander("📋 상세 데이터 보기"):
                df_display = pd.DataFrame({
                    '건축물 유형': top_data.index,
                    '건수': top_data.values,
                    '비율(%)': (top_data.values / top_data.sum() * 100).round(2)
                })
                st.dataframe(df_display, use_container_width=True)

# =====================
# 사업주체별 분석
# =====================
def show_business_analysis(df_business):
    """사업주체별 분석"""
    st.header("👥 사업주체별 분석")
    
    if df_business.empty or 'Measures' not in df_business.columns:
        st.warning("사업주체별 데이터가 없습니다.")
        return
    
    # 건수 데이터
    count_df = df_business[df_business['Measures'] == '건수'].copy()
    numeric_cols = count_df.select_dtypes(include=[np.number]).columns.tolist()
    
    if numeric_cols:
        entity_data = {}
        for col in numeric_cols:
            total = count_df[col].sum()
            if total > 0:
                entity_data[col] = total
        
        if entity_data:
            entity_series = pd.Series(entity_data).sort_values(ascending=False)
            
            col1, col2 = st.columns([3, 2])
            
            with col1:
                # Plotly 도넛 차트
                fig = go.Figure(data=[go.Pie(
                    labels=entity_series.index,
                    values=entity_series.values,
                    hole=.5,
                    marker_colors=px.colors.qualitative.Pastel
                )])
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(
                    title='사업주체별 건축 착공 비율',
                    height=500
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("📊 사업주체별 건수")
                for entity, value in entity_series.items():
                    percentage = (value / entity_series.sum() * 100)
                    st.metric(
                        entity,
                        f"{int(value)}건",
                        f"{percentage:.1f}%"
                    )

# =====================
# 교차 분석
# =====================
def show_cross_analysis(df_region_purpose):
    """시군구 × 용도 교차 분석"""
    st.header("📍 시군구별 × 용도별 교차 분석")
    
    if df_region_purpose.empty or 'Measures' not in df_region_purpose.columns:
        st.warning("교차 분석 데이터가 없습니다.")
        return
    
    count_df = df_region_purpose[df_region_purpose['Measures'] == '건수'].copy()
    
    if '시군구코드명' in count_df.columns:
        numeric_cols = count_df.select_dtypes(include=[np.number]).columns.tolist()
        
        if numeric_cols:
            pivot_data = count_df.set_index('시군구코드명')[numeric_cols].fillna(0)
            
            if not pivot_data.empty:
                # Plotly 히트맵
                fig = px.imshow(
                    pivot_data,
                    labels=dict(x="건축물 용도", y="시군구", color="착공 건수"),
                    x=pivot_data.columns,
                    y=pivot_data.index,
                    color_continuous_scale='YlOrRd',
                    aspect="auto"
                )
                fig.update_layout(
                    title='시군구별 × 용도별 건축 착공 현황',
                    height=600
                )
                fig.update_xaxes(side="bottom")
                st.plotly_chart(fig, use_container_width=True)
                
                # 데이터 테이블
                with st.expander("📋 상세 데이터 보기"):
                    st.dataframe(pivot_data, use_container_width=True)

# =====================
# 연면적 분석
# =====================
def show_area_analysis(df_construction):
    """연면적 분석"""
    st.header("📐 연면적 통계 분석")
    
    area_df = df_construction[df_construction['Measures'] == '연면적(㎡)'].copy()
    
    if '시군구코드명' in area_df.columns:
        numeric_cols = area_df.select_dtypes(include=[np.number]).columns.tolist()
        
        if numeric_cols:
            region_area = {}
            for region in area_df['시군구코드명'].unique():
                if pd.notna(region):
                    region_data = area_df[area_df['시군구코드명'] == region][numeric_cols]
                    total_area = region_data.sum().sum()
                    if total_area > 0:
                        region_area[region] = total_area
            
            if region_area:
                area_series = pd.Series(region_area).sort_values(ascending=False)
                
                # Plotly 막대 그래프
                fig = px.bar(
                    x=area_series.index,
                    y=area_series.values,
                    labels={'x': '시군구', 'y': '연면적 (㎡)'},
                    title='시군구별 총 건축 연면적',
                    color=area_series.values,
                    color_continuous_scale='Greens'
                )
                fig.update_layout(height=600, showlegend=False)
                fig.update_xaxes(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
                
                # 통계
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("총 연면적", f"{area_series.sum():,.0f}㎡")
                with col2:
                    st.metric("평균 연면적", f"{area_series.mean():,.0f}㎡")
                with col3:
                    st.metric("최대 연면적", f"{area_series.max():,.0f}㎡")

# =====================
# 종합 대시보드
# =====================
def show_comprehensive_dashboard(df_construction, df_region_purpose, df_business):
    """종합 대시보드"""
    st.header("📊 종합 대시보드")
    
    # KPI
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_count = len(df_construction[df_construction['Measures'] == '건수'])
        st.metric("총 착공 건수", f"{total_count}건", delta=None)
    
    with col2:
        region_count = df_construction['시군구코드명'].nunique()
        st.metric("시군구 수", f"{region_count}개")
    
    with col3:
        area_df = df_construction[df_construction['Measures'] == '연면적(㎡)']
        numeric_cols = area_df.select_dtypes(include=[np.number]).columns
        total_area = area_df[numeric_cols].sum().sum()
        st.metric("총 연면적", f"{total_area:,.0f}㎡")
    
    with col4:
        dong_count = len(df_construction[df_construction['Measures'] == '동수'])
        st.metric("총 동수", f"{dong_count}동")
    
    st.markdown("---")
    
    # 차트 그리드
    col1, col2 = st.columns(2)
    
    with col1:
        # 지역별 Top 5
        count_df = df_construction[df_construction['Measures'] == '건수']
        if '시군구코드명' in count_df.columns:
            region_counts = count_df.groupby('시군구코드명').size().sort_values(ascending=False).head(5)
            
            fig = px.bar(
                x=region_counts.values,
                y=region_counts.index,
                orientation='h',
                title='지역별 착공 건수 Top 5',
                color=region_counts.values,
                color_continuous_scale='Blues'
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 사업주체별 비율
        if not df_business.empty and 'Measures' in df_business.columns:
            count_df = df_business[df_business['Measures'] == '건수']
            numeric_cols = count_df.select_dtypes(include=[np.number]).columns.tolist()
            
            if numeric_cols:
                entity_data = {}
                for col in numeric_cols:
                    total = count_df[col].sum()
                    if total > 0:
                        entity_data[col] = total
                
                if entity_data:
                    fig = px.pie(
                        values=list(entity_data.values()),
                        names=list(entity_data.keys()),
                        title='사업주체별 비율',
                        hole=0.4
                    )
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)

# =====================
# 데이터 다운로드
# =====================
def show_download_page(df_construction, df_region_purpose, df_business, df_purpose):
    """데이터 다운로드 페이지"""
    st.header("📥 데이터 다운로드")
    
    st.markdown("### 원하는 데이터를 CSV 형식으로 다운로드하세요")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("건축종별 데이터")
        csv1 = df_construction.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 건축종별 다운로드",
            data=csv1,
            file_name="건축종별_데이터.csv",
            mime="text/csv"
        )
        
        st.subheader("시군용도별 데이터")
        csv2 = df_region_purpose.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 시군용도별 다운로드",
            data=csv2,
            file_name="시군용도별_데이터.csv",
            mime="text/csv"
        )
    
    with col2:
        st.subheader("사업주체별 데이터")
        csv3 = df_business.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 사업주체별 다운로드",
            data=csv3,
            file_name="사업주체별_데이터.csv",
            mime="text/csv"
        )
        
        st.subheader("용도별 데이터")
        csv4 = df_purpose.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 용도별 다운로드",
            data=csv4,
            file_name="용도별_데이터.csv",
            mime="text/csv"
        )

# =====================
# 실행
# =====================
if __name__ == "__main__":
    main()
