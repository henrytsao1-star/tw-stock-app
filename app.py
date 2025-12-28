import sqlite3
import pandas as pd
import streamlit as st
# ... 保持之前的 import ...

# --- 資料庫初始化 ---
def init_db():
    conn = sqlite3.connect('stock_history.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS scan_results
                 (date TEXT, ticker TEXT, name TEXT, price REAL, gain REAL, days INTEGER, score INTEGER)''')
    conn.commit()
    conn.close()

def save_to_db(df, date_str):
    conn = sqlite3.connect('stock_history.db')
    # 先刪除同日舊資料避免重複
    conn.execute("DELETE FROM scan_results WHERE date=?", (date_str,))
    df['date'] = date_str
    df.to_sql('scan_results', conn, if_exists='append', index=False)
    conn.commit()
    conn.close()

def load_history():
    conn = sqlite3.connect('stock_history.db')
    df = pd.read_sql("SELECT * FROM scan_results ORDER BY date DESC", conn)
    conn.close()
    return df

# --- 在 Streamlit Tab 2 顯示歷史 ---
with tab2:
    st.subheader("歷史 7 日分析紀錄")
    history_df = load_history()
    if not history_df.empty:
        available_dates = history_df['date'].unique()[:7] # 只取最近7天
        for d in available_dates:
            daily_data = history_df[history_df['date'] == d]
            with st.expander(f"📅 {d} 的掃描結果 ({len(daily_data)} 檔)"):
                st.dataframe(daily_data)
                
                # 自動產製該日 Excel 下載按鈕
                towrite = io.BytesIO()
                daily_data.to_excel(towrite, index=False)
                st.download_button(label=f"下載 {d} Excel", data=towrite.getvalue(), file_name=f"Report_{d}.xlsx", key=d)
    else:
        st.write("目前尚無歷史紀錄，請先執行今日掃描。")
