#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日股票筛选系统
每天9点运行，推荐5只A股短线和5只港股短线
"""

import akshare as ak
import pandas as pd
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import json
import time
import os
from typing import List, Dict, Tuple


class StockScreener:
    """股票筛选器"""

    def __init__(self):
        self.results_dir = os.path.join(os.path.dirname(__file__), "stock_reports")
        os.makedirs(self.results_dir, exist_ok=True)

    def get_a_stock_list(self) -> pd.DataFrame:
        """获取A股列表"""
        print("正在获取A股列表...")
        try:
            # 获取A股实时行情
            df = ak.stock_zh_a_spot_em()
            print(f"获取到 {len(df)} 只A股")
            return df
        except Exception as e:
            print(f"获取A股列表失败: {e}")
            return pd.DataFrame()

    def get_hk_stock_list(self) -> pd.DataFrame:
        """获取港股列表"""
        print("正在获取港股列表...")
        try:
            # 获取港股实时行情
            df = ak.stock_hk_spot_em()
            print(f"获取到 {len(df)} 只港股")
            return df
        except Exception as e:
            print(f"获取港股列表失败: {e}")
            return pd.DataFrame()

    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算技术指标（短线筛选策略）
        """
        print("正在计算技术指标...")

        # A股和港股的字段不同，统一处理
        if '最新价' in df.columns:
            price_col = '最新价'
            change_pct_col = '涨跌幅'
            volume_col = '成交量'
            turnover_col = '换手率'
            amplitude_col = '振幅'
            pe_col = '市盈率-动态'
            code_col = '代码'
            name_col = '名称'
        elif '今开' in df.columns:  # 港股
            price_col = '最新价'
            change_pct_col = '涨跌幅'
            volume_col = '成交量'
            turnover_col = None
            amplitude_col = None
            pe_col = None
            code_col = '代码'
            name_col = '名称'

        # 添加筛选分数
        df['筛选分数'] = 0

        # 策略1: 涨跌幅适中（-3% 到 5%之间，避免追高和超跌）
        if change_pct_col in df.columns:
            df.loc[(df[change_pct_col] >= -3) & (df[change_pct_col] <= 5), '筛选分数'] += 20

        # 策略2: 有成交量放大（换手率 2%-10%）
        if turnover_col in df.columns:
            df.loc[(df[turnover_col] >= 2) & (df[turnover_col] <= 10), '筛选分数'] += 20

        # 策略3: 振幅较大（有波动空间）
        if amplitude_col in df.columns:
            df.loc[df[amplitude_col] >= 3, '筛选分数'] += 15

        # 策略4: 市盈率合理（5-50之间，避免亏损股和高估值）
        if pe_col in df.columns:
            df.loc[(df[pe_col] >= 5) & (df[pe_col] <= 50), '筛选分数'] += 15

        # 策略5: 价格区间（5-50元，适合短线操作）
        if price_col in df.columns:
            df.loc[(df[price_col] >= 5) & (df[price_col] <= 50), '筛选分数'] += 15

        # 策略6: 流通市值适中（20-300亿）
        if '总市值' in df.columns:
            df.loc[(df['总市值'] >= 20) & (df['总市值'] <= 300), '筛选分数'] += 15

        return df

    def screen_stocks(self, df: pd.DataFrame, stock_type: str, top_n: int = 5) -> pd.DataFrame:
        """筛选股票"""
        print(f"\n正在筛选{stock_type}...")

        # 计算指标
        df = self.calculate_indicators(df)

        # 按分数排序
        df_sorted = df.sort_values(by='筛选分数', ascending=False)

        # 排除ST股票和停牌股票
        if '名称' in df_sorted.columns:
            df_sorted = df_sorted[~df_sorted['名称'].str.contains('ST|停牌|退', na=False)]

        # 取前N只
        top_stocks = df_sorted.head(top_n)

        print(f"筛选出 {len(top_stocks)} 只{stock_type}")
        return top_stocks

    def fetch_news(self, stock_code: str, stock_name: str) -> List[Dict]:
        """抓取股票相关资讯"""
        try:
            # 使用搜索引擎查找相关资讯
            search_url = f"https://www.baidu.com/s?wd={stock_name} 股票 最新消息"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }

            response = requests.get(search_url, headers=headers, timeout=5)
            response.encoding = 'utf-8'

            soup = BeautifulSoup(response.text, 'html.parser')

            # 这里可以进一步解析新闻链接
            # 由于反爬限制，这里只做简单示意
            return []

        except Exception as e:
            print(f"抓取 {stock_name} 资讯失败: {e}")
            return []

    def fetch_market_news(self) -> List[str]:
        """获取市场要闻"""
        print("\n正在获取市场要闻...")

        news_list = []

        try:
            # 获取东方财富网的今日要闻
            url = "https://finance.eastmoney.com/a/cjtd.html"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=10)
            response.encoding = 'utf-8'

            soup = BeautifulSoup(response.text, 'html.parser')

            # 提取新闻标题
            news_items = soup.select('.list-content li a')[:10]

            for item in news_items:
                title = item.get_text(strip=True)
                if title:
                    news_list.append(title)

            print(f"获取到 {len(news_list)} 条市场要闻")

        except Exception as e:
            print(f"获取市场要闻失败: {e}")

        return news_list

    def generate_report(self, a_stocks: pd.DataFrame, h_stocks: pd.DataFrame, news: List[str]) -> str:
        """生成每日推荐报告（文本格式）"""
        today = datetime.now().strftime("%Y-%m-%d")
        report_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        report = f"""
{'='*80}
                        每日股票短线推荐报告
{'='*80}

生成时间: {report_time}
筛选日期: {today}

{'─'*80}
                          A股短线推荐 (5只)
{'─'*80}

"""

        # A股推荐
        if not a_stocks.empty:
            for idx, row in a_stocks.iterrows():
                report += f"""
【推荐 {idx+1}】
代码: {row.get('代码', 'N/A')}
名称: {row.get('名称', 'N/A')}
价格: {row.get('最新价', 'N/A')}
涨跌: {row.get('涨跌幅', 'N/A')}%
换手率: {row.get('换手率', 'N/A')}%
振幅: {row.get('振幅', 'N/A')}%
市盈率: {row.get('市盈率-动态', 'N/A')}
市值: {row.get('总市值', 'N/A')}亿
筛选分数: {row.get('筛选分数', 'N/A')}

推荐理由:
- 筛选分数较高，符合短线技术指标要求
- 涨跌幅适中，有操作空间
- 关注成交量变化和市场情绪

{'─'*40}
"""
        else:
            report += "暂无符合条件的A股推荐\n"

        report += f"\n{'─'*80}\n                          港股短线推荐 (5只)\n{'─'*80}\n\n"

        # 港股推荐
        if not h_stocks.empty:
            for idx, row in h_stocks.iterrows():
                report += f"""
【推荐 {idx+1}】
代码: {row.get('代码', 'N/A')}
名称: {row.get('名称', 'N/A')}
价格: {row.get('最新价', 'N/A')}
涨跌: {row.get('涨跌幅', 'N/A')}%
市值: {row.get('总市值', 'N/A')}亿
筛选分数: {row.get('筛选分数', 'N/A')}

推荐理由:
- 筛选分数较高，符合短线技术指标要求
- 适合短线操作
- 关注市场动向

{'─'*40}
"""
        else:
            report += "暂无符合条件的港股推荐\n"

        # 市场要闻
        report += f"\n{'─'*80}\n                          市场要闻\n{'─'*80}\n\n"

        if news:
            for idx, news_item in enumerate(news, 1):
                report += f"{idx}. {news_item}\n"
        else:
            report += "暂无市场要闻\n"

        # 风险提示
        report += f"""

{'─'*80}
                          风险提示
{'─'*80}

1. 本推荐基于技术指标筛选，仅供参考，不构成投资建议
2. 股市有风险，投资需谨慎
3. 短线操作风险较大，请严格控制仓位和止损
4. 建议结合基本面分析和市场情绪综合判断
5. 本系统为自动化工具，不承担任何投资损失责任

{'='*80}
"""

        return report

    def generate_json_report(self, a_stocks: pd.DataFrame, h_stocks: pd.DataFrame, news: List[str]) -> dict:
        """生成JSON格式报告（用于网页显示）"""
        today = datetime.now().strftime("%Y-%m-%d")
        report_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 处理A股数据
        a_stocks_list = []
        if not a_stocks.empty:
            for _, row in a_stocks.iterrows():
                a_stocks_list.append({
                    "code": row.get('代码', ''),
                    "name": row.get('名称', ''),
                    "price": float(row.get('最新价', 0)) if pd.notna(row.get('最新价')) else 0,
                    "change": float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅')) else 0,
                    "turnover": float(row.get('换手率', 0)) if pd.notna(row.get('换手率')) else 0,
                    "amplitude": float(row.get('振幅', 0)) if pd.notna(row.get('振幅')) else 0,
                    "pe": float(row.get('市盈率-动态', 0)) if pd.notna(row.get('市盈率-动态')) else 0,
                    "score": int(row.get('筛选分数', 0))
                })

        # 处理港股数据
        h_stocks_list = []
        if not h_stocks.empty:
            for _, row in h_stocks.iterrows():
                h_stocks_list.append({
                    "code": row.get('代码', ''),
                    "name": row.get('名称', ''),
                    "price": float(row.get('最新价', 0)) if pd.notna(row.get('最新价')) else 0,
                    "change": float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅')) else 0,
                    "score": int(row.get('筛选分数', 0))
                })

        return {
            "date": today,
            "updateTime": report_time,
            "aStocks": a_stocks_list,
            "hkStocks": h_stocks_list,
            "news": news
        }

    def save_report(self, report: str, json_report: dict = None):
        """保存报告"""
        today = datetime.now().strftime("%Y%m%d")
        timestamp = datetime.now().strftime("%H%M%S")
        filename = f"stock_report_{today}_{timestamp}.txt"
        filepath = os.path.join(self.results_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report)

        print(f"\n报告已保存至: {filepath}")

        # 同时保存JSON格式报告
        if json_report:
            json_filename = f"stock_report_{today}_{timestamp}.json"
            json_filepath = os.path.join(self.results_dir, json_filename)
            with open(json_filepath, 'w', encoding='utf-8') as f:
                json.dump(json_report, f, ensure_ascii=False, indent=2)
            print(f"JSON报告已保存至: {json_filepath}")

    def run(self):
        """运行筛选系统"""
        print("=" * 60)
        print("每日股票短线筛选系统启动")
        print(f"运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)

        # 获取市场要闻
        news = self.fetch_market_news()

        # 获取A股列表
        a_df = self.get_a_stock_list()

        # 筛选A股
        a_stocks = pd.DataFrame()
        if not a_df.empty:
            a_stocks = self.screen_stocks(a_df, "A股", top_n=5)

        # 获取港股列表
        h_df = self.get_hk_stock_list()

        # 筛选港股
        h_stocks = pd.DataFrame()
        if not h_df.empty:
            h_stocks = self.screen_stocks(h_df, "港股", top_n=5)

        # 生成报告
        report = self.generate_report(a_stocks, h_stocks, news)

        # 生成JSON报告
        json_report = self.generate_json_report(a_stocks, h_stocks, news)

        # 打印报告
        print("\n")
        print(report)

        # 保存报告
        self.save_report(report, json_report)

        print("\n" + "=" * 60)
        print("筛选完成！")
        print("=" * 60)

        # 自动上传到 GitHub
        try:
            from upload_to_github import GitHubUploader
            uploader = GitHubUploader()
            uploader.upload_latest_report()
        except Exception as e:
            print(f"\n自动上传失败: {e}")
            print("你可以手动运行: python3 upload_to_github.py")


if __name__ == "__main__":
    screener = StockScreener()
    screener.run()
