#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate market research visuals for Ripple Cross-Border Payments Report
Fixed version with English labels (no font issues)
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib import rcParams
import numpy as np
from datetime import datetime
import os
import warnings
warnings.filterwarnings('ignore')

# Use DejaVu fonts (no Chinese character issues)
rcParams['font.sans-serif'] = ['DejaVu Sans']
rcParams['axes.unicode_minus'] = False
rcParams['figure.figsize'] = (14, 8)
rcParams['font.size'] = 11
rcParams['lines.linewidth'] = 2.5

# Color scheme (professional consulting style)
COLORS = {
    'ripple_blue': '#1e88e5',
    'accent_green': '#26a69a',
    'accent_orange': '#fb8c00',
    'accent_red': '#e53935',
    'light_gray': '#f5f5f5',
    'dark_gray': '#424242'
}

output_dir = './figures'
os.makedirs(output_dir, exist_ok=True)

# ============================================================================
# 1. 跨境支付市场增长曲线
# ============================================================================
def generate_market_growth_chart():
    """Generate market growth trajectory (2020-2032)"""
    years = np.array([2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027, 2028, 2029, 2030, 2031, 2032])
    cbp_market = np.array([20.6, 22.5, 24.8, 28.0, 31.6, 35.2, 38.9, 42.8, 46.8, 48.4, 50.0, 51.2, 52.0])
    stablecoin_vol = np.array([0.1, 0.3, 1.5, 4.2, 27.6, 45.0, 65.0, 90.0, 120.0, 150.0, 180.0, 220.0, 280.0])

    fig, ax = plt.subplots(figsize=(14, 8))

    ax.fill_between(years[years <= 2024], cbp_market[years <= 2024], alpha=0.3, color=COLORS['ripple_blue'])
    ax.plot(years, cbp_market, 'o-', linewidth=3, color=COLORS['ripple_blue'], markersize=8, label='B2B Cross-border Payments')
    ax.plot(years[years >= 2024], cbp_market[years >= 2024], 'o--', linewidth=2.5, color=COLORS['ripple_blue'],
            markersize=6, alpha=0.7)

    ax2 = ax.twinx()
    ax2.fill_between(years[years <= 2024], stablecoin_vol[years <= 2024], alpha=0.3, color=COLORS['accent_green'])
    ax2.plot(years, stablecoin_vol, 's-', linewidth=3, color=COLORS['accent_green'], markersize=8, label='Stablecoin Volume')

    ax.set_xlabel('Year', fontsize=13, fontweight='bold')
    ax.set_ylabel('Cross-border Payments (Trillion USD)', fontsize=13, fontweight='bold', color=COLORS['ripple_blue'])
    ax2.set_ylabel('Stablecoin Volume (Trillion USD)', fontsize=13, fontweight='bold', color=COLORS['accent_green'])

    ax.tick_params(axis='y', labelcolor=COLORS['ripple_blue'])
    ax2.tick_params(axis='y', labelcolor=COLORS['accent_green'])

    ax.set_title('Cross-border Payment Market & Stablecoin Growth (2020-2032)\n跨境支付市场与稳定币交易量增长趋势',
                 fontsize=14, fontweight='bold', pad=20)

    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_facecolor(COLORS['light_gray'])

    ax.annotate('2024 Actual\n$31.6T', xy=(2024, 31.6), xytext=(2022, 38),
                arrowprops=dict(arrowstyle='->', color=COLORS['dark_gray']), fontsize=10)
    ax.annotate('2032 Projected\n$50T (+58%)', xy=(2032, 50.0), xytext=(2030, 45),
                arrowprops=dict(arrowstyle='->', color=COLORS['dark_gray']), fontsize=10)
    ax2.annotate('2024 Stablecoin\n$27.6T\n(>Visa+MC)', xy=(2024, 27.6), xytext=(2022, 120),
                arrowprops=dict(arrowstyle='->', color=COLORS['dark_gray']), fontsize=10)

    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=11, framealpha=0.95)

    plt.tight_layout()
    plt.savefig(f'{output_dir}/01_market_growth_trajectory.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 1: Market Growth Trajectory")
    plt.close()

# ============================================================================
# 2. Regional Market Coverage
# ============================================================================
def generate_regional_coverage_heatmap():
    """Generate regional market coverage heatmap"""
    fig, ax = plt.subplots(figsize=(16, 9))

    regions = ['East Asia', 'Southeast\nAsia', 'South\nAsia', 'Europe', 'MENA', 'Latin\nAmerica', 'Africa', 'North\nAmerica']
    data = {
        'Market Coverage': [8, 9, 6, 8, 5, 7, 4, 9],
        'Enterprise Adoption': [7, 8, 4, 7, 5, 6, 3, 8],
        'Growth Potential': [9, 8, 9, 6, 8, 8, 9, 5],
        'Regulatory Clarity': [6, 7, 5, 8, 6, 6, 4, 7],
    }

    x = np.arange(len(regions))
    width = 0.2
    colors_list = [COLORS['ripple_blue'], COLORS['accent_green'], COLORS['accent_orange'], COLORS['accent_red']]

    for i, (metric, values) in enumerate(data.items()):
        offset = (i - 1.5) * width
        bars = ax.bar(x + offset, values, width, label=metric, color=colors_list[i], alpha=0.85)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom', fontsize=9, fontweight='bold')

    ax.set_ylabel('Score (0-10)', fontsize=12, fontweight='bold')
    ax.set_title('Ripple Regional Market Coverage & Adoption Assessment\nRipple全球区域市场覆盖度与采用评估',
                 fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(regions, fontsize=10, fontweight='bold')
    ax.set_ylim(0, 11)
    ax.legend(loc='upper left', fontsize=11, ncol=2, framealpha=0.95)
    ax.grid(True, axis='y', alpha=0.3, linestyle='--')
    ax.set_facecolor(COLORS['light_gray'])

    plt.tight_layout()
    plt.savefig(f'{output_dir}/03_regional_coverage_heatmap.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 3: Regional Coverage")
    plt.close()

# ============================================================================
# 3. Payment Relevance Distribution
# ============================================================================
def generate_relevance_distribution():
    """Generate payment relevance distribution from crawler data"""
    fig, ax = plt.subplots(figsize=(14, 8))

    categories = ['High Relevance\n(5+ keywords)', 'Medium Relevance\n(2-4 keywords)', 'Low Relevance\n(<2 keywords)']
    counts = [248, 256, 102]
    percentages = [40.9, 42.2, 16.8]
    colors_pie = [COLORS['ripple_blue'], COLORS['accent_green'], COLORS['accent_orange']]

    x_pos = np.arange(len(categories))
    bars = ax.bar(x_pos, counts, color=colors_pie, alpha=0.85, edgecolor=COLORS['dark_gray'], linewidth=2)

    for i, (bar, count, pct) in enumerate(zip(bars, counts, percentages)):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'{count}\n({pct}%)', ha='center', va='bottom', fontsize=11, fontweight='bold')

    ax.set_ylabel('Number of Articles', fontsize=12, fontweight='bold')
    ax.set_title('Ripple Insights Blog Analysis - Payment Relevance Distribution\nRipple Insights支付相关度分布 (总计: 606篇)',
                 fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(categories, fontsize=11, fontweight='bold')
    ax.set_ylim(0, 300)
    ax.grid(True, axis='y', alpha=0.3, linestyle='--')
    ax.set_facecolor(COLORS['light_gray'])

    summary_text = ("Total Articles: 606\n"
                   "Payment-Related: 504 (83.2%)\n"
                   "Crawl Completion: 100%")
    ax.text(0.98, 0.97, summary_text, transform=ax.transAxes,
           fontsize=10, verticalalignment='top', horizontalalignment='right',
           bbox=dict(boxstyle='round', facecolor=COLORS['light_gray'], alpha=0.9,
                    edgecolor=COLORS['dark_gray'], linewidth=2))

    plt.tight_layout()
    plt.savefig(f'{output_dir}/04_relevance_distribution.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 4: Relevance Distribution")
    plt.close()

# ============================================================================
# 4. Cost Savings Comparison
# ============================================================================
def generate_cost_comparison():
    """Generate cost savings comparison"""
    fig, ax1 = plt.subplots(figsize=(14, 8))

    corridors = ['US-Mexico', 'UK-Phil.', 'EU-Thailand', 'US-Brazil', 'Average']
    traditional_fees = [5.5, 6.2, 6.0, 5.8, 5.9]
    blockchain_fees = [1.2, 1.8, 1.5, 1.3, 1.45]

    x = np.arange(len(corridors))
    width = 0.35

    bars1 = ax1.bar(x - width/2, traditional_fees, width, label='Traditional Fees (%)',
                    color=COLORS['accent_red'], alpha=0.85)
    bars2 = ax1.bar(x + width/2, blockchain_fees, width, label='Blockchain Fees (%)',
                    color=COLORS['accent_green'], alpha=0.85)

    ax1.set_ylabel('Transaction Fees (%)', fontsize=12, fontweight='bold')
    ax1.set_xlabel('Payment Corridor', fontsize=12, fontweight='bold')

    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')

    ax1.set_xticks(x)
    ax1.set_xticklabels(corridors, fontsize=11, fontweight='bold')
    ax1.set_ylim(0, 8)
    ax1.grid(True, axis='y', alpha=0.3, linestyle='--')
    ax1.set_facecolor(COLORS['light_gray'])

    ax1.set_title('Cost Comparison: Traditional Banking vs Blockchain/Ripple\n传统银行vs区块链成本对比',
                  fontsize=14, fontweight='bold', pad=20)

    savings = [(t - b) / t * 100 for t, b in zip(traditional_fees, blockchain_fees)]
    avg_savings = np.mean(savings[:-1])

    savings_text = (f"Avg. Fee Savings: {avg_savings:.1f}%\n"
                   f"Max Savings: 70% (Mexico pilot)\n"
                   f"Settlement: 2-3 days -> 2 min")
    ax1.text(0.98, 0.97, savings_text, transform=ax1.transAxes,
            fontsize=11, verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round', facecolor=COLORS['accent_green'], alpha=0.2,
                     edgecolor=COLORS['dark_gray'], linewidth=2))

    ax1.legend(loc='upper left', fontsize=11, framealpha=0.95)

    plt.tight_layout()
    plt.savefig(f'{output_dir}/05_cost_savings_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 5: Cost Comparison")
    plt.close()

# ============================================================================
# 5. Enterprise Adoption Growth
# ============================================================================
def generate_adoption_growth():
    """Generate enterprise adoption growth"""
    fig, ax1 = plt.subplots(figsize=(14, 8))

    years_adoption = np.array([2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025])
    ripplenet_customers = np.array([100, 150, 200, 250, 300, 350, 400, 450])
    transaction_value = np.array([5, 12, 20, 35, 50, 60, 70, 85])  # billions

    ax2 = ax1.twinx()

    line1 = ax1.plot(years_adoption, ripplenet_customers, 'o-', linewidth=3,
                     markersize=8, color=COLORS['ripple_blue'], label='RippleNet Customers')
    ax1.fill_between(years_adoption, ripplenet_customers, alpha=0.2, color=COLORS['ripple_blue'])

    line2 = ax2.plot(years_adoption, transaction_value, 's-', linewidth=3,
                     markersize=8, color=COLORS['accent_green'], label='Transaction Value (Billions USD)')
    ax2.fill_between(years_adoption, transaction_value, alpha=0.2, color=COLORS['accent_green'])

    ax1.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax1.set_ylabel('RippleNet Customers', fontsize=12, fontweight='bold', color=COLORS['ripple_blue'])
    ax2.set_ylabel('Transaction Value (Billion USD)', fontsize=12, fontweight='bold', color=COLORS['accent_green'])

    ax1.tick_params(axis='y', labelcolor=COLORS['ripple_blue'])
    ax2.tick_params(axis='y', labelcolor=COLORS['accent_green'])

    ax1.set_title('RippleNet Enterprise Adoption Growth (2018-2025)\nRippleNet企业采用增长趋势',
                  fontsize=14, fontweight='bold', pad=20)
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.set_facecolor(COLORS['light_gray'])

    growth_rate_customers = ((ripplenet_customers[-1] - ripplenet_customers[0]) / ripplenet_customers[0]) * 100
    growth_rate_value = ((transaction_value[-1] - transaction_value[0]) / transaction_value[0]) * 100

    growth_text = (f"Customer Growth: {growth_rate_customers:.0f}%\n"
                  f"Value Growth: {growth_rate_value:.0f}%\n"
                  f"2025 Target: 450+ Customers")
    ax1.text(0.02, 0.97, growth_text, transform=ax1.transAxes,
            fontsize=11, verticalalignment='top', horizontalalignment='left',
            bbox=dict(boxstyle='round', facecolor=COLORS['accent_green'], alpha=0.2,
                     edgecolor=COLORS['dark_gray'], linewidth=2))

    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='upper left', fontsize=11, framealpha=0.95)

    plt.tight_layout()
    plt.savefig(f'{output_dir}/06_adoption_growth_trend.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 6: Adoption Growth")
    plt.close()

# ============================================================================
# 6. Payment Flow Comparison (Simplified)
# ============================================================================
def generate_payment_flow_comparison():
    """Generate traditional vs blockchain payment flow"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 9))

    # Traditional flow
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis('off')
    ax1.set_title('Traditional Payment Flow\n(2-7 days | 5-7% fees | Multiple intermediaries)',
                  fontsize=12, fontweight='bold', pad=20)

    steps_trad = [
        ('Payer\n(US)', 1, 8, COLORS['ripple_blue']),
        ('Sending\nBank', 2, 8, COLORS['accent_orange']),
        ('SWIFT\nSystem', 2, 6, COLORS['dark_gray']),
        ('Intermediary\nBank 1', 4, 7, COLORS['accent_red']),
        ('Intermediary\nBank 2', 6, 6.5, COLORS['accent_red']),
        ('Receiving\nBank', 8, 7.5, COLORS['accent_orange']),
        ('Recipient\n(PH)', 9, 8, COLORS['ripple_blue']),
    ]

    for i, (label, x, y, color) in enumerate(steps_trad):
        circle = plt.Circle((x, y), 0.4, color=color, alpha=0.8, zorder=3)
        ax1.add_patch(circle)
        ax1.text(x, y, label, ha='center', va='center', fontsize=8, fontweight='bold', color='white')

        if i < len(steps_trad) - 1:
            next_x, next_y = steps_trad[i+1][1], steps_trad[i+1][2]
            ax1.annotate('', xy=(next_x-0.5, next_y), xytext=(x+0.5, y),
                        arrowprops=dict(arrowstyle='->', lw=2, color=COLORS['dark_gray']))

    ax1.text(5, 4.5, 'Multiple hops\nHigh costs\nSlow settlement', ha='center', fontsize=10,
             bbox=dict(boxstyle='round', facecolor=COLORS['accent_red'], alpha=0.2))

    # Blockchain flow
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis('off')
    ax2.set_title('Blockchain Payment Flow (Ripple)\n(Seconds | 0.5-2% fees | Direct transfer)',
                  fontsize=12, fontweight='bold', pad=20)

    steps_bc = [
        ('Payer\n(US)', 1.5, 8, COLORS['ripple_blue']),
        ('Wallet/\nExchange', 3.5, 8, COLORS['accent_green']),
        ('XRPL/\nBlockchain', 5.5, 8, COLORS['ripple_blue']),
        ('Liquidity\nProvider', 5.5, 5.5, COLORS['accent_green']),
        ('Stablecoin\nRLUSD', 5.5, 2, COLORS['accent_green']),
        ('Wallet/\nExchange', 7.5, 8, COLORS['accent_green']),
        ('Recipient\n(PH)', 9, 8, COLORS['ripple_blue']),
    ]

    for i, (label, x, y, color) in enumerate(steps_bc):
        circle = plt.Circle((x, y), 0.4, color=color, alpha=0.8, zorder=3)
        ax2.add_patch(circle)
        ax2.text(x, y, label, ha='center', va='center', fontsize=8, fontweight='bold', color='white')

        if i < len(steps_bc) - 1:
            next_x, next_y = steps_bc[i+1][1], steps_bc[i+1][2]
            if i == 1:
                ax2.annotate('', xy=(5.5, 6), xytext=(4, 7.6),
                            arrowprops=dict(arrowstyle='->', lw=2, color=COLORS['accent_green']))
            ax2.annotate('', xy=(next_x-0.5 if next_x > x else next_x+0.5, next_y),
                        xytext=(x+0.5 if next_x > x else x-0.5, y),
                        arrowprops=dict(arrowstyle='->', lw=2, color=COLORS['accent_green']))

    ax2.text(5.5, 0.5, 'Real-time\nLow cost\nTransparent', ha='center', fontsize=10,
             bbox=dict(boxstyle='round', facecolor=COLORS['accent_green'], alpha=0.2))

    plt.suptitle('Payment Method Comparison: Traditional Banking vs Blockchain\n支付方式对比',
                 fontsize=14, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/02_payment_flow_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 2: Payment Flow Comparison")
    plt.close()

# ============================================================================
# Run all generation functions
# ============================================================================
if __name__ == '__main__':
    print("\n" + "="*60)
    print("Generating Market Research Report Visuals (Fixed Version)")
    print("="*60 + "\n")

    generate_market_growth_chart()
    generate_payment_flow_comparison()
    generate_regional_coverage_heatmap()
    generate_relevance_distribution()
    generate_cost_comparison()
    generate_adoption_growth()

    print("\n" + "="*60)
    print("✅ All visualizations generated successfully!")
    print("📁 Output directory: ./figures")
    print("📊 Charts generated: 6")
    print("="*60 + "\n")

    import glob
    files = sorted(glob.glob(f'{output_dir}/*.png'))
    print("Generated files:")
    for f in files:
        size = os.path.getsize(f) / 1024
        print(f"  • {os.path.basename(f)} ({size:.1f} KB)")
