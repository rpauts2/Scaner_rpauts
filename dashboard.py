"""
Streamlit Dashboard для мониторинга сканера вилок
Запуск: streamlit run dashboard.py
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os

# Конфигурация страницы
st.set_page_config(
    page_title="Vilki Scanner Dashboard",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Заголовок
st.title("🎯 Vilki Scanner Dashboard")
st.markdown("**Мониторинг арбитражных ставок в реальном времени**")

# Сайдбар
st.sidebar.header("⚙️ Настройки")

# Путь к данным
data_path = st.sidebar.text_input("Путь к данным", value="data/stats.json")

# Автообновление
auto_refresh = st.sidebar.checkbox("Автообновление", value=True)
refresh_interval = st.sidebar.slider("Интервал (сек)", 5, 60, 30)

# Сайдбар: быстрая статистика
st.sidebar.subheader("📊 Быстрая статистика")

# Загрузка данных
@st.cache_data(ttl=refresh_interval)
def load_data(path: str) -> dict:
    """Загрузка данных из JSON"""
    if not os.path.exists(path):
        return {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {}

data = load_data(data_path)

# Если данных нет — показываем заглушку
if not data:
    st.info("📭 Данные не найдены. Запустите сканер для сбора статистики.")
    
    # Демо-данные для примера
    if st.button("Показать демо-данные"):
        st.session_state.demo_mode = True
        st.rerun()
else:
    st.session_state.demo_mode = False

# Демо-режим
if st.session_state.get("demo_mode", False):
    data = {
        "total_bankroll": 150000,
        "total_profit": 25000,
        "total_staked": 500000,
        "overall_roi": 5.0,
        "total_bets": 245,
        "win_rate": 68.5,
        "bookmakers": {
            "marathon": {"balance": 45000, "profit": 8000, "roi": 21.3, "bets_count": 85},
            "pinnacle": {"balance": 55000, "profit": 12000, "roi": 27.8, "bets_count": 95},
            "fonbet": {"balance": 35000, "profit": 3500, "roi": 11.1, "bets_count": 45},
            "olimp": {"balance": 15000, "profit": 1500, "roi": 11.1, "bets_count": 20}
        },
        "daily_profit": [
            {"date": "2026-03-14", "profit": 1200},
            {"date": "2026-03-15", "profit": 1800},
            {"date": "2026-03-16", "profit": 950},
            {"date": "2026-03-17", "profit": 2100},
            {"date": "2026-03-18", "profit": 1650},
            {"date": "2026-03-19", "profit": 2300},
            {"date": "2026-03-20", "profit": 1500}
        ],
        "alerts": [
            {"type": "low_balance", "message": "Низкий баланс в olimp: 15000"},
            {"type": "high_balance", "message": "Пора вывести из pinnacle: 55000"}
        ]
    }

# Основная статистика
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="💰 Общий банк",
        value=f"{data.get('total_bankroll', 0):,} ₽",
        delta=f"+{data.get('total_profit', 0):,} ₽"
    )

with col2:
    st.metric(
        label="📈 ROI",
        value=f"{data.get('overall_roi', 0):.2f}%",
        delta=f"{data.get('win_rate', 0):.1f}% win rate"
    )

with col3:
    st.metric(
        label="🎯 Всего ставок",
        value=data.get('total_bets', 0),
        delta=f"Средний ROI: {data.get('overall_roi', 0):.1f}%"
    )

with col4:
    st.metric(
        label="📊 Прибыль",
        value=f"{data.get('total_profit', 0):,} ₽",
        delta=f"На ставку: {data.get('total_profit', 0) / max(data.get('total_bets', 1), 1):.0f} ₽"
    )

st.divider()

# Вкладки
tab1, tab2, tab3, tab4 = st.tabs(["📊 Букмекеры", "📈 Динамика", "⚠️ Алерты", "⚙️ Настройки"])

# Вкладка 1: Букмекеры
with tab1:
    st.subheader("📊 Статистика по букмекерам")
    
    bookmakers = data.get('bookmakers', {})
    
    if bookmakers:
        # Таблица
        df_data = []
        for name, stats in bookmakers.items():
            df_data.append({
                "Букмекер": name.title(),
                "Баланс": stats.get('balance', 0),
                "Прибыль": stats.get('profit', 0),
                "ROI": f"{stats.get('roi', 0):.1f}%",
                "Ставок": stats.get('bets_count', 0),
                "Win Rate": f"{stats.get('win_rate', 0):.1f}%"
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df, hide_index=True, use_container_width=True)
        
        # График: распределение банка
        col1, col2 = st.columns(2)
        
        with col1:
            fig_pie = px.pie(
                values=[s.get('balance', 0) for s in bookmakers.values()],
                names=list(bookmakers.keys()),
                title="Распределение банка по БК"
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            fig_bar = px.bar(
                x=list(bookmakers.keys()),
                y=[s.get('profit', 0) for s in bookmakers.values()],
                labels={"x": "Букмекер", "y": "Прибыль (₽)"},
                title="Прибыль по БК",
                color=[s.get('profit', 0) for s in bookmakers.values()],
                color_continuous_scale="RdYlGn"
            )
            st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("Нет данных по букмекерам")

# Вкладка 2: Динамика
with tab2:
    st.subheader("📈 Динамика прибыли")
    
    daily_profit = data.get('daily_profit', [])
    
    if daily_profit:
        df_daily = pd.DataFrame(daily_profit)
        df_daily['date'] = pd.to_datetime(df_daily['date'])
        
        # Линейный график
        fig_line = px.line(
            df_daily,
            x='date',
            y='profit',
            markers=True,
            title="Ежедневная прибыль",
            labels={"date": "Дата", "profit": "Прибыль (₽)"}
        )
        fig_line.update_traces(line_color='#00CC96')
        st.plotly_chart(fig_line, use_container_width=True)
        
        # Кумулятивная прибыль
        df_daily['cumulative'] = df_daily['profit'].cumsum()
        
        fig_area = px.area(
            df_daily,
            x='date',
            y='cumulative',
            title="Накопленная прибыль",
            labels={"date": "Дата", "cumulative": "Накопленная прибыль (₽)"}
        )
        fig_area.update_traces(fillcolor='rgba(0, 204, 150, 0.3)')
        st.plotly_chart(fig_area, use_container_width=True)
    else:
        st.info("Нет данных о динамике")

# Вкладка 3: Алерты
with tab3:
    st.subheader("⚠️ Алерты и уведомления")
    
    alerts = data.get('alerts', [])
    
    if alerts:
        for alert in alerts:
            alert_type = alert.get('type', 'info')
            message = alert.get('message', '')
            timestamp = alert.get('timestamp', '')
            
            if alert_type == 'low_balance':
                st.error(f"⚠️ {message}")
            elif alert_type == 'high_balance':
                st.warning(f"💰 {message}")
            elif alert_type == 'bet_error':
                st.error(f"❌ {message}")
            else:
                st.info(f"ℹ️ {message}")
    else:
        st.success("✅ Нет активных алертов")
    
    # Рекомендации по ребалансировке
    rebalance = data.get('rebalance_recommendations', [])
    if rebalance:
        st.subheader("💡 Рекомендации по ребалансировке")
        for rec in rebalance:
            if rec.get('type') == 'withdraw':
                st.warning(
                    f"📤 Вывести {rec.get('amount', 0):,} ₽ из {rec.get('bookmaker', '').title()}"
                )
            else:
                st.info(
                    f"📥 Внести {rec.get('amount', 0):,} ₽ в {rec.get('bookmaker', '').title()}"
                )

# Вкладка 4: Настройки
with tab4:
    st.subheader("⚙️ Настройки дашборда")
    
    st.write("### Экспорт данных")
    
    if st.button("📥 Экспортировать в JSON"):
        st.json(data)
    
    st.write("### Период обновления")
    st.write(f"Текущий интервал: **{refresh_interval} секунд**")
    
    st.write("### О дашборде")
    st.info("""
    **Vilki Scanner Dashboard v0.1.0**
    
    Мониторинг арбитражных ставок в реальном времени.
    
    - Общий банк и ROI
    - Статистика по букмекерам
    - Динамика прибыли
    - Алерты и рекомендации
    """)

# Футер
st.divider()
st.caption(
    f"Последнее обновление: {datetime.utcnow().strftime('%H:%M:%S')} | "
    f"Данные: {data_path}"
)

# Автообновление
if auto_refresh:
    st.rerun()
