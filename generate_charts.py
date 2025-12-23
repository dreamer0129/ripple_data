#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ripple 市场研究报告图表生成脚本
使用matplotlib和seaborn生成专业数据可视化图表
"""

import json
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from pathlib import Path
from collections import Counter
import numpy as np
from datetime import datetime

# 设置中文字体支持
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei', 'Noto Sans CJK SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# McKinsey/BCG 配色方案
COLORS = {
    'primary': '#0073e6',  # 主蓝色
    'secondary': '#00a5e5',  # 浅蓝色
    'accent': '#ff6b35',  # 橙色强调
    'success': '#28a745',  # 绿色
    'warning': '#ffc107',  # 黄色
    'danger': '#dc3545',  # 红色
    'dark': '#343a40',  # 深灰
    'light': '#f8f9fa',  # 浅灰
    'palette': ['#0073e6', '#00a5e5', '#ff6b35', '#28a745', '#ffc107',
                '#dc3545', '#6c757d', '#17a2b8', '#6610f2', '#e83e8c']
}

# 设置样式
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams.update({'font.size': 10})

# 重新设置中文字体（在样式设置之后，确保不被覆盖）
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei', 'Noto Sans CJK SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class RippleChartGenerator:
    """Ripple报告图表生成器"""

    def __init__(self, data_dir='extracted_data', output_dir='report_figures'):
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # 加载数据
        self.load_data()

    def load_data(self):
        """加载所有提取的数据"""
        print("加载数据文件...")

        with open(self.data_dir / 'statistics_summary.json', 'r', encoding='utf-8') as f:
            self.stats = json.load(f)

        with open(self.data_dir / 'articles_metadata.json', 'r', encoding='utf-8') as f:
            self.articles = json.load(f)

        with open(self.data_dir / 'numeric_data.json', 'r', encoding='utf-8') as f:
            self.numeric_data = json.load(f)

        with open(self.data_dir / 'geographic_data.json', 'r', encoding='utf-8') as f:
            self.geo_data = json.load(f)

        with open(self.data_dir / 'partner_data.json', 'r', encoding='utf-8') as f:
            self.partner_data = json.load(f)

        with open(self.data_dir / 'product_mentions.json', 'r', encoding='utf-8') as f:
            self.product_mentions = json.load(f)

        with open(self.data_dir / 'timeline_data.json', 'r', encoding='utf-8') as f:
            self.timeline_data = json.load(f)

        with open(self.data_dir / 'quarterly_data.json', 'r', encoding='utf-8') as f:
            self.quarterly_data = json.load(f)

        with open(self.data_dir / 'regulatory_data.json', 'r', encoding='utf-8') as f:
            self.regulatory_data = json.load(f)

        print(f"✓ 数据加载完成")

    def save_fig(self, name, dpi=300, bbox_inches='tight'):
        """保存图表"""
        filepath = self.output_dir / f"{name}.png"
        plt.savefig(filepath, dpi=dpi, bbox_inches=bbox_inches, facecolor='white')
        plt.close()
        print(f"  ✓ 已生成: {name}.png")

    # ========== 时间序列图表 ==========

    def chart_01_articles_by_year(self):
        """图表1：按年份的文章数量"""
        years = sorted(self.stats['by_year'].items())
        years_list = [str(y[0]) for y in years]
        counts = [y[1] for y in years]

        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.bar(years_list, counts, color=COLORS['primary'], edgecolor='white', linewidth=1.5)

        # 在柱子上添加数值
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=10)

        ax.set_xlabel('年份', fontsize=12, fontweight='bold')
        ax.set_ylabel('文章数量', fontsize=12, fontweight='bold')
        ax.set_title('Ripple 官方博客文章发布趋势 (2014-2025)', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()
        self.save_fig('01_articles_by_year')

    def chart_02_articles_by_relevance(self):
        """图表2：按支付相关度分类的文章分布"""
        relevance_data = self.stats['by_relevance']
        labels = ['高度相关', '中度相关', '低度相关']
        sizes = [
            relevance_data.get('🔴 高度相关', 0),
            relevance_data.get('🟡 中度相关', 0),
            relevance_data.get('⚪ 低度相关', 0)
        ]
        colors_pie = [COLORS['primary'], COLORS['secondary'], COLORS['light']]
        explode = (0.05, 0, 0)

        fig, ax = plt.subplots(figsize=(10, 8))
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                          colors=colors_pie, explode=explode,
                                          startangle=90, textprops={'fontsize': 12})

        # 美化百分比文字
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(14)

        ax.set_title('博客文章支付相关度分布\n（基于关键词匹配数量）',
                    fontsize=14, fontweight='bold', pad=20)

        # 添加图例说明
        legend_labels = [
            f'高度相关 (5+关键词): {sizes[0]}篇',
            f'中度相关 (2-4关键词): {sizes[1]}篇',
            f'低度相关 (<2关键词): {sizes[2]}篇'
        ]
        ax.legend(legend_labels, loc='upper left', bbox_to_anchor=(1, 1))

        plt.tight_layout()
        self.save_fig('02_articles_by_relevance')

    def chart_03_product_mentions(self):
        """图表3：产品提及频率对比"""
        products = sorted(self.product_mentions.items(), key=lambda x: x[1], reverse=True)
        product_names = [p[0] for p in products]
        counts = [p[1] for p in products]

        fig, ax = plt.subplots(figsize=(12, 8))
        bars = ax.barh(product_names, counts, color=COLORS['palette'][:len(products)])

        # 添加数值标签
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(count, i, f'  {count}',
                   va='center', fontsize=10, fontweight='bold')

        ax.set_xlabel('提及次数', fontsize=12, fontweight='bold')
        ax.set_title('Ripple 产品/技术提及频率分析', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()
        self.save_fig('03_product_mentions')

    def chart_04_countries_frequency(self):
        """图表4：国家提及频率Top 15"""
        country_counts = Counter([c['name'] for c in self.geo_data['countries']])
        top_countries = country_counts.most_common(15)
        countries = [c[0] for c in top_countries]
        counts = [c[1] for c in top_countries]

        fig, ax = plt.subplots(figsize=(12, 8))
        bars = ax.barh(countries[::-1], counts[::-1], color=COLORS['accent'])

        # 添加数值标签
        for i, (bar, count) in enumerate(zip(bars, counts[::-1])):
            ax.text(count, i, f'  {count}',
                   va='center', fontsize=10, fontweight='bold')

        ax.set_xlabel('提及次数', fontsize=12, fontweight='bold')
        ax.set_title('全球市场覆盖：国家提及频率 Top 15', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()
        self.save_fig('04_countries_frequency')

    def chart_05_regions_distribution(self):
        """图表5：地区分布"""
        region_counts = Counter([r['name'] for r in self.geo_data['regions']])
        regions = list(region_counts.keys())
        counts = list(region_counts.values())

        fig, ax = plt.subplots(figsize=(10, 8))
        wedges, texts, autotexts = ax.pie(counts, labels=regions,
                                          autopct='%1.1f%%',
                                          colors=COLORS['palette'],
                                          startangle=90,
                                          textprops={'fontsize': 10})

        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')

        ax.set_title('Ripple 全球地区覆盖分布', fontsize=14, fontweight='bold', pad=20)

        plt.tight_layout()
        self.save_fig('05_regions_distribution')

    def chart_06_partners_frequency(self):
        """图表6：合作伙伴提及频率Top 20"""
        partner_counts = {k: len(v['mentions']) for k, v in self.partner_data.items()}
        top_partners = sorted(partner_counts.items(), key=lambda x: x[1], reverse=True)[:20]
        partners = [p[0] for p in top_partners]
        counts = [p[1] for p in top_partners]

        fig, ax = plt.subplots(figsize=(14, 10))
        bars = ax.barh(partners[::-1], counts[::-1], color=COLORS['success'])

        for i, (bar, count) in enumerate(zip(bars, counts[::-1])):
            ax.text(count, i, f'  {count}',
                   va='center', fontsize=9, fontweight='bold')

        ax.set_xlabel('提及次数', fontsize=12, fontweight='bold')
        ax.set_title('Ripple 核心合作伙伴提及频率 Top 20', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()
        self.save_fig('06_partners_frequency')

    def chart_07_timeline_cumulative(self):
        """图表7：累积文章数量时间趋势"""
        # 按日期排序
        timeline_sorted = sorted([t for t in self.timeline_data if t['date']],
                                key=lambda x: x['date'])

        dates = [datetime.strptime(t['date'], '%Y-%m-%d') for t in timeline_sorted]
        cumulative = list(range(1, len(dates) + 1))

        fig, ax = plt.subplots(figsize=(14, 7))
        ax.plot(dates, cumulative, color=COLORS['primary'], linewidth=2.5, marker='o',
               markersize=3, markerfacecolor=COLORS['accent'], markeredgewidth=0)

        ax.fill_between(dates, cumulative, alpha=0.2, color=COLORS['primary'])

        ax.set_xlabel('日期', fontsize=12, fontweight='bold')
        ax.set_ylabel('累积文章数', fontsize=12, fontweight='bold')
        ax.set_title('Ripple 博客内容累积增长趋势 (2014-2025)', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(True, alpha=0.3)

        plt.xticks(rotation=45)
        plt.tight_layout()
        self.save_fig('07_timeline_cumulative')

    def chart_08_quarterly_trend(self):
        """图表8：季度发布趋势"""
        quarters = sorted(self.quarterly_data.keys())
        article_counts = [len(self.quarterly_data[q]) for q in quarters]

        # 只显示有数据的季度
        if len(quarters) > 30:
            quarters = quarters[-30:]
            article_counts = article_counts[-30:]

        fig, ax = plt.subplots(figsize=(16, 7))
        bars = ax.bar(range(len(quarters)), article_counts,
                     color=COLORS['secondary'], edgecolor='white', linewidth=1.5)

        ax.set_xticks(range(len(quarters)))
        ax.set_xticklabels(quarters, rotation=45, ha='right')
        ax.set_xlabel('季度', fontsize=12, fontweight='bold')
        ax.set_ylabel('文章数量', fontsize=12, fontweight='bold')
        ax.set_title('Ripple 博客季度发布趋势（近期30个季度）', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()
        self.save_fig('08_quarterly_trend')

    def chart_09_payment_corridors(self):
        """图表9：支付走廊提及频率"""
        corridor_counts = Counter([c['name'] for c in self.geo_data['corridors']])
        corridors = list(corridor_counts.keys())
        counts = list(corridor_counts.values())

        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.bar(corridors, counts, color=COLORS['warning'], edgecolor='white', linewidth=2)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=11, fontweight='bold')

        ax.set_xlabel('支付走廊', fontsize=12, fontweight='bold')
        ax.set_ylabel('提及次数', fontsize=12, fontweight='bold')
        ax.set_title('Ripple 跨境支付走廊覆盖情况', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        plt.xticks(rotation=45, ha='right')

        plt.tight_layout()
        self.save_fig('09_payment_corridors')

    def chart_10_numeric_data_types(self):
        """图表10：数值数据类型分布"""
        type_counts = Counter([d['type'] for d in self.numeric_data])
        types = list(type_counts.keys())
        counts = list(type_counts.values())

        fig, ax = plt.subplots(figsize=(10, 7))
        bars = ax.bar(types, counts, color=COLORS['palette'][:len(types)],
                     edgecolor='white', linewidth=2)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=12, fontweight='bold')

        ax.set_xlabel('数据类型', fontsize=12, fontweight='bold')
        ax.set_ylabel('数据点数量', fontsize=12, fontweight='bold')
        ax.set_title('报告中可用的数值数据类型分布', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        type_labels = {
            'money': '金额数据',
            'percentage': '百分比数据',
            'count': '计数数据',
            'volume': '交易量数据'
        }
        ax.set_xticklabels([type_labels.get(t, t) for t in types])

        plt.tight_layout()
        self.save_fig('10_numeric_data_types')

    def chart_11_regulatory_mentions_trend(self):
        """图表11：监管提及时间趋势"""
        # 按年份统计监管提及
        reg_by_year = {}
        for item in self.regulatory_data:
            if item['date'] != 'Unknown':
                try:
                    year = item['date'].split('-')[0]
                    reg_by_year[year] = reg_by_year.get(year, 0) + 1
                except:
                    pass

        years = sorted(reg_by_year.keys())
        counts = [reg_by_year[y] for y in years]

        fig, ax = plt.subplots(figsize=(14, 7))
        ax.plot(years, counts, color=COLORS['danger'], linewidth=3,
               marker='o', markersize=8, markerfacecolor='white',
               markeredgecolor=COLORS['danger'], markeredgewidth=2)

        ax.fill_between(years, counts, alpha=0.2, color=COLORS['danger'])

        ax.set_xlabel('年份', fontsize=12, fontweight='bold')
        ax.set_ylabel('监管提及次数', fontsize=12, fontweight='bold')
        ax.set_title('Ripple 博客中监管相关话题提及趋势', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(True, alpha=0.3)

        plt.xticks(rotation=45)
        plt.tight_layout()
        self.save_fig('11_regulatory_mentions_trend')

    def chart_12_regulatory_bodies(self):
        """图表12：监管机构提及频率"""
        regulatory_bodies = ['SEC', 'NYDFS', 'FinCEN', 'OCC', 'CFTC', 'MiCA',
                            'FCA', 'MAS', 'JFSA', 'DFSA', 'FSC', 'HKMA']
        body_counts = {}

        for body in regulatory_bodies:
            count = sum(1 for item in self.regulatory_data if body.lower() in item['term'].lower())
            if count > 0:
                body_counts[body] = count

        bodies = list(body_counts.keys())
        counts = list(body_counts.values())

        fig, ax = plt.subplots(figsize=(12, 7))
        bars = ax.barh(bodies, counts, color=COLORS['danger'])

        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(count, i, f'  {count}',
                   va='center', fontsize=10, fontweight='bold')

        ax.set_xlabel('提及次数', fontsize=12, fontweight='bold')
        ax.set_title('全球监管机构在Ripple博客中的提及频率', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()
        self.save_fig('12_regulatory_bodies')

    def chart_13_xrp_vs_rlusd_mentions(self):
        """图表13：XRP vs RLUSD 提及对比"""
        xrp_count = self.product_mentions.get('XRP', 0)
        rlusd_count = self.product_mentions.get('RLUSD', 0)
        xrpl_count = self.product_mentions.get('XRPL', 0)

        products = ['XRP', 'RLUSD', 'XRPL']
        counts = [xrp_count, rlusd_count, xrpl_count]
        colors_bar = [COLORS['primary'], COLORS['accent'], COLORS['success']]

        fig, ax = plt.subplots(figsize=(10, 7))
        bars = ax.bar(products, counts, color=colors_bar, edgecolor='white', linewidth=2)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=14, fontweight='bold')

        ax.set_ylabel('提及次数', fontsize=12, fontweight='bold')
        ax.set_title('Ripple 核心数字资产产品提及对比', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()
        self.save_fig('13_xrp_vs_rlusd_mentions')

    def chart_14_articles_by_year_stacked(self):
        """图表14：按年份和相关度的堆叠柱状图"""
        years_data = {}

        for article in self.articles:
            if article['year']:
                year = str(article['year'])
                if year not in years_data:
                    years_data[year] = {'high': 0, 'medium': 0, 'low': 0}

                relevance = article['relevance']
                if '高度相关' in relevance:
                    years_data[year]['high'] += 1
                elif '中度相关' in relevance:
                    years_data[year]['medium'] += 1
                else:
                    years_data[year]['low'] += 1

        years = sorted(years_data.keys())
        high = [years_data[y]['high'] for y in years]
        medium = [years_data[y]['medium'] for y in years]
        low = [years_data[y]['low'] for y in years]

        fig, ax = plt.subplots(figsize=(14, 7))

        x = np.arange(len(years))
        width = 0.6

        p1 = ax.bar(x, high, width, label='高度相关', color=COLORS['primary'])
        p2 = ax.bar(x, medium, width, bottom=high, label='中度相关', color=COLORS['secondary'])
        p3 = ax.bar(x, low, width, bottom=np.array(high)+np.array(medium),
                   label='低度相关', color=COLORS['light'])

        ax.set_xlabel('年份', fontsize=12, fontweight='bold')
        ax.set_ylabel('文章数量', fontsize=12, fontweight='bold')
        ax.set_title('Ripple 博客内容演进：按年份和支付相关度分类', fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(years)
        ax.legend(loc='upper left', frameon=True, shadow=True)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()
        self.save_fig('14_articles_by_year_stacked')

    def chart_15_partner_categories(self):
        """图表15：合作伙伴类型分类"""
        categories = {
            '银行': ['Santander', 'Bank of America', 'SBI', 'SCB', 'CIMB',
                    'Standard Chartered', 'MUFG', 'Mitsubishi', 'PNC',
                    'CBW Bank', 'Cross River Bank', 'Customers Bancorp'],
            '支付提供商': ['MoneyGram', 'Mercury FX', 'TransferGo', 'Azimo',
                        'WorldRemit', 'Remitly', 'Intermex', 'Ria', 'Viamericas'],
            '交易所': ['Bitso', 'Bitstamp', 'Uphold', 'Coinbase', 'Kraken',
                      'Binance', 'Coincheck', 'Bitrue', 'Crypto.com', 'Bybit',
                      'OKX', 'Huobi', 'Gate.io', 'Bitfinex'],
            '企业服务商': ['Novatti', 'Tranglo', 'InstaReM', 'BeeTech', 'LuLu',
                        'American Express', 'BitGo', 'Anchorage']
        }

        category_counts = {}
        for cat_name, partners in categories.items():
            count = sum(len(self.partner_data.get(p, {}).get('mentions', []))
                       for p in partners if p in self.partner_data)
            category_counts[cat_name] = count

        cats = list(category_counts.keys())
        counts = list(category_counts.values())

        fig, ax = plt.subplots(figsize=(10, 7))
        bars = ax.bar(cats, counts, color=COLORS['palette'][:len(cats)],
                     edgecolor='white', linewidth=2)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=12, fontweight='bold')

        ax.set_ylabel('提及次数', fontsize=12, fontweight='bold')
        ax.set_title('Ripple 生态系统：合作伙伴类型分布', fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        plt.xticks(rotation=15)

        plt.tight_layout()
        self.save_fig('15_partner_categories')

    def generate_all_charts(self):
        """生成所有图表"""
        print("\n" + "="*60)
        print("开始生成图表...")
        print("="*60 + "\n")

        charts = [
            self.chart_01_articles_by_year,
            self.chart_02_articles_by_relevance,
            self.chart_03_product_mentions,
            self.chart_04_countries_frequency,
            self.chart_05_regions_distribution,
            self.chart_06_partners_frequency,
            self.chart_07_timeline_cumulative,
            self.chart_08_quarterly_trend,
            self.chart_09_payment_corridors,
            self.chart_10_numeric_data_types,
            self.chart_11_regulatory_mentions_trend,
            self.chart_12_regulatory_bodies,
            self.chart_13_xrp_vs_rlusd_mentions,
            self.chart_14_articles_by_year_stacked,
            self.chart_15_partner_categories
        ]

        for i, chart_func in enumerate(charts, 1):
            print(f"[{i}/{len(charts)}] 生成图表: {chart_func.__name__}")
            try:
                chart_func()
            except Exception as e:
                print(f"  ✗ 错误: {str(e)}")

        print("\n" + "="*60)
        print(f"✓ 图表生成完成！共 {len(charts)} 个图表")
        print(f"  输出目录: {self.output_dir}/")
        print("="*60)


def main():
    """主函数"""
    print("="*60)
    print("Ripple 市场研究报告图表生成工具")
    print("="*60)

    generator = RippleChartGenerator()
    generator.generate_all_charts()


if __name__ == '__main__':
    main()
