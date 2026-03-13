
import os
import sys
import logging
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.publisher import WeChatPublisher
from src.core.style_renderer import StyleRenderer
from src.config.settings import settings

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def generate_more_charts():
    """生成更多可视化图表"""
    output_dir = settings.CHART_DIR
    
    charts = []
    
    # 图1: 彩虹YH-1000S核心参数雷达图
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    categories = ['载重\n(吨)', '航程\n(千公里)', '续航\n(小时)', '升限\n(千米)', '成本优势\n(%)']
    values = [1.2, 1.5, 10, 8, 40]
    values += values[:1]
    angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
    angles += angles[:1]
    
    ax.plot(angles, values, 'o-', linewidth=2, color='#3498DB')
    ax.fill(angles, values, alpha=0.25, color='#3498DB')
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=11)
    ax.set_ylim(0, 12)
    plt.title('彩虹YH-1000S 核心性能参数', fontsize=16, pad=20)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, 'uav_radar.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    plt.close()
    charts.append(chart_path)
    print(f"生成: {chart_path}")
    
    # 图2: 混合动力工作原理示意图
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.axis('off')
    
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    
    # 燃油发动机
    box1 = FancyBboxPatch((5, 30), 25, 20, boxstyle="round,pad=0.3", fc='#E74C3C', ec='white', alpha=0.9)
    ax.add_patch(box1)
    ax.text(17.5, 45, '燃油发动机', ha='center', va='center', fontsize=12, fontweight='bold', color='white')
    ax.text(17.5, 37, '2.0T 混动', ha='center', va='center', fontsize=10, color='white')
    
    # 电池系统
    box2 = FancyBboxPatch((70, 30), 25, 20, boxstyle="round,pad=0.3", fc='#2ECC71', ec='white', alpha=0.9)
    ax.add_patch(box2)
    ax.text(82.5, 45, '高压电池', ha='center', va='center', fontsize=12, fontweight='bold', color='white')
    ax.text(82.5, 37, '纯电30分钟', ha='center', va='center', fontsize=10, color='white')
    
    # 智能控制系统
    box3 = FancyBboxPatch((37.5, 5), 25, 15, boxstyle="round,pad=0.3", fc='#9B59B6', ec='white', alpha=0.9)
    ax.add_patch(box3)
    ax.text(50, 15, '智能能量管理', ha='center', va='center', fontsize=11, fontweight='bold', color='white')
    
    # 螺旋桨
    box4 = FancyBboxPatch((37.5, 40), 25, 15, boxstyle="round,pad=0.3", fc='#3498DB', ec='white', alpha=0.9)
    ax.add_patch(box4)
    ax.text(50, 50, '四叶螺旋桨', ha='center', va='center', fontsize=11, fontweight='bold', color='white')
    ax.text(50, 44, '高效推进', ha='center', va='center', fontsize=10, color='white')
    
    # 连接箭头
    ax.annotate('', xy=(37.5, 47.5), xytext=(30, 40), arrowprops=dict(arrowstyle='->', lw=2, color='#555'))
    ax.annotate('', xy=(62.5, 47.5), xytext=(70, 40), arrowprops=dict(arrowstyle='->', lw=2, color='#555'))
    ax.annotate('', xy=(50, 40), xytext=(50, 20), arrowprops=dict(arrowstyle='->', lw=2, color='#555'))
    
    plt.title('混合动力系统工作原理', fontsize=16, pad=20)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, 'uav_hybrid_system.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    plt.close()
    charts.append(chart_path)
    print(f"生成: {chart_path}")
    
    # 图3: 应用场景分布饼图
    fig, ax = plt.subplots(figsize=(10, 8))
    labels = ['支线物流', '应急救援', '偏远配送', '特种作业', '农林植保']
    sizes = [35, 25, 20, 12, 8]
    colors = ['#3498DB', '#E74C3C', '#2ECC71', '#F39C12', '#9B59B6']
    explode = (0.05, 0, 0, 0, 0)
    
    wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels, colors=colors,
                                       autopct='%1.1f%%', startangle=90, textprops={'fontsize': 12})
    ax.set_title('彩虹YH-1000S 应用场景分布', fontsize=16, pad=20)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, 'uav_applications.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    plt.close()
    charts.append(chart_path)
    print(f"生成: {chart_path}")
    
    # 图4: 中国无人机全球市场份额
    fig, ax = plt.subplots(figsize=(10, 6))
    categories = ['消费级无人机', '工业级无人机', '军用无人机']
    china_share = [70, 45, 35]
    other_share = [30, 55, 65]
    
    x = np.arange(len(categories))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, china_share, width, label='中国', color='#E74C3C', alpha=0.8)
    bars2 = ax.bar(x + width/2, other_share, width, label='其他国家', color='#95A5A6', alpha=0.8)
    
    ax.set_ylabel('市场份额 (%)', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=11)
    ax.legend()
    ax.set_ylim(0, 80)
    
    for bar in bars1:
        height = bar.get_height()
        ax.annotate(f'{int(height)}%', xy=(bar.get_x() + bar.get_width()/2, height),
                   xytext=(0, 3), textcoords='offset points', ha='center', fontsize=11, fontweight='bold')
    
    plt.title('中国无人机全球市场份额', fontsize=16, pad=20)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, 'uav_market_share.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    plt.close()
    charts.append(chart_path)
    print(f"生成: {chart_path}")
    
    # 图5: 低空经济政策时间线
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 40)
    ax.axis('off')
    
    # 时间线
    ax.plot([10, 90], [20, 20], 'k-', lw=2)
    
    # 节点
    milestones = [
        (15, '2023', '低空经济写入\n国家发展规划'),
        (35, '2024', '多省出台\n发展规划'),
        (55, '2025', '空域管理\n改革深化'),
        (75, '2026', '纳入"新质\n生产力"')
    ]
    
    for x, year, desc in milestones:
        ax.plot(x, 20, 'o', markersize=15, color='#3498DB')
        ax.text(x, 28, year, ha='center', fontsize=12, fontweight='bold')
        ax.text(x, 10, desc, ha='center', fontsize=10, color='#555')
    
    plt.title('低空经济政策发展时间线', fontsize=16, pad=20)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, 'uav_policy_timeline.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    plt.close()
    charts.append(chart_path)
    print(f"生成: {chart_path}")
    
    # 图6: 物流成本对比
    fig, ax = plt.subplots(figsize=(10, 6))
    methods = ['有人机\n运输', '公路\n运输', '彩虹YH-1000S\n无人运输']
    costs = [100, 70, 45]
    colors = ['#E74C3C', '#F39C12', '#2ECC71']
    
    bars = ax.bar(methods, costs, color=colors, alpha=0.8, width=0.5)
    ax.set_ylabel('相对运输成本 (基准=100)', fontsize=12)
    ax.set_ylim(0, 120)
    
    for bar, cost in zip(bars, costs):
        ax.annotate(f'{cost}', xy=(bar.get_x() + bar.get_width()/2, cost),
                   xytext=(0, 5), textcoords='offset points', ha='center', fontsize=14, fontweight='bold')
    
    # 添加节省标注
    ax.annotate('节省55%', xy=(2, 45), xytext=(2, 70),
               fontsize=12, fontweight='bold', color='#2ECC71',
               arrowprops=dict(arrowstyle='->', color='#2ECC71'))
    
    plt.title('物流运输成本对比', fontsize=16, pad=20)
    plt.tight_layout()
    chart_path = os.path.join(output_dir, 'uav_cost_simple.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    plt.close()
    charts.append(chart_path)
    print(f"生成: {chart_path}")
    
    return charts


def generate_optimized_article(image_urls, chart_urls):
    """生成优化版文章 - 精简文字，增加可视化"""
    
    md_content = f'''# 全球首款！中国混动无人运输机首飞成功，低空经济迎来"空中卡车"时代

> **摘要**：2026年2月1日，全球首款混合动力无人运输机彩虹YH-1000S在重庆梁平成功首飞。这不仅是航空技术的突破，更是中国低空经济发展史上的里程碑。

---

## 一、历史性时刻：全球首款混动无人运输机首飞

2026年2月1日，重庆梁平机场，**彩虹YH-1000S**腾空而起，这是**全球首款混合动力无人运输机**的首秀，标志着中国低空经济发展进入新阶段。

<img src="{image_urls.get('cover', '')}" alt="无人机首飞" />
<figcaption>彩虹YH-1000S首飞现场</figcaption>

---

## 二、核心参数：重新定义"空中货车"

<img src="{chart_urls.get('uav_radar', '')}" alt="性能雷达图" />
<figcaption>彩虹YH-1000S核心性能参数一览</figcaption>

| 参数 | 数值 | 说明 |
|------|------|------|
| **载重** | 1.2吨 | 相当于小型货车，可装4个标准托盘 |
| **航程** | 1500公里 | 重庆直飞北京，覆盖东亚地区 |
| **续航** | 10小时 | 长时间执行复杂航线任务 |
| **升限** | 8000米 | 避开恶劣天气，确保安全 |
| **起降** | 公路/水面/雪地 | 不依赖正规机场，灵活部署 |

---

## 三、技术革命：混合动力系统

彩虹YH-1000S最大的创新亮点是**混合动力系统**——全球首次将新能源汽车混动技术应用于大型无人运输机。

<img src="{chart_urls.get('uav_hybrid_system', '')}" alt="混合动力系统" />
<figcaption>混合动力系统工作原理示意图</figcaption>

### 核心创新点

| 创新点 | 说明 |
|--------|------|
| **航空化改造** | 解决高空缺氧、低温、振动等问题 |
| **三电集成** | 电池、电机、电控移植自新能源汽车 |
| **智能管理** | 起飞双动力、巡航经济模式、降落能量回收 |

**成本降低30%以上，研发周期缩短一半**——这就是产业协同带来的效率革命！

---

## 四、应用场景：无限可能

<img src="{chart_urls.get('uav_applications', '')}" alt="应用场景" />
<figcaption>彩虹YH-1000S主要应用场景分布</figcaption>

### 四大核心场景

**🚚 支线物流** - 填补城市间运输空白，成本比有人机低40%

**🆘 应急救援** - 地震、森林灭火、医疗急救，快速响应

**🏔️ 偏远配送** - 高原哨所、海岛、边疆地区物资补给

**🔧 特种作业** - 航空物探、环境监测、农林植保

<img src="{image_urls.get('delivery', '')}" alt="物流配送" />
<figcaption>无人机物流配送场景</figcaption>

---

## 五、中国无人机：从追赶到领跑

<img src="{chart_urls.get('uav_market_share', '')}" alt="市场份额" />
<figcaption>中国无人机全球市场份额</figcaption>

### 彩虹家族谱系

| 型号 | 定位 | 特点 |
|------|------|------|
| 彩虹-3/4 | 中高空长航时 | 国际市场广受欢迎 |
| 彩虹-5 | 察打一体 | "空中坦克" |
| 彩虹-7 | 隐身无人机 | 对标美国B-21 |
| **彩虹YH-1000S** | 混动运输机 | **全球首款** |

---

## 六、低空经济：万亿市场爆发

<img src="{chart_urls.get('uav_market_forecast', '')}" alt="市场预测" />
<figcaption>中国低空经济市场规模预测</figcaption>

### 市场规模

| 年份 | 规模 | 增长 |
|------|------|------|
| 2023年 | 5000亿元 | - |
| 2025年 | 1.5万亿元 | +200% |
| **2035年** | **3.5万亿元** | +600% |

<img src="{chart_urls.get('uav_policy_timeline', '')}" alt="政策时间线" />
<figcaption>低空经济政策发展时间线</figcaption>

---

## 七、物流革命：重塑供应链

<img src="{chart_urls.get('uav_cost_simple', '')}" alt="成本对比" />
<figcaption>不同运输方式成本对比</figcaption>

### 核心优势

| 维度 | 传统方式 | 彩虹YH-1000S |
|------|----------|--------------|
| **成本** | 高 | 低40-50% |
| **时效** | 受路况影响 | 直线飞行 |
| **覆盖** | 依赖机场 | 随处起降 |

<img src="{image_urls.get('logistics', '')}" alt="物流网络" />
<figcaption>无人机物流网络示意图</figcaption>

---

## 八、产业链全景：投资地图

<img src="{chart_urls.get('uav_industry_chain', '')}" alt="产业链" />
<figcaption>无人运输机产业链全景图谱</figcaption>

### 投资机会

| 环节 | 重点领域 |
|------|----------|
| **上游** | 动力系统、飞控、航空材料、芯片传感器 |
| **中游** | 整机制造、运营服务、空域管理 |
| **下游** | 物流配送、应急救援、农林植保 |

---

## 结语

彩虹YH-1000S的成功，标志着中国低空经济进入了"技术突破+产业协同+场景落地"的新阶段。

万亿级市场的大门正在打开，一个新的商业蓝海正在形成。

**未来已来，只是分布不均。**

---

**【全文完】**

*风险提示：本文仅代表技术趋势分析，不构成投资建议。*
'''
    return md_content


def publish_optimized_article():
    """发布优化版文章"""
    logger.info("开始发布优化版无人机文章...")
    
    publisher = WeChatPublisher()
    
    # 1. 获取Access Token
    logger.info("获取微信Access Token...")
    publisher.get_access_token()
    
    # 2. 生成更多图表
    logger.info("生成更多可视化图表...")
    new_charts = generate_more_charts()
    
    # 3. 上传图片
    logger.info("上传图片到微信服务器...")
    image_dir = os.path.join(settings.DATA_DIR, "images")
    chart_dir = settings.CHART_DIR
    
    image_urls = {}
    chart_urls = {}
    
    # 上传网络图片
    for name in ['cover', 'delivery', 'logistics', 'tech', 'future']:
        img_path = os.path.join(image_dir, f"uav_{name}.jpg")
        if os.path.exists(img_path):
            _, url = publisher.upload_image(img_path)
            image_urls[name] = url
            logger.info(f"图片上传成功: {name}")
    
    # 上传所有图表
    all_charts = [
        'uav_radar', 'uav_hybrid_system', 'uav_applications', 
        'uav_market_share', 'uav_policy_timeline', 'uav_cost_simple',
        'uav_performance_comparison', 'uav_market_forecast', 
        'uav_cost_comparison', 'uav_industry_chain'
    ]
    
    for chart_name in all_charts:
        chart_path = os.path.join(chart_dir, f"{chart_name}.png")
        if os.path.exists(chart_path):
            _, url = publisher.upload_image(chart_path)
            chart_urls[chart_name] = url
            logger.info(f"图表上传成功: {chart_name}")
    
    # 4. 上传封面到永久素材
    logger.info("上传封面图到永久素材...")
    cover_path = os.path.join(image_dir, "uav_cover.jpg")
    thumb_media_id = publisher.upload_thumb(cover_path)
    
    # 5. 生成文章内容
    logger.info("生成优化版文章内容...")
    md_content = generate_optimized_article(image_urls, chart_urls)
    
    # 6. 渲染HTML
    logger.info("渲染HTML...")
    html_content = StyleRenderer.render(md_content)
    
    # 7. 创建草稿
    logger.info("创建草稿...")
    draft_id = publisher.create_draft(
        title='全球首款！中国混动无人运输机首飞成功，低空经济迎来"空中卡车"时代',
        content=html_content,
        thumb_media_id=thumb_media_id,
        digest='2026年2月1日，全球首款混合动力无人运输机彩虹YH-1000S首飞成功。图文并茂，深度解析！',
        author='AI科技观察'
    )
    
    logger.info(f"发布成功！草稿ID: {draft_id}")
    print(f"\n{'='*50}")
    print(f"发布成功！")
    print(f"草稿ID: {draft_id}")
    print(f"配图数量: {len(image_urls) + len(chart_urls)} 张")
    print(f"请前往微信公众号后台 -> 草稿箱 查看并发布。")
    print(f"{'='*50}\n")
    
    return draft_id


if __name__ == "__main__":
    try:
        draft_id = publish_optimized_article()
    except Exception as e:
        logger.error(f"发布失败: {e}")
        raise
