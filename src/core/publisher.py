
import os
import json
import requests
import logging
from src.config.settings import settings
from src.core.chart_generator import ChartGenerator
from src.core.content_generator import ContentGenerator
from src.core.style_renderer import StyleRenderer
from src.utils.image_downloader import ImageDownloader

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WeChatPublisher:
    def __init__(self):
        self.app_id = settings.WECHAT_APP_ID
        self.app_secret = settings.WECHAT_APP_SECRET
        self.access_token = None
        
        self.proxies = None
        if settings.WECHAT_PROXY:
            self.proxies = {
                "http": settings.WECHAT_PROXY,
                "https": settings.WECHAT_PROXY
            }
            logger.info(f"已配置代理: {settings.WECHAT_PROXY}")

    def get_access_token(self):
        """获取 Access Token"""
        url = "https://api.weixin.qq.com/cgi-bin/token"
        params = {
            "grant_type": "client_credential",
            "appid": self.app_id,
            "secret": self.app_secret
        }
        try:
            res = requests.get(url, params=params, proxies=self.proxies).json()
            if "access_token" in res:
                self.access_token = res["access_token"]
                logger.info("成功获取 Access Token")
                return self.access_token
            else:
                logger.error(f"获取Token失败: {res}")
                raise Exception(f"获取Token失败: {res}")
        except Exception as e:
            logger.error(f"网络请求错误: {e}")
            raise

    def upload_image(self, file_path):
        """上传图片到微信服务器，返回 (media_id, url)"""
        if not self.access_token:
            self.get_access_token()
            
        url = f"https://api.weixin.qq.com/cgi-bin/media/uploadimg?access_token={self.access_token}"
        
        try:
            with open(file_path, "rb") as f:
                files = {'media': (os.path.basename(file_path), f, 'image/png')}
                res = requests.post(url, files=files, proxies=self.proxies).json()
                
            if "url" in res:
                logger.info(f"图片上传成功: {os.path.basename(file_path)}")
                return None, res["url"] # uploadimg 接口只返回 url，没有 media_id
            else:
                logger.error(f"上传图片失败: {res}")
                raise Exception(f"上传图片失败: {res}")
        except Exception as e:
            logger.error(f"上传图片异常: {e}")
            raise

    def upload_thumb(self, file_path):
        """上传封面图片（永久素材），返回 media_id"""
        if not self.access_token:
            self.get_access_token()
            
        url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={self.access_token}&type=image"
        
        try:
            with open(file_path, "rb") as f:
                files = {'media': (os.path.basename(file_path), f, 'image/png')}
                res = requests.post(url, files=files, proxies=self.proxies).json()
                
            if "media_id" in res:
                logger.info(f"封面上传成功: {res['media_id']}")
                return res["media_id"]
            else:
                logger.error(f"上传封面失败: {res}")
                raise Exception(f"上传封面失败: {res}")
        except Exception as e:
            logger.error(f"上传封面异常: {e}")
            raise

    def create_draft(self, title, content, thumb_media_id, digest=None, author=None):
        """创建草稿"""
        if not self.access_token:
            self.get_access_token()
        
        if digest and len(digest) > 120:
            digest = digest[:117] + "..."
        
        if title and len(title) > 64:
            title = title[:61] + "..."
            
        url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={self.access_token}"
        
        article = {
            "title": title,
            "author": author,
            "content": content,
            "thumb_media_id": thumb_media_id,
            "digest": digest,
            "need_open_comment": 1
        }
        
        payload = {"articles": [article]}
        headers = {'Content-Type': 'application/json; charset=utf-8'}
        
        try:
            # 手动编码 JSON 以确保不转义非 ASCII 字符，避免长度膨胀
            payload_json = json.dumps(payload, ensure_ascii=False)
            headers = {'Content-Type': 'application/json; charset=utf-8'}
            
            res = requests.post(url, data=payload_json.encode('utf-8'), headers=headers, proxies=self.proxies, timeout=60).json()
            
            if "media_id" in res:
                logger.info(f"草稿创建成功: {res['media_id']}")
                return res["media_id"]
            else:
                logger.error(f"创建草稿失败: {res}")
                raise Exception(f"创建草稿失败: {res}")
        except Exception as e:
            logger.error(f"创建草稿异常: {e}")
            raise

    def run_pipeline(self):
        """执行全自动发布流程"""
        logger.info("开始执行全自动发布流程...")
        
        # 1. 初始化
        self.get_access_token()
        chart_gen = ChartGenerator()
        
        # 2. 生成图表
        logger.info("生成数据图表...")
        charts = chart_gen.generate_demo_charts()
        
        # 3. 上传图片
        logger.info("上传图片到微信服务器...")
        chart_urls = []
        for chart_path in charts:
            url = self.upload_image(chart_path)
            chart_urls.append(url)
            
        # 4. 上传封面
        logger.info("上传封面图片...")
        thumb_media_id = self.upload_thumb(charts[0])
        
        # 5. 构建内容
        logger.info("构建文章内容...")
        # 注意：这里我们假设 charts 的顺序是固定的：trend, distribution, area
        chart_trend_url = chart_urls[0]
        chart_dist_url = chart_urls[1]
        chart_area_url = chart_urls[2]
        
        markdown_content = f"""
# 苏州纺织业产业深度分析报告

> **摘要**：本文深入分析了苏州纺织业在2023年的发展现状，重点探讨了丝绸、化纤等细分领域的表现，并对未来发展趋势进行了展望。

## 一、 产业总体发展概况

近年来，苏州纺织业保持了稳健的增长态势。尽管面临全球经济波动的影响，但得益于技术创新和产业链完善，整体产值仍呈现上升趋势。

![近五年产值趋势]({chart_trend_url})

<figcaption>图1：苏州纺织业近五年产值趋势</figcaption>

从上图可以看出，**总产值**和**出口额**均实现了逐年增长，显示出产业强大的韧性和竞争力。

## 二、 细分领域结构分析

苏州纺织业门类齐全，其中化纤和服装产业占据了主导地位，而传统的丝绸产业依然保持着独特的品牌优势。

![细分领域占比]({chart_dist_url})

<figcaption>图2：苏州纺织业细分领域占比</figcaption>

- **化纤产业**：占比最高，达到30%，是产业的压舱石。
- **服装产业**：占比25%，品牌化程度不断提高。
- **丝绸产业**：占比15%，正向高端化、文创化转型。

## 三、 区域发展格局

苏州各区县在纺织业发展上呈现出差异化竞争的格局。

![各区县产值对比]({chart_area_url})

<figcaption>图3：2023年苏州各区县纺织业产值对比</figcaption>

**吴江区**凭借盛泽镇的产业集群优势，稳居第一梯队；**常熟市**则以服装批发市场闻名，位居第二。

## 四、 未来展望与建议

1. **数字化转型**：鼓励企业应用工业互联网，提升生产效率。
2. **绿色发展**：加大环保投入，推动印染行业绿色化改造。
3. **品牌建设**：培育一批具有国际竞争力的本土品牌。

---
*报告生成日期：2026年1月8日*
        """
        
        html_content = StyleRenderer.render(markdown_content)
        
        # 6. 提交草稿
        logger.info("提交草稿...")
        draft_id = self.create_draft(
            "苏州纺织业产业深度分析报告（图文版）", 
            html_content, 
            thumb_media_id,
            "深度解析苏州纺织业发展现状与未来趋势"
        )
        
        logger.info(f"发布流程完成！草稿ID: {draft_id}")
        return draft_id

    def run_rag_pipeline(self):
        """执行 RAG 科普文章发布流程 (深度版)"""
        logger.info("开始执行 RAG 科普文章发布流程...")
        
        # 1. 初始化
        self.get_access_token()
        chart_gen = ChartGenerator()
        content_gen = ContentGenerator()
        
        # 2. 生成图表 (本地)
        logger.info("生成 RAG 相关图表...")
        # 此时 charts 包含 [accuracy_chart, components_chart, cost_chart]
        charts = chart_gen.generate_rag_charts()
        
        # 2.1 补充 Cost 图表 (如果 chart_gen 还没更新到返回3个图，这里手动调用)
        # 注意：上面的 generate_rag_charts 我已经更新了代码，但为了保险，我检查一下
        # 实际上 chart_gen.generate_rag_charts() 里面还没有加上 cost 图表的调用
        # 等等，我刚才更新 chart_generator.py 时，只加了 generate_rag_cost_comparison 方法，
        # 但没有修改 generate_rag_charts 方法来包含它！
        # 所以我需要在这里手动调用并添加
        
        logger.info("生成 Cost 对比图表...")
        cost_chart = chart_gen.generate_rag_cost_comparison()
        charts.append(cost_chart)
        
        # 3. 生成架构示意图 (本地)
        logger.info("生成 RAG 架构图与 GraphRAG 示意图...")
        local_diagrams = []
        
        # 生成 RAG 架构图 (V2)
        rag_arch_path = chart_gen.generate_rag_architecture_diagram_v2()
        local_diagrams.append(rag_arch_path)
        
        # 生成 GraphRAG 示意图
        graphrag_path = chart_gen.generate_graphrag_diagram()
        local_diagrams.append(graphrag_path)

        # 生成 向量空间示意图
        vector_space_path = chart_gen.generate_vector_space_diagram()
        local_diagrams.append(vector_space_path)

        # 4. 上传所有图片到微信服务器
        logger.info("上传图片到微信服务器...")
        
        # 4.1 上传自制图表
        chart_wechat_urls = []
        for chart_path in charts:
            url = self.upload_image(chart_path)
            chart_wechat_urls.append(url)
            
        # 4.2 上传网络架构图
        diagram_wechat_urls = []
        for diagram_path in local_diagrams:
            if diagram_path:
                url = self.upload_image(diagram_path)
                diagram_wechat_urls.append(url)
            else:
                diagram_wechat_urls.append("") # 保持占位
            
        # 5. 上传封面 (使用第一张自制图作为封面)
        logger.info("上传封面图片...")
        thumb_media_id = self.upload_thumb(charts[0])
        
        # 6. 构建内容
        logger.info("构建文章内容...")
        # 传递两组 URL
        markdown_content = content_gen.generate_rag_markdown(chart_wechat_urls, diagram_wechat_urls)
        html_content = StyleRenderer.render(markdown_content)
        
        # 7. 提交草稿
        logger.info("提交草稿...")
        draft_id = self.create_draft(
            "深度解析：为什么 RAG 是大模型落地的“必修课”？从原理到实战的全景指南", 
            html_content, 
            thumb_media_id,
            "为什么拥有 100万 Token 上下文的模型依然需要外挂知识库？本文从向量原理到企业落地，全景解析 RAG 技术。"
        )
        
        logger.info(f"发布流程完成！草稿ID: {draft_id}")
        return draft_id

    def run_skill_pipeline(self):
        """执行 AI Skill 科普文章发布流程"""
        logger.info("开始执行 AI Skill 科普文章发布流程...")
        
        # 1. 初始化
        self.get_access_token()
        chart_gen = ChartGenerator()
        content_gen = ContentGenerator()
        
        # 2. 生成图表
        logger.info("生成 Skill 相关图表...")
        charts = chart_gen.generate_skill_charts()
        
        # 3. 上传图片
        logger.info("上传图片到微信服务器...")
        chart_urls = []
        for chart_path in charts:
            url = self.upload_image(chart_path)
            chart_urls.append(url)
            
        # 4. 上传封面 (使用第一张图作为封面)
        logger.info("上传封面图片...")
        thumb_media_id = self.upload_thumb(charts[0])
        
        # 5. 构建内容
        logger.info("构建文章内容...")
        markdown_content = content_gen.generate_skill_markdown(chart_urls)
        html_content = StyleRenderer.render(markdown_content)
        
        # 6. 提交草稿
        logger.info("提交草稿...")
        draft_id = self.create_draft(
            "AI 不再只会“嘴炮”？深度解析 AI Skills 让大模型有了双手", 
            html_content, 
            thumb_media_id,
            "ChatGPT 只是开始，AI Skill 才是让它真正“干活”的关键。一文看懂 AI 如何连接真实世界。"
        )
        
        logger.info(f"发布流程完成！草稿ID: {draft_id}")
        return draft_id

    def run_deep_dive_agent_pipeline(self):
        """执行深度科普版 (V3) Agent 文章发布流程"""
        logger.info("开始执行深度科普版 Agent 文章发布流程...")
        
        # 1. 初始化
        self.get_access_token()
        chart_gen = ChartGenerator()
        content_gen = ContentGenerator()
        
        # 2. 生成图表
        logger.info("生成 Agent 相关图表...")
        charts = chart_gen.generate_agent_charts()
        
        # 3. 上传图片
        logger.info("上传图片到微信服务器...")
        chart_urls = []
        for chart_path in charts:
            url = self.upload_image(chart_path)
            chart_urls.append(url)
            
        # 4. 上传封面 (使用第一张图作为封面 - 市场趋势图)
        logger.info("上传封面图片...")
        thumb_media_id = self.upload_thumb(charts[0])
        
        # 5. 构建内容 (使用 V3 深度科普版)
        logger.info("构建 V3 文章内容...")
        markdown_content = content_gen.generate_deep_dive_agent_markdown(chart_urls)
        html_content = StyleRenderer.render(markdown_content)
        
        # 6. 提交草稿
        logger.info("提交草稿...")
        draft_id = self.create_draft(
            "深度拆解：为什么比尔·盖茨和吴恩达都说 AI Agent 是下一个风口？", 
            html_content, 
            thumb_media_id,
            "ChatGPT 只是开始，Agent 才是未来。本文用 2000 字深度剖析 AI Agent 的内核与机遇。"
        )
        
        logger.info(f"发布流程完成！草稿ID: {draft_id}")
        return draft_id

    def run_mcp_pipeline(self):
        """执行 MCP 科普文章发布流程"""
        print("\n=== 开始执行 MCP 文章发布流程 ===")
        
        # 1. 获取 Access Token
        self.get_access_token()
        chart_gen = ChartGenerator()
        content_gen = ContentGenerator()
        
        # 2. 生成图表
        print("正在生成图表...")
        charts = chart_gen.generate_mcp_charts()
        
        # 2.1 下载网络图片
        print("正在下载网络图片以丰富内容...")
        # 官方 MCP 架构图 (来自 mintcdn/modelcontextprotocol.io)
        mcp_official_url = "https://mintcdn.com/mcp/bEUxYpZqie0DsluH/images/mcp-simple-diagram.png?fit=max&auto=format&n=bEUxYpZqie0DsluH&q=85&s=35268aa0ad50b8c385913810e7604550"
        downloaded_chart = ImageDownloader.download(
            mcp_official_url, 
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "charts", "mcp_official_diagram.png")
        )
        if downloaded_chart:
            # 将下载的图片插入到列表最前面，作为核心架构图
            charts.insert(0, downloaded_chart)
            
        print(f"准备上传的图表列表: {charts}")
        
        # 3. 上传图表
        print("正在上传图片到微信服务器...")
        chart_urls = []
        for chart_path in charts:
            url = self.upload_image(chart_path)
            chart_urls.append(url)
            print(f"图片上传成功: {url}")
            
        # 4. 上传封面图 (使用第一张图作为封面)
        print("正在上传封面图...")
        thumb_media_id = self.upload_thumb(charts[0])
        print(f"封面图上传成功，media_id: {thumb_media_id}")
        
        # 5. 生成文章内容
        print("正在生成文章内容...")
        markdown_content = content_gen.generate_mcp_markdown(chart_urls)
        
        # 6. 渲染 HTML
        print("正在渲染 HTML...")
        html_content = StyleRenderer.render(markdown_content)
        
        # 7. 创建草稿
        print("正在创建草稿...")
        draft_id = self.create_draft(
            "打破数据孤岛！Anthropic 发布的 MCP 协议究竟是什么？",
            html_content,
            thumb_media_id,
            "AI 时代的 USB-C 接口来了。一文看懂 MCP 协议如何解决 AI 连接难题。"
        )
        print(f"草稿创建成功！Draft ID: {draft_id}")
        return draft_id

    def generate_local_agent_article(self):
        """本地生成 Agent 科普文章（不上传）"""
        logger.info("开始本地生成 Agent 科普文章...")
        
        chart_gen = ChartGenerator()
        content_gen = ContentGenerator()
        
        # 1. 生成图表
        logger.info("生成 Agent 相关图表...")
        charts = chart_gen.generate_agent_charts()
        
        # 2. 构建内容（使用本地路径）
        # 注意：Markdown 中的图片路径如果是本地绝对路径，可能无法在某些编辑器预览
        # 这里我们使用相对路径，假设 Markdown 文件和 charts 目录的关系
        
        chart_urls = []
        for chart_path in charts:
            # 获取相对路径或绝对路径
            # 这里为了简单，直接用绝对路径，或者 file:/// 协议
            chart_urls.append(f"{chart_path}") 
            
        logger.info("构建文章内容...")
        markdown_content = content_gen.generate_agent_markdown(chart_urls)
        
        # 3. 保存文件
        output_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "agent_article.md")
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(markdown_content)
            
        logger.info(f"文章已保存至: {output_file}")
        return output_file

    def generate_local_operational_article(self):
        """本地生成深度科普版 Agent 文章 (V3)"""
        logger.info("开始本地生成深度科普版 Agent 文章 (V3)...")
        
        chart_gen = ChartGenerator()
        content_gen = ContentGenerator()
        
        # 1. 生成图表 (复用现有的)
        logger.info("生成 Agent 相关图表...")
        charts = chart_gen.generate_agent_charts()
        
        chart_urls = []
        for chart_path in charts:
            chart_urls.append(f"{chart_path}") 
            
        logger.info("构建深度科普版文章内容...")
        # 使用新的 V3 生成方法
        markdown_content = content_gen.generate_deep_dive_agent_markdown(chart_urls)
        
        # 3. 保存文件
        output_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "agent_article_v3.md")
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(markdown_content)
            
        logger.info(f"深度科普版文章已保存至: {output_file}")
        return output_file

    def run_agent_pipeline(self):
        """执行 Agent 科普文章发布流程"""
        logger.info("开始执行 Agent 科普文章发布流程...")
        
        # 1. 初始化
        self.get_access_token()
        chart_gen = ChartGenerator()
        content_gen = ContentGenerator()
        
        # 2. 生成图表
        logger.info("生成 Agent 相关图表...")
        charts = chart_gen.generate_agent_charts()
        
        # 3. 上传图片
        logger.info("上传图片到微信服务器...")
        chart_urls = []
        for chart_path in charts:
            url = self.upload_image(chart_path)
            chart_urls.append(url)
            
        # 4. 上传封面 (使用第一张图作为封面)
        logger.info("上传封面图片...")
        thumb_media_id = self.upload_thumb(charts[0])
        
        # 5. 构建内容
        logger.info("构建文章内容...")
        markdown_content = content_gen.generate_agent_markdown(chart_urls)
        html_content = StyleRenderer.render(markdown_content)
        
        # 6. 提交草稿
        logger.info("提交草稿...")
        draft_id = self.create_draft(
            "一文读懂 AI Agent：人工智能的“下半场”", 
            html_content, 
            thumb_media_id,
            "ChatGPT 只是开始，Agent 才是未来。本文带你深入了解 AI Agent 的核心架构与应用场景。"
        )
        
        logger.info(f"发布流程完成！草稿ID: {draft_id}")
        return draft_id
