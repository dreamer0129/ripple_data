#!/bin/bash

echo "📊 实时监控 Ripple 博客爬虫进度"
echo "=================================="
echo ""

while true; do
    if [ -f ripple_crawl.log ]; then
        # 获取已爬取数量
        completed=$(grep -o '\[.*\/606\]' ripple_crawl.log | tail -1 | grep -o '[0-9]*\/606' | cut -d'/' -f1)
        
        if [ -n "$completed" ]; then
            percentage=$((completed * 100 / 606))
            bar_length=$((percentage / 5))
            bar=$(printf '█%.0s' $(seq 1 $bar_length))
            empty=$(printf '░%.0s' $(seq 1 $((20 - bar_length))))
            
            echo -ne "\r进度: [$bar$empty] $completed/606 ($percentage%)"
        fi
        
        # 检查是否完成
        if grep -q "⏱️  总耗时" ripple_crawl.log; then
            echo ""
            echo "✅ 爬虫任务已完成！"
            tail -10 ripple_crawl.log
            break
        fi
    fi
    
    sleep 3
done
