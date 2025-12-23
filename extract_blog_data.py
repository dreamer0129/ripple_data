#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ripple 博客数据提取脚本
从606篇博客文章中提取结构化数据用于市场研究报告
"""

import os
import re
import json
from datetime import datetime
from collections import defaultdict, Counter
from pathlib import Path
import csv

class RippleBlogDataExtractor:
    """提取Ripple博客数据的主类"""

    def __init__(self, blog_dir):
        self.blog_dir = Path(blog_dir)
        self.articles = []
        self.data = {
            'timeline_data': [],
            'geographic_data': defaultdict(list),
            'numeric_data': [],
            'partner_data': defaultdict(list),
            'product_mentions': defaultdict(int),
            'keyword_frequency': Counter(),
            'quarterly_data': defaultdict(list),
            'regulatory_data': []
        }

        # 关键词库
        self.keywords = {
            'products': ['XRP', 'RLUSD', 'RippleNet', 'ODL', 'On-Demand Liquidity',
                        'Liquidity Hub', 'xRapid', 'xCurrent', 'xVia', 'XRPL'],
            'countries': ['US', 'USA', 'United States', 'Mexico', 'Japan', 'Singapore',
                         'Australia', 'UAE', 'Saudi Arabia', 'Brazil', 'UK', 'China',
                         'Korea', 'Philippines', 'India', 'Thailand', 'Germany', 'France',
                         'Spain', 'Italy', 'Canada', 'Argentina', 'Kenya', 'South Africa',
                         'Nigeria', 'Egypt', 'Israel', 'Turkey', 'Indonesia', 'Malaysia',
                         'Vietnam', 'Bangladesh', 'Pakistan', 'Netherlands', 'Switzerland',
                         'Sweden', 'Norway', 'Denmark', 'Finland', 'Poland', 'Russia'],
            'regions': ['APAC', 'Asia Pacific', 'Europe', 'EMEA', 'Americas', 'LATAM',
                       'Latin America', 'Middle East', 'Africa', 'North America'],
            'corridors': ['US-Mexico', 'USD-MXN', 'USD-PHP', 'AUD-USD', 'EUR-USD',
                         'US to Mexico', 'Japan-Thailand', 'Singapore-India'],
            'partners': ['MoneyGram', 'Santander', 'Bank of America', 'SBI', 'SCB',
                        'Bitso', 'Bitstamp', 'Uphold', 'Coinbase', 'Kraken', 'Binance',
                        'Mercury FX', 'TransferGo', 'Azimo', 'WorldRemit', 'Remitly',
                        'Intermex', 'Ria', 'Viamericas', 'Novatti', 'Tranglo', 'InstaReM',
                        'BeeTech', 'LuLu', 'CIMB', 'Standard Chartered', 'MUFG', 'Mitsubishi',
                        'American Express', 'PNC', 'CBW Bank', 'Cross River Bank',
                        'Customers Bancorp', 'BitGo', 'Anchorage', 'Coincheck', 'Bitrue',
                        'Crypto.com', 'Bybit', 'OKX', 'Huobi', 'Gate.io', 'Bitfinex'],
            'regulatory': ['SEC', 'NYDFS', 'FinCEN', 'OCC', 'CFTC', 'MiCA', 'FCA',
                          'MAS', 'JFSA', 'DFSA', 'FSC', 'HKMA', 'BitLicense', 'VARA',
                          'regulation', 'compliance', 'license', 'regulatory'],
            'metrics': ['billion', 'million', 'trillion', 'percent', '%', 'CAGR',
                       'market cap', 'volume', 'transaction', 'customer', 'partner']
        }

        # 数值模式
        self.numeric_patterns = {
            'money': r'\$(\d+(?:\.\d+)?)\s*(?:billion|trillion|million|B|T|M)',
            'percentage': r'(\d+(?:\.\d+)?)\s*%',
            'count': r'(\d+(?:,\d{3})*)\s*(?:customers|partners|countries|transactions)',
            'volume': r'(\d+(?:\.\d+)?)\s*(?:billion|million)\s+(?:transactions|payments)',
        }

    def extract_date(self, content):
        """提取文章日期"""
        # 查找发布日期
        date_match = re.search(r'\*\*发布日期\*\*:\s*(.+)', content)
        if date_match:
            date_str = date_match.group(1).strip()
            try:
                # 尝试多种日期格式
                for fmt in ['%B %d, %Y', '%Y-%m-%d', '%d %B %Y', '%B %Y']:
                    try:
                        return datetime.strptime(date_str, fmt)
                    except ValueError:
                        continue
            except:
                pass
        return None

    def extract_numeric_data(self, content, title, source, date):
        """提取数值数据"""
        numeric_items = []

        for data_type, pattern in self.numeric_patterns.items():
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                context_start = max(0, match.start() - 100)
                context_end = min(len(content), match.end() + 100)
                context = content[context_start:context_end]

                numeric_items.append({
                    'type': data_type,
                    'value': match.group(1),
                    'full_match': match.group(0),
                    'context': context.strip(),
                    'source_title': title,
                    'source_url': source,
                    'date': date.strftime('%Y-%m-%d') if date else 'Unknown'
                })

        return numeric_items

    def extract_geographic_data(self, content, title, source):
        """提取地理数据"""
        geo_data = {
            'countries': [],
            'regions': [],
            'corridors': []
        }

        # 提取国家
        for country in self.keywords['countries']:
            if re.search(r'\b' + re.escape(country) + r'\b', content, re.IGNORECASE):
                geo_data['countries'].append({
                    'name': country,
                    'source_title': title,
                    'source_url': source
                })

        # 提取地区
        for region in self.keywords['regions']:
            if re.search(r'\b' + re.escape(region) + r'\b', content, re.IGNORECASE):
                geo_data['regions'].append({
                    'name': region,
                    'source_title': title,
                    'source_url': source
                })

        # 提取支付走廊
        for corridor in self.keywords['corridors']:
            if corridor in content:
                geo_data['corridors'].append({
                    'name': corridor,
                    'source_title': title,
                    'source_url': source
                })

        return geo_data

    def extract_partners(self, content, title, source):
        """提取合作伙伴信息"""
        partners = []

        for partner in self.keywords['partners']:
            if re.search(r'\b' + re.escape(partner) + r'\b', content, re.IGNORECASE):
                # 提取上下文
                pattern = re.escape(partner)
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    context_start = max(0, match.start() - 150)
                    context_end = min(len(content), match.end() + 150)
                    context = content[context_start:context_end]

                    partners.append({
                        'name': partner,
                        'context': context.strip(),
                        'source_title': title,
                        'source_url': source
                    })

        return partners

    def extract_regulatory_info(self, content, title, source, date):
        """提取监管相关信息"""
        regulatory_items = []

        for term in self.keywords['regulatory']:
            if re.search(r'\b' + re.escape(term) + r'\b', content, re.IGNORECASE):
                pattern = re.escape(term)
                matches = re.finditer(pattern, content, re.IGNORECASE)
                for match in matches:
                    context_start = max(0, match.start() - 200)
                    context_end = min(len(content), match.end() + 200)
                    context = content[context_start:context_end]

                    regulatory_items.append({
                        'term': term,
                        'context': context.strip(),
                        'source_title': title,
                        'source_url': source,
                        'date': date.strftime('%Y-%m-%d') if date else 'Unknown'
                    })

        return regulatory_items

    def process_article(self, filepath):
        """处理单篇文章"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            # 提取元数据
            title_match = re.search(r'^#\s+(.+)', content, re.MULTILINE)
            title = title_match.group(1).strip() if title_match else filepath.name

            source_match = re.search(r'\*\*来源\*\*:\s*\[(.+?)\]\((.+?)\)', content)
            source_url = source_match.group(2) if source_match else ''

            date = self.extract_date(content)

            # 提取支付相关度
            relevance_match = re.search(r'\*\*评级\*\*:\s*(.+)', content)
            relevance = relevance_match.group(1).strip() if relevance_match else 'Unknown'

            keyword_count_match = re.search(r'\*\*关键词匹配数\*\*:\s*(\d+)', content)
            keyword_count = int(keyword_count_match.group(1)) if keyword_count_match else 0

            # 创建文章记录
            article_data = {
                'filename': filepath.name,
                'title': title,
                'source_url': source_url,
                'date': date.strftime('%Y-%m-%d') if date else None,
                'year': date.year if date else None,
                'quarter': f"Q{(date.month-1)//3 + 1}" if date else None,
                'relevance': relevance,
                'keyword_count': keyword_count
            }

            self.articles.append(article_data)

            # 提取各类数据
            numeric_data = self.extract_numeric_data(content, title, source_url, date)
            self.data['numeric_data'].extend(numeric_data)

            geo_data = self.extract_geographic_data(content, title, source_url)
            for country in geo_data['countries']:
                self.data['geographic_data']['countries'].append(country)
            for region in geo_data['regions']:
                self.data['geographic_data']['regions'].append(region)
            for corridor in geo_data['corridors']:
                self.data['geographic_data']['corridors'].append(corridor)

            partners = self.extract_partners(content, title, source_url)
            for partner in partners:
                self.data['partner_data'][partner['name']].append(partner)

            regulatory = self.extract_regulatory_info(content, title, source_url, date)
            self.data['regulatory_data'].extend(regulatory)

            # 产品提及统计
            for product in self.keywords['products']:
                count = len(re.findall(r'\b' + re.escape(product) + r'\b', content, re.IGNORECASE))
                if count > 0:
                    self.data['product_mentions'][product] += count

            # 时间序列数据
            if date:
                self.data['timeline_data'].append({
                    'date': date.strftime('%Y-%m-%d'),
                    'year': date.year,
                    'quarter': f"{date.year}-Q{(date.month-1)//3 + 1}",
                    'title': title,
                    'relevance': relevance,
                    'source_url': source_url
                })

                # 季度数据
                quarter_key = f"{date.year}-Q{(date.month-1)//3 + 1}"
                self.data['quarterly_data'][quarter_key].append({
                    'title': title,
                    'relevance': relevance,
                    'keyword_count': keyword_count
                })

            print(f"✓ 已处理: {title[:60]}...")
            return True

        except Exception as e:
            print(f"✗ 处理失败 {filepath.name}: {str(e)}")
            return False

    def process_all_articles(self):
        """处理所有文章"""
        blog_files = sorted(self.blog_dir.glob('*.md'))
        # 排除汇总文件
        blog_files = [f for f in blog_files if not f.name.startswith('00_')]

        print(f"\n开始处理 {len(blog_files)} 篇博客文章...\n")

        success_count = 0
        for filepath in blog_files:
            if self.process_article(filepath):
                success_count += 1

        print(f"\n处理完成！成功: {success_count}/{len(blog_files)}")

    def generate_statistics(self):
        """生成统计数据"""
        stats = {
            'total_articles': len(self.articles),
            'articles_with_dates': len([a for a in self.articles if a['date']]),
            'date_range': {
                'earliest': min([a['date'] for a in self.articles if a['date']], default=None),
                'latest': max([a['date'] for a in self.articles if a['date']], default=None)
            },
            'by_year': Counter([a['year'] for a in self.articles if a['year']]),
            'by_quarter': Counter([a['quarter'] for a in self.articles if a['quarter']]),
            'by_relevance': Counter([a['relevance'] for a in self.articles]),
            'unique_countries': len(set([c['name'] for c in self.data['geographic_data']['countries']])),
            'unique_regions': len(set([r['name'] for r in self.data['geographic_data']['regions']])),
            'unique_corridors': len(set([c['name'] for c in self.data['geographic_data']['corridors']])),
            'unique_partners': len(self.data['partner_data']),
            'total_numeric_data_points': len(self.data['numeric_data']),
            'total_regulatory_mentions': len(self.data['regulatory_data'])
        }

        return stats

    def save_data(self, output_dir='extracted_data'):
        """保存提取的数据"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        print(f"\n保存数据到 {output_dir}/...")

        # 保存所有文章元数据
        with open(output_path / 'articles_metadata.json', 'w', encoding='utf-8') as f:
            json.dump(self.articles, f, ensure_ascii=False, indent=2)

        # 保存数值数据
        with open(output_path / 'numeric_data.json', 'w', encoding='utf-8') as f:
            json.dump(self.data['numeric_data'], f, ensure_ascii=False, indent=2)

        # 保存地理数据
        with open(output_path / 'geographic_data.json', 'w', encoding='utf-8') as f:
            json.dump({
                'countries': self.data['geographic_data']['countries'],
                'regions': self.data['geographic_data']['regions'],
                'corridors': self.data['geographic_data']['corridors']
            }, f, ensure_ascii=False, indent=2)

        # 保存合作伙伴数据
        partner_summary = {
            partner: {
                'mention_count': len(mentions),
                'mentions': mentions
            }
            for partner, mentions in self.data['partner_data'].items()
        }
        with open(output_path / 'partner_data.json', 'w', encoding='utf-8') as f:
            json.dump(partner_summary, f, ensure_ascii=False, indent=2)

        # 保存产品提及统计
        with open(output_path / 'product_mentions.json', 'w', encoding='utf-8') as f:
            json.dump(dict(self.data['product_mentions']), f, ensure_ascii=False, indent=2)

        # 保存时间序列数据
        with open(output_path / 'timeline_data.json', 'w', encoding='utf-8') as f:
            json.dump(sorted(self.data['timeline_data'],
                           key=lambda x: x['date']),
                     f, ensure_ascii=False, indent=2)

        # 保存季度数据
        with open(output_path / 'quarterly_data.json', 'w', encoding='utf-8') as f:
            json.dump(dict(self.data['quarterly_data']), f, ensure_ascii=False, indent=2)

        # 保存监管数据
        with open(output_path / 'regulatory_data.json', 'w', encoding='utf-8') as f:
            json.dump(self.data['regulatory_data'], f, ensure_ascii=False, indent=2)

        # 保存统计汇总
        stats = self.generate_statistics()
        with open(output_path / 'statistics_summary.json', 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)

        # 生成CSV格式的关键数据
        self._save_csv_reports(output_path)

        print(f"✓ 所有数据已保存到 {output_dir}/")

        # 打印统计摘要
        print("\n" + "="*60)
        print("数据提取统计摘要")
        print("="*60)
        print(f"总文章数: {stats['total_articles']}")
        print(f"有日期的文章: {stats['articles_with_dates']}")
        print(f"日期范围: {stats['date_range']['earliest']} 至 {stats['date_range']['latest']}")
        print(f"唯一国家数: {stats['unique_countries']}")
        print(f"唯一地区数: {stats['unique_regions']}")
        print(f"支付走廊数: {stats['unique_corridors']}")
        print(f"合作伙伴数: {stats['unique_partners']}")
        print(f"数值数据点: {stats['total_numeric_data_points']}")
        print(f"监管提及数: {stats['total_regulatory_mentions']}")
        print("\n按年份分布:")
        for year in sorted(stats['by_year'].keys()):
            print(f"  {year}: {stats['by_year'][year]} 篇")
        print("="*60)

    def _save_csv_reports(self, output_path):
        """保存CSV格式报告"""

        # 国家提及频率
        country_counts = Counter([c['name'] for c in self.data['geographic_data']['countries']])
        with open(output_path / 'countries_frequency.csv', 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Country', 'Mention Count'])
            for country, count in country_counts.most_common():
                writer.writerow([country, count])

        # 合作伙伴提及频率
        with open(output_path / 'partners_frequency.csv', 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Partner', 'Mention Count'])
            for partner, mentions in sorted(self.data['partner_data'].items(),
                                          key=lambda x: len(x[1]), reverse=True):
                writer.writerow([partner, len(mentions)])

        # 产品提及频率
        with open(output_path / 'products_frequency.csv', 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Product', 'Mention Count'])
            for product, count in sorted(self.data['product_mentions'].items(),
                                        key=lambda x: x[1], reverse=True):
                writer.writerow([product, count])

        # 按年度的文章数量
        with open(output_path / 'articles_by_year.csv', 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Year', 'Article Count', 'High Relevance', 'Medium Relevance', 'Low Relevance'])
            stats = self.generate_statistics()
            for year in sorted(stats['by_year'].keys()):
                year_articles = [a for a in self.articles if a['year'] == year]
                high = len([a for a in year_articles if '高度相关' in a['relevance']])
                medium = len([a for a in year_articles if '中度相关' in a['relevance']])
                low = len([a for a in year_articles if '低度相关' in a['relevance'] or
                          ('高度相关' not in a['relevance'] and '中度相关' not in a['relevance'])])
                writer.writerow([year, stats['by_year'][year], high, medium, low])


def main():
    """主函数"""
    print("="*60)
    print("Ripple 博客数据提取工具")
    print("="*60)

    blog_dir = 'ripple_blogs'
    output_dir = 'extracted_data'

    if not os.path.exists(blog_dir):
        print(f"错误: 找不到博客目录 '{blog_dir}'")
        return

    extractor = RippleBlogDataExtractor(blog_dir)
    extractor.process_all_articles()
    extractor.save_data(output_dir)

    print(f"\n✓ 数据提取完成！")
    print(f"  查看 {output_dir}/ 目录获取所有提取的数据")


if __name__ == '__main__':
    main()
