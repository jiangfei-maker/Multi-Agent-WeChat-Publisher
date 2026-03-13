import markdown
import re

class StyleRenderer:
    # 微信公众号 CSS 样式配置
    STYLES = {
        # 全局容器：增加左右留白，提升阅读呼吸感
        "section": "line-height: 1.8; font-size: 16px; color: #333; font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei UI', 'Microsoft YaHei', Arial, sans-serif; letter-spacing: 0.05em; text-align: justify; padding: 20px 10px;",
        
        # 一级标题：深空蓝背景 + 荧光字，打造强烈的板块分割感
        "h1": "display: block; font-size: 22px; font-weight: bold; color: #ffffff; background: linear-gradient(90deg, #0f2027, #203a43, #2c5364); padding: 15px 20px; margin-top: 50px; margin-bottom: 30px; border-radius: 8px; text-align: center; box-shadow: 0 4px 15px rgba(0,0,0,0.2); letter-spacing: 1px;",
        
        # 二级标题：左侧装饰线 + 渐变底色，科技感十足
        "h2": "font-size: 18px; font-weight: bold; color: #005f73; margin-top: 40px; margin-bottom: 20px; padding: 10px 15px; border-left: 6px solid #e9d8a6; background: linear-gradient(to right, #f1faee, #ffffff); border-radius: 0 8px 8px 0;",
        
        # 三级标题：简约加粗，深灰色
        "h3": "font-size: 17px; font-weight: bold; color: #1d3557; margin-top: 30px; margin-bottom: 15px; padding-left: 10px; border-bottom: 1px dashed #a8dadc; display: inline-block;",
        
        # 正文段落：适度行高，阅读不累
        "p": "margin-bottom: 20px; text-align: justify; color: #4a4a4a;",
        
        # 列表：增加缩进和符号样式
        "ul": "list-style-type: none; padding-left: 0; margin-bottom: 20px;",
        "li": "margin-bottom: 10px; padding-left: 20px; position: relative;",
        # 注意：由于微信不支持伪元素，li 的 bullet 需要在转换时处理，或者依赖简单样式
        
        # 引用块：卡片式设计，带有左侧强调色和轻微阴影
        "blockquote": "margin: 25px 0; padding: 20px; background-color: #f8f9fa; border-left: 5px solid #457b9d; border-radius: 5px; color: #555; font-style: italic; box-shadow: 0 2px 8px rgba(0,0,0,0.05); font-size: 15px;",
        
        # 图片：圆角 + 弥散阴影，居中
        "img": "max-width: 100%; height: auto; border-radius: 12px; display: block; margin: 35px auto 15px; box-shadow: 0 8px 25px rgba(0,0,0,0.15);",
        
        # 图片注脚：小字灰度，居中
        "figcaption": "font-size: 13px; color: #888; text-align: center; margin-bottom: 35px; margin-top: 10px; font-family: 'Kaiti', 'STKaiti', serif;",
        
        # 表格：圆角边框，隔行变色
        "table": "width: 100%; border-collapse: separate; border-spacing: 0; margin: 25px 0; font-size: 14px; border-radius: 8px; overflow: hidden; border: 1px solid #e1e4e8; box-shadow: 0 2px 8px rgba(0,0,0,0.05);",
        "th": "background-color: #f1f8ff; padding: 12px; border-bottom: 1px solid #e1e4e8; font-weight: bold; color: #24292e;",
        "td": "padding: 12px; border-bottom: 1px solid #e1e4e8; color: #586069;",
        
        # 强调文字：加粗变色
        "strong": "font-weight: bold; color: #d90429; background: rgba(217, 4, 41, 0.05); padding: 0 4px; border-radius: 3px;"
    }

    # 代码块特殊样式 - 关键：white-space: pre-wrap 解决换行问题
    PRE_STYLE = "background-color: #282c34; color: #abb2bf; padding: 15px; border-radius: 5px; overflow-x: auto; margin: 20px 0; font-family: Consolas, Monaco, 'Andale Mono', monospace; font-size: 13px; line-height: 1.5; white-space: pre-wrap; word-wrap: break-word;"
    PRE_CODE_STYLE = "background-color: transparent; color: inherit; padding: 0; border-radius: 0; font-family: inherit; white-space: pre-wrap;"
    
    # 内联代码样式
    INLINE_CODE_STYLE = "font-family: Consolas, Monaco, monospace; background-color: #f0f0f0; color: #c7254e; padding: 2px 5px; border-radius: 3px; font-size: 0.9em; margin: 0 2px;"

    @classmethod
    def apply_styles(cls, html_content):
        """将 CSS 样式应用到 HTML 标签中"""
        
        # 1. 保护代码块 (Pre Blocks)
        # 将 <pre>...</pre> 替换为占位符，防止内部内容被错误样式化
        pre_blocks = []
        def save_pre(match):
            pre_blocks.append(match.group(0))
            return f'<PRE_BLOCK_{len(pre_blocks)-1}>'
            
        # 使用 DOTALL 让 . 匹配换行符
        html_content = re.sub(r'<pre.*?>.*?</pre>', save_pre, html_content, flags=re.DOTALL)
        
        # 2. 处理内联代码 (Code)
        # 此时剩下的 code 标签都是内联的
        code_pattern = re.compile(r'<code>(.*?)</code>', re.DOTALL)
        html_content = code_pattern.sub(f'<code style="{cls.INLINE_CODE_STYLE}">\\1</code>', html_content)
        
        # 3. 应用其他通用样式
        for tag, style in cls.STYLES.items():
            # 匹配标签，排除已经有 style 属性的
            pattern = re.compile(f'<{tag}(?![^>]*style=)([^>]*)>', re.IGNORECASE)
            replacement = f'<{tag} style="{style}"\\1>'
            html_content = pattern.sub(replacement, html_content)
            
        # 4. 恢复并处理代码块
        def restore_and_style_pre(match):
            idx = int(match.group(1))
            block = pre_blocks[idx]
            
            # 给 <pre> 标签添加样式
            # 替换第一个 <pre...> 为 <pre style="...">
            block = re.sub(r'^<pre.*?>', f'<pre style="{cls.PRE_STYLE}">', block)
            
            # 给内部的 <code> 标签添加样式 (如果有的话)
            # 这里的 code 标签可能有 class (例如 language-python)，所以不能简单替换
            # 我们直接给它追加 style 属性，或者如果它没有 style 就添加
            # 为了简单起见，我们假设 markdown 生成的 code 标签没有 style
            block = re.sub(r'<code(.*?)>', f'<code style="{cls.PRE_CODE_STYLE}"\\1>', block)
            
            return block

        html_content = re.sub(r'<PRE_BLOCK_(\d+)>', restore_and_style_pre, html_content)
             
        return html_content

    @classmethod
    def render(cls, markdown_text):
        """将 Markdown 转换为适合微信公众号的 HTML"""
        extensions = [
            'markdown.extensions.extra',      # 支持更多 Markdown 语法
            'markdown.extensions.tables',     # 表格
            'markdown.extensions.toc',        # 目录
            'markdown.extensions.fenced_code', # 代码块 ```
            'markdown.extensions.nl2br'       # 将换行符转换为 <br> (可选，但在公众号中通常 p 标签更好)
        ]
        
        # 注意：不使用 nl2br，因为我们依靠 p 标签和 margin 来控制段落
        
        html = markdown.markdown(markdown_text, extensions=extensions)
        styled_html = cls.apply_styles(html)
        
        # 包装容器
        container = f"""
        <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; max-width: 677px; margin: 0 auto; padding: 20px; background-color: #fff;">
            {styled_html}
        </div>
        """
        return container
