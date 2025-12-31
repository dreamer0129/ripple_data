#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RLUSD稳定币专项数据提取脚本

从606篇Ripple博客中深度提取RLUSD相关信息
输出: ripple_market_report/data/rlusd_analysis.json
"""

import os
import json
import re
from datetime import datetime
from collections import defaultdict, Counter
from pathlib import Path


class RLUSDDataExtractor:
    """RLUSD专项数据提取器"""

    def __init__(self, blogs_dir="ripple_blogs"):
        self.blogs_dir = blogs_dir
        self.rlusd_articles = []
        self.timeline_events = []
        self.market_data = defaultdict(list)
        self.technical_specs = defaultdict(dict)
        self.regulatory_info = defaultdict(list)
        self.dual_asset_cases = []
        self.competitive_mentions = Counter()

        # 关键词配置
        self.keywords = {
            'rlusd_core': ['RLUSD', 'Ripple USD', 'ripple usd'],
            'stablecoin_general': ['stablecoin', 'stable coin', '稳定币'],
            'competitors': ['USDT', 'Tether', 'USDC', 'Circle', 'BUSD', 'Binance USD', 'DAI', 'MakerDAO'],
            'regulatory': ['NYDFS', 'New York Department of Financial Services',
                          'trust charter', 'regulatory approval', 'DFS', 'license',
                          'compliance', 'regulated', 'supervision'],
            'dual_asset': ['XRP and RLUSD', 'RLUSD and XRP', 'dual-asset', 'two-asset',
                          'complementary', 'synergy', 'combined'],
            'technical': ['blockchain', 'XRPL', 'Ethereum', 'EVM', 'issuance',
                         'reserve', 'audit', 'transparency', 'TPS', 'transaction'],
            'market_size': ['$170B', '$170 billion', '$3T', '$3 trillion',
                           'market size', 'market cap', 'total value locked', 'TVL'],
            'use_cases': ['cross-border', 'remittance', 'payment', 'settlement',
                         'liquidity', 'treasury', 'corporate'],
        }

    def extract_article_metadata(self, filepath):
        """提取文章元数据"""
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # 提取标题（第一个非空行）
        lines = content.strip().split('\n')
        title = lines[0].replace('#', '').strip() if lines else "Untitled"

        # 提取日期（多种方式）
        date = None
        date_patterns = [
            r'Date:\s*(\d{4}-\d{2}-\d{2})',
            r'Published:\s*(\d{4}-\d{2}-\d{2})',
            r'(\d{4}-\d{2}-\d{2})',
        ]
        for pattern in date_patterns:
            match = re.search(pattern, content[:500])
            if match:
                date = match.group(1)
                break

        # 提取URL
        url_match = re.search(r'Source:\s*(https?://[^\s\)]+)', content[:1000])
        url = url_match.group(1) if url_match else ""

        return {
            'filename': os.path.basename(filepath),
            'title': title,
            'date': date,
            'url': url,
            'content': content,
            'content_length': len(content)
        }

    def count_keyword_mentions(self, text, keyword_list):
        """计算关键词出现次数（不区分大小写）"""
        text_lower = text.lower()
        total = 0
        for keyword in keyword_list:
            total += len(re.findall(re.escape(keyword.lower()), text_lower))
        return total

    def extract_timeline_events(self, article):
        """提取时间线事件"""
        content = article['content']
        date = article['date']

        # 关键事件关键词
        event_keywords = {
            'announcement': ['announce', 'introducing', 'unveil', 'launch', 'debut'],
            'testing': ['pilot', 'test', 'beta', 'trial'],
            'regulatory': ['approval', 'license', 'authorized', 'regulated', 'NYDFS'],
            'partnership': ['partner', 'collaboration', 'integration', 'adopt'],
            'milestone': ['milestone', 'achievement', 'first', 'record'],
        }

        for event_type, keywords in event_keywords.items():
            for keyword in keywords:
                if re.search(rf'\b{keyword}\b', content, re.IGNORECASE):
                    # 尝试提取具体描述
                    context = self.extract_context(content, keyword, context_length=200)
                    if context and date:
                        self.timeline_events.append({
                            'date': date,
                            'event_type': event_type,
                            'description': context,
                            'source_article': article['title'],
                            'source_file': article['filename']
                        })
                    break  # 每种类型只记录一次

    def extract_context(self, text, keyword, context_length=200):
        """提取关键词上下文"""
        pattern = re.compile(rf'.{{0,{context_length}}}\b{re.escape(keyword)}\b.{{0,{context_length}}}', re.IGNORECASE)
        match = pattern.search(text)
        if match:
            return match.group(0).strip()
        return ""

    def extract_numeric_data(self, article):
        """提取数值数据"""
        content = article['content']

        # 提取金额（美元）
        money_patterns = [
            r'\$(\d+(?:\.\d+)?)\s*([TBM]illion|T|B|M)\b',
            r'(\d+(?:\.\d+)?)\s*trillion\s+dollars?',
            r'(\d+(?:\.\d+)?)\s*billion\s+dollars?',
        ]

        for pattern in money_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    value = match[0]
                    unit = match[1] if len(match) > 1 else ""
                else:
                    value = match
                    unit = ""

                self.market_data['amounts'].append({
                    'value': value,
                    'unit': unit,
                    'context': self.extract_context(content, value, 150),
                    'source': article['title'],
                    'date': article['date']
                })

        # 提取百分比
        percent_matches = re.findall(r'(\d+(?:\.\d+)?)\s*%', content)
        for percent in percent_matches:
            context = self.extract_context(content, f"{percent}%", 150)
            if any(keyword in context.lower() for keyword in ['growth', 'increase', 'market share', 'adoption']):
                self.market_data['percentages'].append({
                    'value': percent,
                    'context': context,
                    'source': article['title'],
                    'date': article['date']
                })

    def extract_technical_comparisons(self, article):
        """提取技术对比信息"""
        content = article['content']

        # 查找对比表格或对比语句
        comparison_keywords = ['compared to', 'versus', 'vs', 'unlike', 'while', 'whereas']

        for keyword in comparison_keywords:
            if keyword in content.lower():
                # 检查是否涉及RLUSD和竞争对手
                context = self.extract_context(content, keyword, 300)
                if 'rlusd' in context.lower():
                    for competitor in self.keywords['competitors']:
                        if competitor.lower() in context.lower():
                            if competitor not in self.technical_specs:
                                self.technical_specs[competitor] = {
                                    'comparisons': []
                                }
                            self.technical_specs[competitor]['comparisons'].append({
                                'context': context,
                                'source': article['title'],
                                'date': article['date']
                            })

    def extract_regulatory_info(self, article):
        """提取监管信息"""
        content = article['content']

        # NYDFS特别关注
        if 'NYDFS' in content or 'New York Department' in content:
            context = self.extract_context(content, 'NYDFS', 300)
            self.regulatory_info['nydfs'].append({
                'context': context,
                'source': article['title'],
                'date': article['date']
            })

        # 其他监管机构
        regulators = ['SEC', 'FinCEN', 'OCC', 'Federal Reserve', 'MAS', 'FCA', 'BaFin', 'MiCA']
        for regulator in regulators:
            if regulator in content:
                context = self.extract_context(content, regulator, 200)
                self.regulatory_info[regulator.lower()].append({
                    'context': context,
                    'source': article['title'],
                    'date': article['date']
                })

        # 合规优势关键词
        compliance_keywords = ['compliant', 'regulated', 'licensed', 'authorized', 'approved']
        for keyword in compliance_keywords:
            if re.search(rf'\brlusd\b.*{keyword}', content, re.IGNORECASE | re.DOTALL):
                context = self.extract_context(content, keyword, 200)
                self.regulatory_info['compliance_advantages'].append({
                    'keyword': keyword,
                    'context': context,
                    'source': article['title'],
                    'date': article['date']
                })

    def extract_dual_asset_strategy(self, article):
        """提取双资产战略信息"""
        content = article['content']

        # 查找XRP和RLUSD同时出现的段落
        if re.search(r'xrp.*rlusd|rlusd.*xrp', content, re.IGNORECASE):
            # 查找协同、互补等关键词
            synergy_keywords = ['synergy', 'complement', 'combined', 'together',
                               'dual', 'both', 'alongside', 'paired']

            for keyword in synergy_keywords:
                if keyword in content.lower():
                    context = self.extract_context(content, keyword, 300)
                    if 'xrp' in context.lower() and 'rlusd' in context.lower():
                        self.dual_asset_cases.append({
                            'keyword': keyword,
                            'context': context,
                            'source': article['title'],
                            'date': article['date']
                        })

    def extract_competitive_landscape(self, article):
        """提取竞争格局信息"""
        content = article['content']

        # 统计竞争对手提及次数
        for competitor in self.keywords['competitors']:
            count = self.count_keyword_mentions(content, [competitor])
            if count > 0:
                self.competitive_mentions[competitor] += count

    def analyze_use_cases(self, article):
        """分析使用场景"""
        content = article['content']
        use_case_data = {
            'cross_border_payments': 0,
            'remittances': 0,
            'corporate_treasury': 0,
            'defi': 0,
            'trading': 0,
        }

        # 使用场景关键词匹配
        use_case_keywords = {
            'cross_border_payments': ['cross-border payment', 'international payment', 'global payment'],
            'remittances': ['remittance', 'money transfer', 'sending money'],
            'corporate_treasury': ['corporate treasury', 'enterprise', 'business payment', 'B2B'],
            'defi': ['DeFi', 'decentralized finance', 'liquidity pool', 'yield'],
            'trading': ['trading', 'exchange', 'liquidity', 'market making'],
        }

        for use_case, keywords in use_case_keywords.items():
            use_case_data[use_case] = self.count_keyword_mentions(content, keywords)

        return use_case_data

    def process_all_articles(self):
        """处理所有RLUSD相关文章"""
        blog_files = Path(self.blogs_dir).glob("*.md")

        print("🔍 扫描RLUSD相关文章...")
        for filepath in blog_files:
            # 快速检查是否提到RLUSD
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            if not re.search(r'\bRLUSD\b', content, re.IGNORECASE):
                continue

            # 提取完整元数据
            article = self.extract_article_metadata(filepath)

            # 计算RLUSD相关度
            rlusd_mentions = self.count_keyword_mentions(content, self.keywords['rlusd_core'])
            article['rlusd_mentions'] = rlusd_mentions
            article['use_cases'] = self.analyze_use_cases(article)

            # 提取各类信息
            self.extract_timeline_events(article)
            self.extract_numeric_data(article)
            self.extract_technical_comparisons(article)
            self.extract_regulatory_info(article)
            self.extract_dual_asset_strategy(article)
            self.extract_competitive_landscape(article)

            # 保存文章信息
            self.rlusd_articles.append({
                'filename': article['filename'],
                'title': article['title'],
                'date': article['date'],
                'url': article['url'],
                'rlusd_mentions': article['rlusd_mentions'],
                'content_length': article['content_length'],
                'use_cases': article['use_cases']
            })

            print(f"  ✓ {article['filename'][:60]}... ({rlusd_mentions} RLUSD提及)")

        print(f"\n📊 共处理 {len(self.rlusd_articles)} 篇RLUSD相关文章")

    def generate_summary_statistics(self):
        """生成汇总统计"""
        # 按日期排序文章
        articles_with_dates = [a for a in self.rlusd_articles if a['date']]
        articles_with_dates.sort(key=lambda x: x['date'])

        # 计算统计数据
        stats = {
            'total_articles': len(self.rlusd_articles),
            'articles_with_dates': len(articles_with_dates),
            'total_rlusd_mentions': sum(a['rlusd_mentions'] for a in self.rlusd_articles),
            'first_mention_date': articles_with_dates[0]['date'] if articles_with_dates else None,
            'first_mention_article': articles_with_dates[0]['title'] if articles_with_dates else None,
            'latest_mention_date': articles_with_dates[-1]['date'] if articles_with_dates else None,
            'timeline_events_count': len(self.timeline_events),
            'market_data_points': len(self.market_data['amounts']) + len(self.market_data['percentages']),
            'regulatory_mentions': sum(len(v) for v in self.regulatory_info.values()),
            'dual_asset_cases': len(self.dual_asset_cases),
        }

        # 使用场景汇总
        use_case_summary = defaultdict(int)
        for article in self.rlusd_articles:
            for use_case, count in article['use_cases'].items():
                use_case_summary[use_case] += count
        stats['use_case_summary'] = dict(use_case_summary)

        return stats

    def export_to_json(self, output_file):
        """导出为JSON文件"""
        # 按日期排序时间线事件
        timeline_sorted = sorted(self.timeline_events, key=lambda x: x['date'] if x['date'] else '9999')

        # 生成最终数据结构
        result = {
            'metadata': {
                'extraction_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'source_directory': self.blogs_dir,
                'total_blogs_scanned': len(list(Path(self.blogs_dir).glob("*.md"))),
            },
            'summary_statistics': self.generate_summary_statistics(),
            'articles': self.rlusd_articles,
            'timeline': timeline_sorted,
            'market_data': {
                'amounts': self.market_data['amounts'],
                'percentages': self.market_data['percentages'],
            },
            'technical_specifications': dict(self.technical_specs),
            'regulatory_information': {
                k: v for k, v in self.regulatory_info.items()
            },
            'dual_asset_strategy': {
                'cases': self.dual_asset_cases,
                'total_cases': len(self.dual_asset_cases),
            },
            'competitive_landscape': {
                'competitor_mentions': dict(self.competitive_mentions.most_common()),
                'total_competitors_tracked': len(self.competitive_mentions),
            }
        }

        # 保存JSON
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        print(f"\n✅ 数据已导出到: {output_path}")
        print(f"   文件大小: {output_path.stat().st_size / 1024:.1f} KB")

        return result


def main():
    """主函数"""
    print("="*70)
    print("RLUSD稳定币专项数据提取")
    print("="*70)

    # 初始化提取器
    extractor = RLUSDDataExtractor(blogs_dir="ripple_blogs")

    # 处理所有文章
    extractor.process_all_articles()

    # 导出数据
    output_file = "ripple_market_report/data/rlusd_analysis.json"
    result = extractor.export_to_json(output_file)

    # 打印摘要
    print("\n" + "="*70)
    print("📊 数据提取摘要")
    print("="*70)
    stats = result['summary_statistics']
    print(f"  • RLUSD相关文章: {stats['total_articles']} 篇")
    print(f"  • RLUSD总提及次数: {stats['total_rlusd_mentions']} 次")
    print(f"  • 首次提及日期: {stats['first_mention_date']}")
    print(f"  • 首次提及文章: {stats['first_mention_article']}")
    print(f"  • 时间线事件: {stats['timeline_events_count']} 个")
    print(f"  • 市场数据点: {stats['market_data_points']} 个")
    print(f"  • 监管信息条目: {stats['regulatory_mentions']} 条")
    print(f"  • 双资产战略案例: {stats['dual_asset_cases']} 个")
    print("\n  使用场景分布:")
    for use_case, count in stats['use_case_summary'].items():
        print(f"    - {use_case}: {count} 次提及")
    print("\n  竞争对手提及频率:")
    for competitor, count in list(result['competitive_landscape']['competitor_mentions'].items())[:5]:
        print(f"    - {competitor}: {count} 次")

    print("\n" + "="*70)
    print("✅ RLUSD数据提取完成!")
    print("="*70)


if __name__ == "__main__":
    main()
