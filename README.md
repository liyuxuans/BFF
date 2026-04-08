# Solana Meme Bot（结构化重构版）

你要的 3 天测试能力已加上：程序会按当前买卖规则运行，并把每笔平仓结果输出到 CSV：

`Token | Entry | Exit | PnL | MaxPnL | Drawdown`

## 架构
- `bot/config.py`：环境变量配置
- `bot/models.py`：数据模型（含持仓期间最大收益/最大回撤追踪）
- `bot/data_provider.py`：行情源（DexScreener）
- `bot/strategy.py`：入场策略 + 仓位计算
- `bot/risk.py`：止损/止盈/追踪止损/日亏损限制
- `bot/execution.py`：执行层（默认 DryRun）
- `bot/trade_logger.py`：交易记录 CSV 输出
- `bot/engine.py`：主引擎
- `sol_meme_bot.py`：入口（默认跑 72 小时）

## 运行 3 天测试
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
DRY_RUN=true RUN_DURATION_HOURS=72 TRADE_LOG_PATH=logs/trades_3d.csv python sol_meme_bot.py
```

## 输出格式
CSV 列为：
- `Token`
- `Entry`
- `Exit`
- `PnL`
- `MaxPnL`
- `Drawdown`

## 注意
- 这是模拟执行（DryRun），不会真实上链交易。
- 我在当前会话里不能持续在线运行 3 天，但代码已支持你本地/服务器完整跑满 72 小时并记录明细。
