
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import os
from src.config.settings import settings

plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

class UAVChartGenerator:
    def __init__(self, output_dir=None):
        self.output_dir = output_dir or settings.CHART_DIR

    def _save_plot(self, filename):
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        return filepath

    def generate_all_charts(self):
        charts = []
        charts.extend(self.generate_performance_comparison())
        charts.extend(self.generate_market_forecast())
        charts.extend(self.generate_cost_comparison())
        charts.extend(self.generate_industry_chain())
        return charts

    def generate_performance_comparison(self):
        charts = []
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        categories = ['载重\n(吨)', '航程\n(千公里)', '续航\n(小时)', '升限\n(千米)', '成本\n(相对值)']
        
        yh1000s = [1.2, 1.5, 10, 8, 60]
        traditional_uav = [0.5, 0.8, 6, 5, 100]
        manned_aircraft = [3.0, 2.0, 8, 6, 150]
        
        x = np.arange(len(categories))
        width = 0.25
        
        bars1 = ax.bar(x - width, yh1000s, width, label='彩虹YH-1000S (混动无人运输机)', color='#3498DB', alpha=0.8)
        bars2 = ax.bar(x, traditional_uav, width, label='传统电动无人机', color='#95A5A6', alpha=0.8)
        bars3 = ax.bar(x + width, manned_aircraft, width, label='有人驾驶小型货机', color='#E74C3C', alpha=0.8)
        
        ax.set_ylabel('性能指标 (归一化)', fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=11)
        ax.legend(loc='upper right', fontsize=10)
        ax.set_ylim(0, 180)
        
        def add_labels(bars):
            for bar in bars:
                height = bar.get_height()
                ax.annotate(f'{height}',
                           xy=(bar.get_x() + bar.get_width() / 2, height),
                           xytext=(0, 3),
                           textcoords="offset points",
                           ha='center', va='bottom', fontsize=9)
        
        add_labels(bars1)
        add_labels(bars2)
        add_labels(bars3)
        
        plt.title('彩虹YH-1000S vs 传统方案性能对比', fontsize=16, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot('uav_performance_comparison.png'))
        
        return charts

    def generate_market_forecast(self):
        charts = []
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        years = ['2023', '2024', '2025', '2026', '2027', '2028', '2030', '2035']
        market_size = [5000, 7500, 10000, 15000, 20000, 28000, 35000, 50000]
        
        colors = plt.cm.Blues(np.linspace(0.3, 0.9, len(years)))
        bars = ax.bar(years, market_size, color=colors, alpha=0.8)
        
        ax.set_ylabel('市场规模 (亿元)', fontsize=12)
        ax.set_xlabel('年份', fontsize=12)
        
        for bar, size in zip(bars, market_size):
            height = bar.get_height()
            ax.annotate(f'{size/10000:.1f}万亿' if size >= 10000 else f'{size}亿',
                       xy=(bar.get_x() + bar.get_width() / 2, height),
                       xytext=(0, 5),
                       textcoords="offset points",
                       ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax2 = ax.twinx()
        growth_rate = [0, 50, 33, 50, 33, 40, 25, 43]
        ax2.plot(years, growth_rate, 'r-o', linewidth=2, markersize=8, label='年增长率')
        ax2.set_ylabel('年增长率 (%)', fontsize=12, color='red')
        ax2.tick_params(axis='y', labelcolor='red')
        ax2.legend(loc='upper left')
        
        plt.title('中国低空经济市场规模预测 (2023-2035)', fontsize=16, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot('uav_market_forecast.png'))
        
        return charts

    def generate_cost_comparison(self):
        charts = []
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        methods = ['有人驾驶\n航空货运', '公路运输\n(卡车)', '彩虹YH-1000S\n无人运输机']
        costs = [100, 45, 55]
        time_efficiency = [100, 35, 80]
        
        x = np.arange(len(methods))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, costs, width, label='运输成本 (相对值)', color='#E74C3C', alpha=0.8)
        bars2 = ax.bar(x + width/2, time_efficiency, width, label='时效性 (相对值)', color='#2ECC71', alpha=0.8)
        
        ax.set_ylabel('相对指标 (基准=100)', fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels(methods, fontsize=11)
        ax.legend(loc='upper right', fontsize=10)
        
        for bar in bars1:
            height = bar.get_height()
            ax.annotate(f'{int(height)}',
                       xy=(bar.get_x() + bar.get_width() / 2, height),
                       xytext=(0, 3),
                       textcoords="offset points",
                       ha='center', va='bottom', fontsize=11, fontweight='bold')
        
        for bar in bars2:
            height = bar.get_height()
            ax.annotate(f'{int(height)}',
                       xy=(bar.get_x() + bar.get_width() / 2, height),
                       xytext=(0, 3),
                       textcoords="offset points",
                       ha='center', va='bottom', fontsize=11, fontweight='bold')
        
        plt.title('物流运输方式成本与时效性对比', fontsize=16, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot('uav_cost_comparison.png'))
        
        return charts

    def generate_industry_chain(self):
        charts = []
        
        fig, ax = plt.subplots(figsize=(14, 8))
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 70)
        ax.axis('off')
        
        from matplotlib.patches import FancyBboxPatch
        
        def draw_block(x, y, w, h, title, items, color):
            box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3",
                                fc=color, ec="white", alpha=0.9, zorder=1)
            ax.add_patch(box)
            ax.text(x + w/2, y + h - 4, title, ha='center', va='center',
                   fontsize=13, fontweight='bold', color='white', zorder=2)
            for i, item in enumerate(items):
                ax.text(x + w/2, y + h - 12 - i*7, item, ha='center', va='center',
                       fontsize=10, color='#333', zorder=2,
                       bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', boxstyle='round,pad=0.2'))
            return box
        
        draw_block(3, 40, 28, 28, "上游：研发制造",
                  ["无人机整机设计", "混合动力系统", "航空材料", "飞控系统"], "#FF6B6B")
        
        draw_block(36, 40, 28, 28, "中游：运营服务",
                  ["航线运营", "地面保障", "空域管理", "数据服务"], "#4ECDC4")
        
        draw_block(69, 40, 28, 28, "下游：应用场景",
                  ["物流配送", "应急救援", "农林植保", "特种作业"], "#45B7D1")
        
        ax.annotate("", xy=(36, 54), xytext=(31, 54),
                   arrowprops=dict(arrowstyle="->", lw=3, color='#555'))
        ax.annotate("", xy=(69, 54), xytext=(64, 54),
                   arrowprops=dict(arrowstyle="->", lw=3, color='#555'))
        
        ax.text(50, 32, "核心技术创新", ha='center', fontsize=14, fontweight='bold',
               bbox=dict(facecolor='#FFEAA7', edgecolor='orange', boxstyle='round,pad=0.5'))
        
        innovations = [
            ("混合动力系统", "新能源汽车跨界融合"),
            ("智能飞控", "全自主飞行能力"),
            ("灵活起降", "公路/水面/雪地全覆盖"),
            ("模块化设计", "快速维护与升级")
        ]
        
        for i, (title, desc) in enumerate(innovations):
            y_pos = 22 - i*7
            ax.text(20, y_pos, f"• {title}", ha='left', fontsize=11, fontweight='bold', color='#333')
            ax.text(40, y_pos, desc, ha='left', fontsize=10, color='#666')
        
        plt.title("无人运输机产业链全景图谱", fontsize=18, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot('uav_industry_chain.png'))
        
        return charts
