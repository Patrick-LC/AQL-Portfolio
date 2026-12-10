# AQL（Adaptive Quant Lab）

AQL 從 BTC／ETH 行情出發，辨識盤勢、選擇適用策略，並追蹤模擬訊號。這個案例聚焦兩個工程問題：盤勢變了，怎麼避免沿用已不適用的進場規則？同一筆訊號重送時，怎麼避免重複記帳？

- [系統架構](architecture/README.md)：從行情到選策、通知與結果帳本。
- [自動化流程](agent-workflow/README.md)：研究候選、選策和實際訊號的狀態各自記錄。
- [驗收案例](validation-reports/README.md)：不進場、結果重播及衝突處理。
- [畫面示意](screenshots/README.md) · [Python 範例](code-examples/signal_ledger.py)

此倉庫僅公開設計摘要與獨立合成範例，不含正式原始碼、帳戶資料或憑證。PAPER 記錄訊號及結果，不代表交易所訂單或成交；未啟用實盤。
