# 每日股票短线筛选系统

## 功能介绍
每天上午9点自动运行，推荐5只适合短线的A股和5只适合短线的港股。

## 筛选策略
系统根据以下技术指标进行筛选：

1. **涨跌幅适中**（-3% 到 5%）：避免追高和超跌
2. **成交量放大**（换手率 2%-10%）：有资金关注
3. **振幅较大**（≥3%）：有波动空间
4. **市盈率合理**（5-50）：避免亏损股和高估值
5. **价格区间**（5-50元）：适合短线操作
6. **流通市值适中**（20-300亿）：流动性好

## 文件说明

```
Claw/
├── stock_screener.py      # 主程序
├── requirements.txt        # Python依赖包
├── com.stock.screener.plist # 定时任务配置
└── stock_reports/          # 报告输出目录
```

## 使用方法

### 手动运行
```bash
cd /Users/wuzhiwei/WorkBuddy/Claw
python3 stock_screener.py
```

### 自动运行
系统已设置为每天上午9点自动运行，无需手动操作。

### 查看日志
```bash
# 查看运行日志
cat /Users/wuzhiwei/WorkBuddy/Claw/stock_reports/screener.log

# 查看错误日志
cat /Users/wuzhiwei/WorkBuddy/Claw/stock_reports/screener_error.log
```

### 查看报告
每次运行后，报告会保存在 `stock_reports/` 目录下，文件名格式为：
`stock_report_YYYYMMDD_HHMMSS.txt`

例如：`stock_report_20260310_093215.txt`

## 管理定时任务

### 停止定时任务
```bash
cd /Users/wuzhiwei/WorkBuddy/Claw
launchctl unload com.stock.screener.plist
```

### 重新启动定时任务
```bash
cd /Users/wuzhiwei/WorkBuddy/Claw
launchctl load com.stock.screener.plist
```

### 查看任务状态
```bash
launchctl list | grep stock.screener
```

## 依赖包
- akshare: 获取股票数据
- pandas: 数据处理
- requests: 网络请求
- beautifulsoup4: 解析网页

## 风险提示
⚠️ **重要声明**
1. 本系统基于技术指标自动筛选，仅供参考，不构成投资建议
2. 股市有风险，投资需谨慎
3. 短线操作风险较大，请严格控制仓位和止损
4. 建议结合基本面分析和市场情绪综合判断
5. 本系统为自动化工具，不承担任何投资损失责任

## 技术支持
如需调整筛选策略或修改运行时间，可以编辑：
- `stock_screener.py` - 修改筛选逻辑
- `com.stock.screener.plist` - 修改运行时间
