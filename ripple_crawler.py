#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import json
import os
import time

class RippleBlogCrawler:
    def __init__(self):
        self.base_url = "https://ripple.com/insights/"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.blog_links = []
        self.blogs_data = []
        self.max_pages = 68  # 总页数

    def get_all_blog_links(self):
        """获取所有博客链接 - 从所有68页"""
        print(f"开始爬取 Ripple Insights 所有页面 (共{self.max_pages}页)...")

        for page in range(1, self.max_pages + 1):
            if page == 1:
                page_url = self.base_url
            else:
                page_url = f"{self.base_url}page/{page}/"

            try:
                print(f"  处理第 {page}/{self.max_pages} 页: {page_url}")
                response = requests.get(page_url, headers=self.headers, timeout=10)
                response.encoding = 'utf-8'
                soup = BeautifulSoup(response.content, 'html.parser')

                # 寻找博客链接 - 尝试多种选择器
                blog_elements = soup.find_all('a', href=True)

                page_links_count = 0
                for elem in blog_elements:
                    href = elem.get('href', '')
                    # 过滤出insights下的博客链接
                    if '/insights/' in href and href != '/insights/':
                        full_url = urljoin(self.base_url, href)
                        if full_url not in self.blog_links:
                            self.blog_links.append(full_url)
                            page_links_count += 1

                print(f"    ✓ 第 {page} 页新增 {page_links_count} 个链接")
                time.sleep(0.5)  # 轻微延迟，避免过快请求

            except Exception as e:
                print(f"  ✗ 处理第 {page} 页失败: {e}")
                continue

        # 去除重复和非文章链接
        self.blog_links = list(set(self.blog_links))
        # 过滤掉分页和非文章链接 - 只保留实际文章
        self.blog_links = [link for link in self.blog_links if not any(
            x in link for x in ['/tag/', '/search', '/category', '/author', '/page/', '/page?']
        ) and link.count('/') > 4]  # 文章链接通常有更多的路径段

        print(f"\n✅ 完成爬取！共找到 {len(self.blog_links)} 篇独特的博客文章")
        return self.blog_links

    def extract_blog_content(self, url):
        """提取单篇博客的内容"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.content, 'html.parser')

            # 提取标题
            title = ""
            title_elem = soup.find('h1')
            if title_elem:
                title = title_elem.get_text().strip()
            if not title:
                title_elem = soup.find('meta', property='og:title')
                if title_elem:
                    title = title_elem.get('content', '')

            # 提取发布日期 - 尝试多种方式
            date = ""
            # 方式1: <time> 标签
            time_elem = soup.find('time')
            if time_elem:
                date = time_elem.get('datetime', '') or time_elem.get_text().strip()
            # 方式2: meta 标签
            if not date:
                meta_date = soup.find('meta', attrs={'name': ['publish_date', 'article:published_time']})
                if meta_date:
                    date = meta_date.get('content', '')
            # 方式3: 查找包含日期的文本
            if not date:
                date_pattern = soup.find(string=lambda text: text and any(month in str(text) for month in ['January', 'February', 'December', '月']))
                if date_pattern:
                    date = str(date_pattern).strip()

            # 提取作者 - 尝试多种方式
            author = ""
            author_elem = soup.find('meta', attrs={'name': 'author'})
            if author_elem:
                author = author_elem.get('content', '')
            if not author:
                author_elem = soup.find(class_=['author', 'by-author'])
                if author_elem:
                    author = author_elem.get_text().strip()

            # 提取描述
            description = ""
            desc_elem = soup.find('meta', attrs={'name': 'description'})
            if desc_elem:
                description = desc_elem.get('content', '')

            # 提取主要内容
            content = ""
            article = soup.find('article') or soup.find('main') or soup.find(class_=['post', 'content', 'article-content'])
            if article:
                paragraphs = article.find_all('p')
                content = '\n\n'.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
            else:
                paragraphs = soup.find_all('p')
                content = '\n\n'.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])

            # 识别支付相关关键词
            payment_keywords = ['payment', 'transfer', 'transaction', 'stablecoin', 'cross-border', 'settlement', 'corridor', 'liquidity', 'RLUSD', 'XRP']
            full_text = (title + ' ' + description + ' ' + content).lower()
            payment_relevance = sum(1 for keyword in payment_keywords if keyword.lower() in full_text)

            return {
                'url': url,
                'title': title.strip(),
                'date': date.strip(),
                'author': author.strip(),
                'description': description.strip(),
                'content': content.strip(),
                'payment_relevance': payment_relevance  # 支付相关度评分
            }

        except Exception as e:
            print(f"提取博客内容失败 ({url}): {e}")
            return None

    def crawl_all_blogs(self):
        """爬取所有博客"""
        if not self.blog_links:
            self.get_all_blog_links()

        print(f"\n🚀 开始爬取 {len(self.blog_links)} 篇博客的详细内容...")
        print("=" * 60)

        failed_links = []
        for i, link in enumerate(self.blog_links, 1):
            try:
                # 显示进度
                progress = f"[{i}/{len(self.blog_links)}]"
                print(f"{progress} 正在爬取: {link[:70]}...", end=" ", flush=True)

                blog_data = self.extract_blog_content(link)
                if blog_data:
                    self.blogs_data.append(blog_data)
                    print("✓")
                else:
                    print("⚠ (内容为空)")
                    failed_links.append(link)

                # 每10篇显示一次进度统计
                if i % 10 == 0:
                    print(f"   → 已成功爬取 {len(self.blogs_data)} 篇，耗时统计...")

                # 礼貌地延迟请求
                time.sleep(1)

            except Exception as e:
                print(f"✗ (错误: {str(e)[:30]})")
                failed_links.append(link)
                continue

        print("=" * 60)
        print(f"\n✅ 爬取完成!")
        print(f"   • 成功爬取: {len(self.blogs_data)} 篇")
        print(f"   • 失败链接: {len(failed_links)} 篇")

        if failed_links and len(failed_links) <= 10:
            print(f"\n失败的链接:")
            for link in failed_links:
                print(f"   - {link}")

        return self.blogs_data

    def save_blogs_as_markdown(self, output_dir='ripple_blogs'):
        """保存博客为 Markdown 文件，按支付相关度排序"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # 按支付相关度排序
        sorted_blogs = sorted(self.blogs_data, key=lambda x: x.get('payment_relevance', 0), reverse=True)

        summary_data = []

        for i, blog in enumerate(sorted_blogs, 1):
            # 创建安全的文件名
            filename = f"{i:02d}_{blog['title'][:50]}".replace('/', '-').replace('\\', '-')
            filepath = os.path.join(output_dir, f"{filename}.md")

            # 确定支付相关性标签
            payment_label = ""
            if blog.get('payment_relevance', 0) >= 5:
                payment_label = "🔴 高度相关"
            elif blog.get('payment_relevance', 0) >= 2:
                payment_label = "🟡 中度相关"
            else:
                payment_label = "⚪ 低度相关"

            # 编写 Markdown 文件
            markdown_content = f"""# {blog['title']}

**发布日期**: {blog['date'] or '未知'}
**作者**: {blog['author'] or '未知'}
**来源**: [{blog['url']}]({blog['url']})

## 支付相关度评估
**评级**: {payment_label}
**关键词匹配数**: {blog.get('payment_relevance', 0)}

## 摘要
{blog['description'] or '暂无摘要'}

## 核心内容

{blog['content']}

---
*此文档由爬虫自动生成，发布时间: {self._get_current_time()}*
"""

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(markdown_content)

            summary_data.append({
                'index': i,
                'title': blog['title'],
                'date': blog['date'],
                'file': os.path.basename(filepath),
                'url': blog['url'],
                'payment_relevance': blog.get('payment_relevance', 0),
                'payment_label': payment_label
            })
            print(f"已保存: {i}/{len(sorted_blogs)} - {filepath} {payment_label}")

        # 保存总结文件 - 按支付相关度排序
        summary_file = os.path.join(output_dir, '00_README.md')
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("""# Ripple Insights 博客汇总

本目录包含从 [Ripple Insights](https://ripple.com/insights/) 爬取的所有博客文章。

## 支付相关度说明
- 🔴 **高度相关**: 包含5个或以上支付/交易相关关键词
- 🟡 **中度相关**: 包含2-4个支付/交易相关关键词
- ⚪ **低度相关**: 包含少于2个支付/交易相关关键词

## 博客列表 (按支付相关度排序)

| # | 标题 | 日期 | 支付相关度 |
|---|------|------|----------|
""")
            for item in summary_data:
                f.write(f"| {item['index']} | [{item['title'][:50]}...](file://{item['file']}) | {item['date']} | {item['payment_label']} |\n")

            f.write(f"""

## 统计信息
- **总博客数**: {len(summary_data)}
- **高度相关**: {sum(1 for x in summary_data if '🔴' in x['payment_label'])}
- **中度相关**: {sum(1 for x in summary_data if '🟡' in x['payment_label'])}
- **低度相关**: {sum(1 for x in summary_data if '⚪' in x['payment_label'])}

---
爬取时间: {self._get_current_time()}
""")

        print(f"\n所有博客已保存到 {output_dir} 目录")
        return output_dir

    def _get_current_time(self):
        """获取当前时间字符串"""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def main():
    import sys

    crawler = RippleBlogCrawler()

    # 检查命令行参数
    if len(sys.argv) > 1 and sys.argv[1] == '--quick':
        # 快速模式：只爬取前几页
        crawler.max_pages = 3
        print("🚀 快速模式：只爬取前3页")
    else:
        print("🚀 完整模式：爬取所有68页")

    print(f"预计时间: {crawler.max_pages} 页 × 0.5秒 + 博客详情爬取")
    print("=" * 60)

    start_time = time.time()
    crawler.crawl_all_blogs()
    crawler.save_blogs_as_markdown()

    elapsed = time.time() - start_time
    print(f"\n⏱️  总耗时: {elapsed/60:.1f} 分钟")
    print(f"📊 最终统计: {len(crawler.blogs_data)} 篇文章")

if __name__ == '__main__':
    main()
