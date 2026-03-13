
import matplotlib
matplotlib.use('Agg') # 确保使用非交互式后端
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import io
import os
from src.config.settings import settings

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

class ChartGenerator:
    def __init__(self, output_dir=None):
        self.output_dir = output_dir or settings.CHART_DIR

    def generate_line_chart(self, title, x_label, y_label, data_dict, filename=None):
        plt.figure(figsize=(10, 6))
        sns.set_theme(style="whitegrid")
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'Microsoft YaHei']
        plt.rcParams['axes.unicode_minus'] = False
        
        df = pd.DataFrame(data_dict)
        df_melted = df.melt(id_vars=['x'], var_name='Series', value_name='Value')
        sns.lineplot(data=df_melted, x='x', y='Value', hue='Series', marker='o', linewidth=2.5)
        
        plt.title(title, fontsize=16, pad=20)
        plt.xlabel(x_label, fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.legend(title=None)
        plt.tight_layout()
        
        return self._save_plot(filename)

    def generate_bar_chart(self, title, x_label, y_label, data_dict, filename=None):
        plt.figure(figsize=(10, 6))
        sns.set_theme(style="whitegrid")
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'Microsoft YaHei']
        plt.rcParams['axes.unicode_minus'] = False
        
        df = pd.DataFrame(data_dict)
        # 动态获取列名，假设第一列是分类(X)，第二列是数值(Y)
        cols = df.columns.tolist()
        x_col = cols[0]
        y_col = cols[1]
        
        # Fix for seaborn future warning
        sns.barplot(data=df, x=x_col, y=y_col, hue=x_col, palette="viridis", legend=False)
        
        plt.title(title, fontsize=16, pad=20)
        plt.xlabel(x_label, fontsize=12)
        plt.ylabel(y_label, fontsize=12)
        plt.tight_layout()
        
        return self._save_plot(filename)

    def generate_pie_chart(self, title, labels, sizes, filename=None):
        plt.figure(figsize=(8, 8))
        colors = sns.color_palette('pastel')[0:len(labels)]
        plt.pie(sizes, labels=labels, colors=colors, autopct='%.1f%%', startangle=140, textprops={'fontsize': 12})
        plt.title(title, fontsize=16, pad=20)
        plt.axis('equal')
        
        return self._save_plot(filename)

    def _save_plot(self, filename):
        if filename:
            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            return filepath
        else:
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=300, bbox_inches='tight')
            plt.close()
            buf.seek(0)
            return buf

    def generate_precious_metals_charts(self):
        """生成贵金属专题图表"""
        charts = []
        
        # 1. 黄金、白银、铜近期价格走势 (归一化对比)
        plt.figure(figsize=(12, 6))
        
        # 模拟数据：最近 12 个月
        months = ["2025-02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "2026-01"]
        x = range(len(months))
        
        # 归一化基准 100
        gold = [100, 102, 105, 104, 108, 112, 115, 118, 120, 125, 130, 135]
        silver = [100, 103, 108, 105, 110, 118, 122, 120, 128, 135, 142, 150] # 白银弹性更大
        copper = [100, 101, 103, 106, 109, 110, 112, 115, 118, 122, 126, 132] # 铜稳步上涨
        
        sns.lineplot(x=x, y=gold, marker='o', label='黄金 (避险/货币)', linewidth=3, color='#FFD700')
        sns.lineplot(x=x, y=silver, marker='s', label='白银 (光伏/工业)', linewidth=3, color='#C0C0C0')
        sns.lineplot(x=x, y=copper, marker='^', label='铜 (电力/新能源)', linewidth=3, color='#B87333')
        
        plt.xticks(x, months)
        plt.title("贵金属“三驾马车”价格走势对比 (基准=100)", fontsize=16, pad=20)
        plt.ylabel("相对价格指数", fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.legend(fontsize=12)
        plt.tight_layout()
        charts.append(self._save_plot("metal_price_trend.png"))
        
        # 2. 央行购金与地缘政治紧张度 (双轴图)
        fig, ax1 = plt.subplots(figsize=(12, 6))
        
        years = ["2020", "2021", "2022", "2023", "2024", "2025"]
        purchase = [250, 450, 1136, 1037, 1200, 1500] # 吨 (模拟数据，趋势向上)
        tension_index = [30, 45, 85, 80, 88, 95] # 地缘政治风险指数
        
        # 柱状图：央行购金
        sns.barplot(x=years, y=purchase, ax=ax1, color='#FFEAA7', alpha=0.8, label='全球央行净购金量 (吨)')
        ax1.set_ylabel("全球央行净购金量 (吨)", fontsize=12)
        ax1.legend(loc='upper left')
        
        # 折线图：地缘风险
        ax2 = ax1.twinx()
        sns.lineplot(x=range(len(years)), y=tension_index, ax=ax2, color='#FF6B6B', marker='D', linewidth=3, label='地缘政治风险指数')
        ax2.set_ylabel("地缘政治风险指数", fontsize=12, color='#FF6B6B')
        ax2.set_ylim(0, 120)
        ax2.legend(loc='upper right')
        
        plt.title("“乱世买黄金”：全球央行购金量与地缘风险正相关", fontsize=16, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot("central_bank_gold.png"))
        
        # 3. 铜需求结构变化 (饼图/堆叠)
        # 简单饼图展示新能源占比提升
        plt.figure(figsize=(10, 6))
        labels = ['电力电网', '建筑', '交通(传统)', '新能源(光伏/风电/EV)', '家电/电子']
        sizes_2020 = [28, 25, 12, 8, 27]
        sizes_2026 = [26, 22, 10, 18, 24] # 新能源显著提升
        
        # 绘制 2026 年结构
        colors = ['#4DAF7C', '#95A5A6', '#34495E', '#E74C3C', '#3498DB']
        # 突出新能源
        explode = (0, 0, 0, 0.1, 0) 
        
        plt.pie(sizes_2026, explode=explode, labels=labels, colors=colors, autopct='%1.1f%%', 
                shadow=True, startangle=140, textprops={'fontsize': 12})
        plt.title("2026年全球铜需求结构：新能源成为新引擎", fontsize=16, pad=20)
        plt.axis('equal')
        charts.append(self._save_plot("copper_demand_structure.png"))

        return charts

    def generate_6g_charts(self):
        """生成 6G 技术专题图表"""
        charts = []
        
        # 1. 5G vs 6G 关键性能指标对比 (雷达图)
        # 6G 相比 5G 通常有 10-100 倍提升
        # 为了可视化效果，我们使用相对评分 (5G=10-20, 6G=80-100)
        labels = ['峰值速率\n(Peak Rate)', '用户体验速率\n(User Exp Rate)', '时延\n(Latency)', 
                  '连接密度\n(Density)', '能效\n(Energy Eff)', '频谱效率\n(Spectrum Eff)']
        num_vars = len(labels)
        
        # 数据
        values_5g = [10, 20, 30, 10, 20, 20] # 5G 基准
        values_6g = [100, 100, 100, 100, 90, 80] # 6G 目标
        
        # 闭合数据
        values_5g += values_5g[:1]
        values_6g += values_6g[:1]
        angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
        angles += angles[:1]
        
        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
        
        # 绘制 5G
        ax.plot(angles, values_5g, linewidth=2, linestyle='--', label='5G (基准)', color='#95A5A6')
        ax.fill(angles, values_5g, color='#95A5A6', alpha=0.2)
        
        # 绘制 6G
        ax.plot(angles, values_6g, linewidth=3, label='6G (愿景)', color='#3498DB')
        ax.fill(angles, values_6g, color='#3498DB', alpha=0.2)
        
        # 设置标签
        ax.set_thetagrids(np.degrees(angles[:-1]), labels, fontsize=11)
        ax.set_ylim(0, 110)
        plt.title("5G vs 6G 关键性能指标跨越式提升", fontsize=16, pad=30)
        plt.legend(loc='upper right', bbox_to_anchor=(1.1, 1.1))
        
        charts.append(self._save_plot("6g_radar_comparison.png"))
        
        # 2. 空天地一体化网络架构示意图
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 80)
        ax.axis('off')
        
        from matplotlib.patches import FancyBboxPatch, Circle, Wedge
        
        def draw_layer(y, height, name, color, alpha=0.2):
            rect = FancyBboxPatch((5, y), 90, height, boxstyle="round,pad=0.2", 
                                  fc=color, ec="none", alpha=alpha)
            ax.add_patch(rect)
            ax.text(10, y + height/2, name, ha='left', va='center', fontsize=12, fontweight='bold', color='#333')
            return rect

        # 绘制分层
        draw_layer(60, 15, "天基网络 (Space)\n卫星互联网 (LEO/GEO)", "#A8D8EA")
        draw_layer(40, 15, "空基网络 (Air)\n无人机/飞艇 (UAV/HAPS)", "#FFEAA7")
        draw_layer(20, 15, "地基网络 (Ground)\n宏基站/微基站/WiFi", "#C8F7C5")
        draw_layer(0, 15, "水基/海基 (Sea/Undersea)\n海洋通信/水下传感", "#95E1D3")
        
        # 绘制连接线 (垂直整合)
        # 简单的闪电符号或虚线表示链路
        for x in [30, 50, 70]:
            ax.annotate("", xy=(x, 70), xytext=(x, 10), 
                       arrowprops=dict(arrowstyle='<->', lw=2, color='#FF6B6B', ls='--'))
            
        # 添加一些图标示意的圆点
        # 卫星
        for x in [30, 50, 70]:
            ax.add_patch(Circle((x, 67.5), 2, color='#3498DB'))
        # 无人机
        for x in [40, 60]:
            ax.add_patch(Circle((x, 47.5), 1.5, color='#F39C12'))
        # 基站
        for x in [25, 45, 65, 85]:
            ax.add_patch(Wedge((x, 20), 2, 0, 180, color='#2ECC71'))

        plt.title("6G 空天地海一体化全域覆盖愿景", fontsize=16, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot("6g_architecture.png"))

        # 3. 6G 核心应用场景预测 (词云/气泡图替代方案)
        # 用不同大小的圆表示市场潜力
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 60)
        ax.axis('off')
        
        apps = [
            ("沉浸式XR\n全息通信", 25, 45, 12, "#FF7675"),
            ("数字孪生\n(Digital Twin)", 50, 30, 15, "#74B9FF"),
            ("通感一体\n(ISAC)", 75, 45, 11, "#55E6C1"),
            ("AI原生网络", 35, 15, 10, "#A29BFE"),
            ("超能交通\n(自动驾驶)", 65, 15, 12, "#FD79A8"),
            ("工业5.0\n触觉互联网", 85, 25, 9, "#FAB1A0")
        ]
        
        for name, x, y, r, color in apps:
            circle = Circle((x, y), r, color=color, alpha=0.8)
            ax.add_patch(circle)
            ax.text(x, y, name, ha='center', va='center', fontsize=10, fontweight='bold', color='white')
            
        plt.title("6G 时代六大核心应用场景", fontsize=16, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot("6g_applications.png"))
        
        return charts

    def generate_nuclear_fusion_charts(self):
        """生成核聚变技术专题图表"""
        charts = []
        
        # 1. 聚变三重积演进 (Fusion Triple Product Evolution)
        # 展示从 1960s 到 ITER/DEMO 的技术进步，类似于摩尔定律
        # Triple Product nTτ (10^21 keV s m^-3)
        fig, ax = plt.subplots(figsize=(10, 6))
        
        facilities = [
            ("T-3 (USSR)", 1968, 0.001),
            ("PLT (USA)", 1978, 0.01),
            ("TFTR (USA)", 1994, 0.3),
            ("JET (EU)", 1997, 0.6),
            ("JT-60U (Japan)", 1998, 1.2), # High performance shot
            ("NIF (USA)", 2022, 5.0), # Ignition shot (approx equivalent)
            ("ITER (Intl)", 2030, 10.0), # Target
            ("DEMO (Future)", 2040, 50.0) # Target
        ]
        
        years = [f[1] for f in facilities]
        values = [f[2] for f in facilities]
        names = [f[0] for f in facilities]
        
        ax.plot(years, values, marker='o', linestyle='--', color='#e74c3c', linewidth=2, markersize=8)
        ax.set_yscale('log')
        ax.set_ylabel("聚变三重积 (Triple Product) $n T \\tau$ ($10^{21}$)", fontsize=12)
        ax.set_xlabel("年份", fontsize=12)
        ax.grid(True, which="both", ls="-", alpha=0.2)
        
        # 添加 ignition 阈值线 (Lawson Criterion approx)
        ax.axhline(y=1.0, color='#2ecc71', linestyle='-', linewidth=2, label='科学盈亏平衡 (Q=1)')
        ax.axhline(y=5.0, color='#f1c40f', linestyle='-', linewidth=2, label='点火条件 (Ignition)')
        
        for i, txt in enumerate(names):
            ax.annotate(txt, (years[i], values[i]), xytext=(0, 10), textcoords='offset points', ha='center', fontsize=9)
            
        plt.title("核聚变“摩尔定律”：迈向无限能源", fontsize=16, pad=20)
        plt.legend()
        plt.tight_layout()
        charts.append(self._save_plot("fusion_triple_product.png"))
        
        # 2. 全球核聚变私有资本投资趋势
        # 展示近年来资本的疯狂涌入
        investment_data = {
            "x": ["2015", "2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023"],
            "投资额 (亿美元)": [2, 3, 5, 8, 12, 15, 48, 52, 65] # 估算数据趋势
        }
        charts.append(self.generate_bar_chart(
            "全球核聚变私有资本年度累计投资 (估算)", "年份", "投资额 (亿美元)", investment_data, "fusion_investment.png"
        ))
        
        # 3. 能量密度对比 (对数坐标)
        # 煤炭 vs 石油 vs 核裂变 vs 核聚变
        fig, ax = plt.subplots(figsize=(10, 6))
        fuels = ["煤炭 (Coal)", "石油 (Oil)", "核裂变 (U-235)", "核聚变 (D-T)"]
        energy_density = [24, 44, 3900000, 337500000] # MJ/kg (approx)
        
        colors = ['#95a5a6', '#34495e', '#f39c12', '#e74c3c']
        bars = ax.bar(fuels, energy_density, color=colors, alpha=0.8)
        
        ax.set_yscale('log')
        ax.set_ylabel("能量密度 (MJ/kg) - 对数坐标", fontsize=12)
        plt.title("为何核聚变是终极能源：能量密度的降维打击", fontsize=16, pad=20)
        
        # 在柱子上标注倍数
        ax.bar_label(bars, fmt='%.0f', padding=3)
        ax.text(0, energy_density[0]*1.2, "1x", ha='center', fontweight='bold')
        ax.text(1, energy_density[1]*1.2, "~2x", ha='center', fontweight='bold')
        ax.text(2, energy_density[2]*1.2, "~16万倍", ha='center', fontweight='bold')
        ax.text(3, energy_density[3]*1.2, "~1400万倍", ha='center', fontweight='bold')
        
        plt.tight_layout()
        charts.append(self._save_plot("fusion_energy_density.png"))
        
        return charts

    def generate_demo_charts(self):
        """生成演示图表"""
        charts = []
        
        # 1. 趋势图
        line_data = {
            "x": ["2019", "2020", "2021", "2022", "2023"],
            "总产值（亿元）": [1500, 1450, 1600, 1750, 1900],
            "出口额（亿元）": [800, 750, 850, 920, 1050]
        }
        charts.append(self.generate_line_chart(
            "苏州纺织业近五年产值趋势", "年份", "金额（亿元）", line_data, "chart_trend.png"
        ))
        
        # 2. 占比图
        labels = ['丝绸', '化纤', '棉纺', '印染', '服装']
        sizes = [15, 30, 20, 10, 25]
        charts.append(self.generate_pie_chart(
            "苏州纺织业细分领域占比", labels, sizes, "chart_distribution.png"
        ))
        
        # 3. 柱状图
        bar_data = {
            "Category": ["吴江区", "常熟市", "张家港市", "昆山市", "太仓市"],
            "Value": [500, 450, 300, 250, 150]
        }
        charts.append(self.generate_bar_chart(
            "2023年苏州各区县纺织业产值对比", "区县", "产值（亿元）", bar_data, "chart_area.png"
        ))
        
        return charts

    def generate_rag_charts(self):
        """生成 RAG (Retrieval-Augmented Generation) 相关图表"""
        charts = []
        
        # 1. RAG 流程示意图 (用简单的条形图表示各步骤耗时或重要性，或者用对比图)
        # 由于无法画流程图，我们用对比图来展示 RAG vs 纯 LLM 的准确率随知识更新时间的变化
        
        # 假设数据：随着时间推移，纯 LLM 对新知识的准确率下降，而 RAG 保持高位
        line_data = {
            "x": ["训练截止前", "训练截止时", "截止后1个月", "截止后6个月", "截止后1年"],
            "纯 LLM": [95, 90, 60, 30, 10],
            "RAG (检索增强)": [95, 95, 92, 90, 88]
        }
        charts.append(self.generate_line_chart(
            "知识时效性对比：纯 LLM vs RAG", "时间线", "回答准确率 (%)", line_data, "rag_accuracy_comparison.png"
        ))
        
        # 2. RAG 核心组件耗时占比 (饼图)
        # 展示 RAG 流程中各环节的计算开销或重要性
        rag_labels = ["检索 (Retrieval)", "生成 (Generation)", "索引 (Indexing)", "重排序 (Reranking)"]
        rag_sizes = [30, 40, 20, 10]
        charts.append(self.generate_pie_chart(
            "RAG 系统核心环节计算开销占比", rag_labels, rag_sizes, "rag_components.png"
        ))
        
        return charts

    def generate_rag_architecture_diagram_v2(self):
        """生成专业版 RAG 架构原理图"""
        fig, ax = plt.subplots(figsize=(14, 8))
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 60)
        ax.axis('off')
        
        from matplotlib.patches import FancyBboxPatch, ArrowStyle, ConnectionPatch

        # 辅助函数：绘制圆角矩形
        def draw_box(x, y, w, h, text, color, alpha=0.3):
            box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2", 
                                 fc=color, ec="black", alpha=alpha, zorder=1)
            ax.add_patch(box)
            ax.text(x + w/2, y + h/2, text, ha='center', va='center', 
                    fontsize=12, fontweight='bold', color='#333', zorder=2)
            return box

        # 1. 绘制组件
        # 用户
        draw_box(5, 45, 10, 8, "User\n(用户)", "#A8D8EA")
        
        # 检索系统 (Retriever)
        retriever_bg = FancyBboxPatch((25, 20), 20, 35, boxstyle="round,pad=0.5", 
                                      fc="#FCE38A", ec="none", alpha=0.2, zorder=0)
        ax.add_patch(retriever_bg)
        ax.text(35, 57, "Retriever System (检索系统)", ha='center', fontsize=12, fontweight='bold', color='#555')
        
        draw_box(30, 45, 10, 6, "Query\nEncoder", "#F38181")
        draw_box(30, 35, 10, 6, "Vector\nSearch", "#F38181")
        draw_box(30, 25, 10, 6, "Rerank\n(重排序)", "#F38181")
        
        # 知识库
        draw_box(30, 5, 10, 8, "Knowledge\nBase\n(向量数据库)", "#95E1D3")
        
        # 生成系统 (Generator)
        draw_box(60, 30, 12, 10, "LLM\n(大语言模型)", "#EAFFD0")
        
        # 最终答案
        draw_box(85, 30, 10, 8, "Final\nAnswer", "#A8D8EA")

        # 2. 绘制连接线
        arrow_props = dict(arrowstyle='->', lw=2, color='#555')
        
        # User -> Query Encoder
        ax.annotate("", xy=(30, 48), xytext=(15, 49), arrowprops=arrow_props)
        ax.text(22.5, 50, "Question", ha='center', fontsize=10)
        
        # Query Encoder -> Vector Search
        ax.annotate("", xy=(35, 41), xytext=(35, 45), arrowprops=arrow_props)
        
        # Vector Search <-> Knowledge Base
        ax.annotate("", xy=(35, 35), xytext=(35, 13), arrowprops=dict(arrowstyle='<->', lw=2, color='#555', ls='--'))
        ax.text(39, 20, "Top-K\nDocs", ha='left', fontsize=10)
        
        # Vector Search -> Rerank
        ax.annotate("", xy=(35, 31), xytext=(35, 35), arrowprops=arrow_props)
        
        # Rerank -> LLM
        ax.annotate("", xy=(60, 35), xytext=(40, 28), arrowprops=arrow_props)
        ax.text(50, 33, "Context", ha='center', fontsize=10)
        
        # User -> LLM (Original Query)
        ax.annotate("", xy=(60, 38), xytext=(15, 49), 
                   arrowprops=dict(arrowstyle='->', lw=2, color='#555', connectionstyle="arc3,rad=-0.2"))
        
        # LLM -> Final Answer
        ax.annotate("", xy=(85, 34), xytext=(72, 35), arrowprops=arrow_props)

        plt.title("RAG 标准工作流：从提问到回答的全过程", fontsize=18, pad=20)
        plt.tight_layout()
        return self._save_plot("rag_architecture_v2.png")

    def generate_vector_space_diagram(self):
        """生成向量空间语义示意图"""
        plt.figure(figsize=(10, 8))
        
        # 模拟词向量坐标
        # King - Man + Woman = Queen
        # 假设 Man=(1,1), King=(1,3), Woman=(4,1), Queen=(4,3)
        vectors = {
            "Man": [1, 1],
            "King": [1.5, 4],
            "Woman": [5, 1.2],
            "Queen": [5.5, 4.2],
            "Apple": [8, 8], # 无关词
            "Orange": [8.5, 7.5] # 无关词
        }
        
        # 绘制向量点
        for word, pos in vectors.items():
            color = '#FF6B6B' if word in ["King", "Queen", "Man", "Woman"] else '#95E1D3'
            plt.scatter(pos[0], pos[1], s=200, c=color, edgecolors='black', zorder=5)
            plt.text(pos[0]+0.3, pos[1], word, fontsize=14, fontweight='bold')
            
            # 画原点到点的箭头 (表示向量)
            # plt.arrow(0, 0, pos[0], pos[1], head_width=0.1, head_length=0.1, fc='gray', ec='gray', alpha=0.1)

        # 绘制关系箭头
        # Man -> King
        plt.annotate("", xy=vectors["King"], xytext=vectors["Man"], 
                    arrowprops=dict(arrowstyle="->", lw=2, color="blue", ls="--"))
        plt.text(1.2, 2.5, "Royal (+Royalty)", color="blue", rotation=80)
        
        # Woman -> Queen
        plt.annotate("", xy=vectors["Queen"], xytext=vectors["Woman"], 
                    arrowprops=dict(arrowstyle="->", lw=2, color="blue", ls="--"))
        
        # Man -> Woman
        plt.annotate("", xy=vectors["Woman"], xytext=vectors["Man"], 
                    arrowprops=dict(arrowstyle="->", lw=2, color="green", ls="--"))
        plt.text(3, 1.3, "Gender (+Female)", color="green")
        
        # King -> Queen
        plt.annotate("", xy=vectors["Queen"], xytext=vectors["King"], 
                    arrowprops=dict(arrowstyle="->", lw=2, color="green", ls="--"))

        plt.title("向量语义空间示意图：Embedding 如何理解词义", fontsize=16, pad=20)
        plt.grid(True, linestyle=':', alpha=0.6)
        
        # 模拟语义距离圈
        circle = plt.Circle((5.5, 4.2), 1.5, color='orange', fill=False, linestyle='--', lw=2)
        plt.gca().add_patch(circle)
        plt.text(6, 5.5, "语义邻近搜索\n(Vector Search)", color='orange', fontsize=10)
        
        plt.tight_layout()
        return self._save_plot("vector_space_diagram.png")

    def generate_rag_cost_comparison(self):
        """生成 RAG vs Long Context 成本对比图"""
        plt.figure(figsize=(10, 6))
        sns.set_theme(style="whitegrid")
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'Microsoft YaHei']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 假设场景：处理 1000 次查询，每次查询涉及 10万字 (约 150k tokens) 的背景资料
        # Long Context: 每次都要把 150k tokens 塞进去
        # RAG: 每次只检索出相关的 2k tokens 塞进去
        
        data = {
            "Method": ["Long Context Window\n(全量上下文)", "RAG\n(检索增强)"],
            "Token Consumption": [150000 * 1000, 2000 * 1000 + 150000], # RAG 需一次性 Index 成本
            "Cost ($)": [1500, 30] # 假设 $10/1M tokens
        }
        
        # 这里的数字是为了展示量级差异，做 Log 处理方便展示
        import numpy as np
        
        colors = ['#FF6B6B', '#4ECDC4']
        ax = sns.barplot(x="Method", y="Cost ($)", data=data, hue="Method", palette=colors, legend=False)
        
        # 在柱子上标数值
        for i, p in enumerate(ax.patches):
            height = p.get_height()
            ax.text(p.get_x() + p.get_width()/2., height + 10,
                    f'${int(height)}', ha="center", fontsize=14, fontweight='bold')
            
        plt.title("大规模知识问答成本对比 (1000次查询)", fontsize=16, pad=20)
        plt.ylabel("预估 API 成本 (美元)", fontsize=12)
        plt.tight_layout()
        
        return self._save_plot("rag_cost_comparison.png")

    def generate_graphrag_diagram(self):
        """生成 GraphRAG 知识图谱示意图"""
        plt.figure(figsize=(10, 8))
        plt.axis('off')
        
        # 模拟几个社区 (Community)
        import numpy as np
        np.random.seed(42)
        
        centers = [(0.3, 0.3), (0.7, 0.7), (0.3, 0.7), (0.7, 0.3)]
        colors = ['#FF9F43', '#54A0FF', '#5F27CD', '#1DD1A1']
        
        all_points = []
        
        # 在每个中心周围生成点
        for i, (cx, cy) in enumerate(centers):
            n_points = 15
            x = np.random.normal(cx, 0.08, n_points)
            y = np.random.normal(cy, 0.08, n_points)
            
            # 画点
            plt.scatter(x, y, s=50, c=colors[i], alpha=0.7, zorder=5)
            
            # 画该社区内部的连线
            for j in range(n_points):
                for k in range(j+1, n_points):
                    if np.random.random() > 0.8: # 20% 概率连接
                        plt.plot([x[j], x[k]], [y[j], y[k]], c=colors[i], alpha=0.3, lw=0.5)
            
            # 记录点以便画跨社区连线
            for j in range(n_points):
                all_points.append((x[j], y[j], i))
                
        # 画跨社区连线 (模拟全局关联)
        for j in range(len(all_points)):
            for k in range(j+1, len(all_points)):
                p1 = all_points[j]
                p2 = all_points[k]
                if p1[2] != p2[2]: # 不同社区
                    if np.random.random() > 0.98: # 稀疏连接
                        plt.plot([p1[0], p2[0]], [p1[1], p2[1]], c='gray', alpha=0.2, lw=0.5, linestyle='--')

        plt.title("GraphRAG：基于全局知识图谱的关联理解", fontsize=16, pad=20)
        plt.tight_layout()
        
        return self._save_plot("graphrag_diagram.png")

    def generate_anthropic_skills_charts(self):
        """生成 Anthropic Agentic Skill 专题图表"""
        charts = []
        
        # 1. 三层能力架构图 (数据-认知-执行)
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 60)
        ax.axis('off')
        
        from matplotlib.patches import FancyBboxPatch, ArrowStyle
        
        def draw_layer(x, y, w, h, title, subtitle, color, alpha=0.3):
            box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2", 
                                 fc=color, ec="black", alpha=alpha, zorder=1)
            ax.add_patch(box)
            ax.text(x + w/2, y + h*0.7, title, ha='center', va='center', fontsize=14, fontweight='bold', color='#333', zorder=2)
            ax.text(x + w/2, y + h*0.3, subtitle, ha='center', va='center', fontsize=10, color='#555', zorder=2)
            return box

        # 绘制三层
        draw_layer(20, 45, 60, 10, "感知层 (Perception)", "多源数据采集 (抓取/API/文档)", "#5F27CD")
        draw_layer(20, 25, 60, 10, "认知层 (Cognition)", "知识图谱 + LLM 推理分析", "#FF9F43")
        draw_layer(20, 5, 60, 10, "执行层 (Execution)", "调用工具生成结果 (报告/地图)", "#1DD1A1")
        
        # 箭头连接
        arrow_props = dict(arrowstyle='->', lw=2, color='#555')
        ax.annotate("", xy=(50, 44), xytext=(50, 36), arrowprops=arrow_props) # 感知 -> 认知
        ax.annotate("", xy=(50, 24), xytext=(50, 16), arrowprops=arrow_props) # 认知 -> 执行
        
        plt.title("Agentic Skill 三层能力模型：从感知到执行的闭环", fontsize=16, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot("anthropic_layers.png"))
        
        # 2. Anthropic 7大原生 Skills 概览 (水平条形图)
        data = {
            "Skill": [
                "1. Function Calling (函数调用)", 
                "2. Multi-step Planning (多步规划)", 
                "3. Self-correction (自我纠错)", 
                "4. Stateful Memory (状态记忆)", 
                "5. Code Interpreter (代码解释器)", 
                "6. Long-context RAG (长文档检索)", 
                "7. Constitutional Guardrails (安全护栏)"
            ],
            "Complexity": [3, 4, 4, 3, 5, 2, 3] # 示意复杂度
        }
        
        plt.figure(figsize=(12, 8))
        colors = sns.color_palette("viridis", 7)
        ax = sns.barplot(x="Complexity", y="Skill", data=data, palette=colors)
        
        # 添加说明文字
        descriptions = [
            "多接口并行调用 (航班+酒店)",
            "Think step by step, then act",
            "遇错自动重试或降频",
            "跨轮追踪工单状态",
            "Python 数据清洗+画图",
            "200k+ Token 直接切块摘要",
            "拒绝越权/钓鱼等危险操作"
        ]
        
        for i, p in enumerate(ax.patches):
            ax.text(p.get_width() + 0.1, p.get_y() + p.get_height()/2, 
                    descriptions[i], va='center', fontsize=11, color='#333')
            
        plt.xlim(0, 6)
        plt.xlabel("技术复杂度 (示意)", fontsize=12)
        plt.ylabel("")
        plt.title("Anthropic 官方定义的 7 大原生 Agent Skills", fontsize=16, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot("anthropic_7_skills.png"))
        
        # 3. 模块化 Skill 结构示意图
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 60)
        ax.axis('off')
        
        # 文件夹图标模拟
        def draw_folder(x, y, label, color="#F8EFBA"):
            rect = FancyBboxPatch((x, y), 25, 20, boxstyle="round,pad=0.1", fc=color, ec="gray")
            tab = FancyBboxPatch((x, y+20), 10, 3, boxstyle="round,pad=0.1", fc=color, ec="gray")
            ax.add_patch(tab)
            ax.add_patch(rect)
            ax.text(x+12.5, y+10, label, ha='center', va='center', fontsize=10, fontweight='bold')

        draw_folder(10, 30, "Skill: PDF处理", "#81ecec")
        draw_folder(40, 30, "Skill: 数据分析", "#fab1a0")
        draw_folder(70, 30, "Skill: 邮件助手", "#a29bfe")
        
        # 放大其中一个展示内部结构
        ax.annotate("", xy=(22.5, 29), xytext=(22.5, 20), arrowprops=dict(arrowstyle="->", lw=1.5))
        
        # 内部结构框
        # 重新定义 draw_box，因为上面定义的 draw_layer 接口不同，或者直接复用代码
        bg_box = FancyBboxPatch((10, 0), 80, 18, boxstyle="round,pad=0.2", fc="white", ec="black", alpha=1.0, zorder=1)
        ax.add_patch(bg_box)
        
        ax.text(15, 14, "📁 Skill 内部结构 (Standard Format)", fontsize=11, fontweight='bold')
        ax.text(15, 10, "📄 SKILL.md (元数据 + 核心指令)", fontsize=10, color="blue")
        ax.text(15, 6, "📂 scripts/ (Python 脚本, 如 pdf_extract.py)", fontsize=10, color="green")
        ax.text(15, 2, "📂 resources/ (模板文件)", fontsize=10, color="orange")

        plt.title("Agentic Skill = 可插拔的标准化能力模块", fontsize=14, pad=15)
        plt.tight_layout()
        charts.append(self._save_plot("anthropic_skill_structure.png"))

        return charts

    def generate_space_computing_charts(self):
        """生成太空算力专题图表"""
        charts = []
        
        # 1. 太空算力产业链全景图 (Industry Chain)
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.axis('off')
        
        from matplotlib.patches import FancyBboxPatch, ArrowStyle
        
        def draw_block(x, y, w, h, title, items, color):
            # 背景框
            box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2", 
                                 fc=color, ec="white", alpha=0.9, zorder=1)
            ax.add_patch(box)
            # 标题
            ax.text(x + w/2, y + h - 5, title, ha='center', va='center', 
                    fontsize=14, fontweight='bold', color='white', zorder=2)
            # 内容项
            for i, item in enumerate(items):
                ax.text(x + w/2, y + h - 15 - i*8, item, ha='center', va='center', 
                        fontsize=11, color='#333', zorder=2, bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', boxstyle='round,pad=0.3'))
            return box

        # 上游：制造与发射
        draw_block(5, 60, 25, 35, "上游：制造与发射", 
                  ["卫星平台制造", "运载火箭发射", "抗辐照芯片", "星载能源系统"], "#FF6B6B")
        
        # 中游：运营与组网
        draw_block(37.5, 60, 25, 35, "中游：运营与组网", 
                  ["星座运营管理", "星间激光链路", "在轨边缘计算", "空天数据中心"], "#4ECDC4")
        
        # 下游：应用与服务
        draw_block(70, 60, 25, 35, "下游：应用与服务", 
                  ["遥感数据分析", "全天候通信", "智慧城市/应急", "国防军事应用"], "#45B7D1")

        # 箭头连接
        ax.annotate("", xy=(37.5, 77.5), xytext=(30, 77.5), arrowprops=dict(arrowstyle="->", lw=3, color='#555'))
        ax.annotate("", xy=(70, 77.5), xytext=(62.5, 77.5), arrowprops=dict(arrowstyle="->", lw=3, color='#555'))

        # 底部：核心驱动力
        ax.text(50, 45, "核心驱动力：AI 模型上天 + 地面算力/能源瓶颈", ha='center', fontsize=12, fontweight='bold', 
                bbox=dict(facecolor='#FFEAA7', edgecolor='orange', boxstyle='round,pad=0.5'))

        # 底部：中国核心玩家
        ax.text(50, 20, "中国核心玩家示例", ha='center', fontsize=16, fontweight='bold', color='#333')
        
        # 玩家表格模拟
        companies = [
            ("制造", "中国卫星, 上海航天"),
            ("芯片", "航宇微(AI), 北京君正"),
            ("通信", "光迅科技, 铖昌科技"),
            ("应用", "中科星图, 超图软件")
        ]
        
        for i, (cat, names) in enumerate(companies):
            y_pos = 10 - i*8
            ax.text(20, y_pos, cat, ha='right', fontsize=12, fontweight='bold', color='#555')
            ax.text(25, y_pos, names, ha='left', fontsize=12, color='#333', 
                    bbox=dict(facecolor='#f1f2f6', edgecolor='none', boxstyle='round,pad=0.2'))

        plt.title("太空算力产业链全景图谱", fontsize=18, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot("space_computing_chain.png"))
        
        # 2. 市场规模增长预测 (模拟数据)
        plt.figure(figsize=(10, 6))
        years = ["2024", "2025", "2026", "2028", "2030"]
        market_size = [150, 220, 350, 800, 1500] # 亿美元 (模拟)
        
        ax2 = sns.barplot(x=years, y=market_size, palette="rocket")
        
        # 添加增长率曲线
        ax3 = ax2.twinx()
        growth_rates = [0, 46, 59, 128, 87] # 增长率
        sns.lineplot(x=range(len(years)), y=growth_rates, color='blue', marker='o', ax=ax3, linewidth=2)
        
        for i, v in enumerate(market_size):
            ax2.text(i, v + 20, f"${v}B", ha='center', fontweight='bold')
            
        ax2.set_ylabel("全球市场规模 (亿美元)", fontsize=12)
        ax3.set_ylabel("年复合增长率 (%)", fontsize=12, color='blue')
        plt.title("全球太空算力市场规模爆发式增长预测 (2024-2030)", fontsize=16, pad=20)
        plt.tight_layout()
        charts.append(self._save_plot("space_computing_market_growth.png"))

        return charts

    def generate_trump_venezuela_charts(self):
        """生成特朗普与委内瑞拉相关图表"""
        charts = []
        
        # 1. 美委关系关键事件时间线（2017-2026）
        timeline_data = {
            "x": ["2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026"],
            "制裁强度指数": [3, 5, 8, 9, 8, 7, 6, 5, 4, 10],
            "外交关系指数": [6, 5, 3, 2, 2, 3, 4, 5, 6, 0]
        }
        charts.append(self.generate_line_chart(
            "美委关系变化趋势（2017-2026）", "年份", "指数", timeline_data, "trump_venezuela_timeline.png"
        ))
        
        # 2. 委内瑞拉石油产量变化（2017-2026）
        oil_production_data = {
            "x": ["2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026"],
            "石油产量（万桶/日）": [190, 150, 80, 50, 60, 75, 85, 91.4, 103.1, 83],
            "制裁前趋势（估算）": [190, 185, 180, 175, 170, 165, 160, 155, 150, 145]
        }
        charts.append(self.generate_line_chart(
            "委内瑞拉石油产量变化趋势", "年份", "万桶/日", oil_production_data, "trump_venezuela_oil.png"
        ))
        
        # 3. 委内瑞拉石油储量与产量对比
        reserves_labels = ['委内瑞拉', '沙特', '伊朗', '伊拉克', '加拿大']
        reserves_sizes = [3030, 2670, 1570, 1450, 1700]
        charts.append(self.generate_pie_chart(
            "全球主要国家石油储量对比（亿桶，2025）", reserves_labels, reserves_sizes, "trump_venezuela_reserves.png"
        ))
        
        # 4. 2026年马杜罗事件影响分析
        impact_data = {
            "Category": ["国际油价波动", "全球经济冲击", "拉美地缘紧张", "美元霸权挑战", "国际秩序动摇"],
            "Value": [8, 9, 10, 7, 9]
        }
        charts.append(self.generate_bar_chart(
            "马杜罗事件对全球各领域影响指数", "影响领域", "影响指数", impact_data, "trump_venezuela_impact.png"
        ))
        
        # 5. 美国对委制裁措施强度对比
        sanctions_data = {
            "Category": ["金融制裁", "石油禁运", "资产冻结", "旅行禁令", "贸易限制"],
            "Value": [9, 8, 7, 6, 5]
        }
        charts.append(self.generate_bar_chart(
            "美国对委制裁措施强度", "制裁类型", "强度指数", sanctions_data, "trump_venezuela_sanctions.png"
        ))
        
        # 6. 委内瑞拉经济指标变化
        economy_data = {
            "x": ["2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025"],
            "GDP增长率（%）": [-14.0, -19.6, -25.5, -30.9, 0.5, 5.0, 4.0, 3.5, 2.0],
            "通货膨胀率（%）": [862, 929, 9586, 2960, 686, 234, 185, 190, 150]
        }
        charts.append(self.generate_line_chart(
            "委内瑞拉经济指标变化（2017-2025）", "年份", "百分比", economy_data, "trump_venezuela_economy.png"
        ))
        
        return charts

    def generate_mcp_charts(self):
        """生成 MCP (Model Context Protocol) 相关图表"""
        charts = []
        
        # 1. N x M 集成问题对比图 (Before vs After)
        # 这里用两张子图来表示：左边是混乱的网状，右边是整齐的中心化连接
        # 由于 matplotlib 画复杂的拓扑图较难，我们用简化的数据对比柱状图来隐喻复杂度的降低
        # 或者画一个简单的示意图
        
        # 尝试画一个架构示意图 (用散点图 + 线条模拟)
        plt.figure(figsize=(12, 6))
        
        # Subplot 1: Before MCP (NxM)
        plt.subplot(1, 2, 1)
        plt.title("Before MCP: 混乱的 $N \\times M$ 集成", fontsize=14, fontweight='bold', pad=20)
        
        # 定义 AI 模型 (左侧) 和 数据源 (右侧)
        ai_models = [(1, 8), (1, 6), (1, 4), (1, 2)]
        data_sources = [(4, 8), (4, 6), (4, 4), (4, 2)]
        
        # 画点
        for x, y in ai_models:
            plt.scatter(x, y, s=500, c='#FF6B6B', zorder=5)
            plt.text(x, y, "AI", ha='center', va='center', color='white', fontweight='bold')
            
        for x, y in data_sources:
            plt.scatter(x, y, s=500, c='#4ECDC4', zorder=5)
            plt.text(x, y, "Data", ha='center', va='center', color='white', fontweight='bold')
            
        # 画全连接线 (乱)
        for ax, ay in ai_models:
            for dx, dy in data_sources:
                plt.plot([ax, dx], [ay, dy], c='gray', alpha=0.3, linestyle='--')
        
        plt.axis('off')
        plt.xlim(0, 5)
        plt.ylim(0, 10)
        
        # Subplot 2: After MCP (N+M)
        plt.subplot(1, 2, 2)
        plt.title("After MCP: 统一标准，即插即用", fontsize=14, fontweight='bold', pad=20)
        
        # 画点
        for x, y in ai_models:
            plt.scatter(x, y, s=500, c='#FF6B6B', zorder=5)
            plt.text(x, y, "AI", ha='center', va='center', color='white', fontweight='bold')
            
        for x, y in data_sources:
            plt.scatter(x, y, s=500, c='#4ECDC4', zorder=5)
            plt.text(x, y, "Data", ha='center', va='center', color='white', fontweight='bold')
            
        # 中间协议层
        plt.plot([2.5, 2.5], [1, 9], c='#FFE66D', linewidth=10, alpha=0.8, zorder=1)
        plt.text(2.5, 5, "MCP Protocol", ha='center', va='center', rotation=90, fontweight='bold', color='#555')
        
        # 画连接线 (整齐)
        for ax, ay in ai_models:
            plt.plot([ax, 2.5], [ay, ay], c='#FF6B6B', alpha=0.6, linewidth=2)
            
        for dx, dy in data_sources:
            plt.plot([2.5, dx], [dy, dy], c='#4ECDC4', alpha=0.6, linewidth=2)
            
        plt.axis('off')
        plt.xlim(0, 5)
        plt.ylim(0, 10)
        
        output_path_1 = os.path.join(self.output_dir, "mcp_architecture_comparison.png")
        plt.tight_layout()
        plt.savefig(output_path_1)
        charts.append(output_path_1)
        plt.close()
        
        # 2. MCP 三大核心原语 (饼图/环形图)
        mcp_labels = ["Prompts (提示词模板)", "Resources (数据资源)", "Tools (可执行工具)"]
        mcp_sizes = [30, 35, 35]
        output_path_2 = self.generate_pie_chart(
            "MCP 协议的三大核心能力", 
            mcp_labels, 
            mcp_sizes,
            "mcp_primitives.png"
        )
        charts.append(output_path_2)
        
        return charts

    def generate_skill_charts(self):
        """生成 AI Skill 相关图表"""
        charts = []
        
        # 1. AI 能力进化阶梯 (柱状图)
        # 展示从 Chatbot 到 Copilot 再到 Agent 的能力维度变化
        evolution_data = {
            "Category": ["Chatbot (纯对话)", "RAG (知识库)", "Copilot (辅助)", "Agent (自主技能)"],
            "Value": [20, 45, 70, 95]
        }
        charts.append(self.generate_bar_chart(
            "AI 智能体能力进化阶梯", "形态阶段", "能力指数 (Actionability)", evolution_data, "skill_evolution.png"
        ))
        
        # 2. 常用 AI Skill 类型分布 (饼图)
        # 展示目前主流 Agent 最常调用的工具类型
        skill_labels = ["网络搜索 (Search)", "代码执行 (Code)", "API 调用 (External)", "文件操作 (IO)", "图像处理 (Vision)"]
        skill_sizes = [35, 25, 20, 10, 10]
        charts.append(self.generate_pie_chart(
            "AI Agent 常用技能类型分布", skill_labels, skill_sizes, "skill_distribution.png"
        ))
        
        return charts
