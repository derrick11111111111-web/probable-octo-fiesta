import pandas as pd

print("1. 正在读取 CSV 和 Excel 文件...")
df_tickets = pd.read_csv('Fringe2025AllTicketsSold-POST-FRINGE-CLEAN-for-UofE (1).csv')
df_api = pd.read_excel('events-2026-02-02-01-03-59.xlsx')

print("2. 正在合并数据...")
df_tickets['Show Code'] = df_tickets['Show Code'].astype(str)
df_api['Code'] = df_api['Code'].astype(str)
merged_df = pd.merge(df_tickets, df_api, left_on='Show Code', right_on='Code', how='left')

print("3. 正在提取有用的列进行瘦身...")
cols_to_keep = ['Show Code', 'Ticket Face Value', 'Transaction Date', 'Genre', 'Artist type', 'type']
df_slim = merged_df[cols_to_keep]

print("4. 正在保存为高度压缩的 Parquet 格式...")
df_slim.to_parquet('FringeMergedData.parquet')

print("🎉 大功告成！快去看看 FringeMergedData.parquet 有多小！")