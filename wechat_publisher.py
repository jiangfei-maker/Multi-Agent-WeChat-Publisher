import os
import json
import requests
import markdown
import re
from bs4 import BeautifulSoup
import sys
import subprocess

# 简单的配置类
class Settings:
    def __init__(self):
        self.app_id = self._load_env("WECHAT_APP_ID")
        self.app_secret = self._load_env("WECHAT_APP_SECRET")
        
    def _load_env(self, key):
        # 尝试从.env文件读取
        env_path = os.path.join(os.path.dirname(__file__), '.env')
        if os.path.exists(env_path):
            with open(env_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip().startswith(key):
                        return line.split('=')[1].strip()
        return os.environ.get(key, "")

def log_progress(msg):
    try:
        with open("progress.txt", "a", encoding="utf-8") as f:
            f.write(msg + "\n")
        print(msg)
        sys.stdout.flush()
    except Exception:
        pass

class WeChatPublisher:
    def __init__(self):
        log_progress("Initializing WeChatPublisher...")
        self.settings = Settings()
        self.cover_media_id = None
        try:
            self.access_token = self.get_access_token()
            self.offline_mode = False
        except Exception as e:
            log_progress(f"Warning: {e}")
            log_progress("进入离线模式：仅生成本地HTML预览文件，不上传图片和发布草稿。")
            self.access_token = None
            self.offline_mode = True

    def get_access_token(self):
        if not self.settings.app_id or not self.settings.app_secret:
             raise Exception("AppID或AppSecret未配置")
             
        url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={self.settings.app_id}&secret={self.settings.app_secret}"
        resp = requests.get(url)
        data = resp.json()
        if "access_token" in data:
            log_progress("获取Access Token成功")
            return data["access_token"]
        else:
            raise Exception(f"获取Access Token失败: {data}")

    def upload_image(self, image_path):
        if self.offline_mode:
            # 离线模式下，返回本地路径（相对路径用于浏览器预览）
            return "local_mode", image_path

        # 确保路径存在
        if not os.path.exists(image_path):
            log_progress(f"Warning: Image not found {image_path}")
            return None, None

        log_progress(f"Uploading {os.path.basename(image_path)} using curl...")

        url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={self.access_token}&type=image"
        
        # Ensure image path is properly formatted for curl
        cmd = [
            "curl.exe", 
            "-s", # Silent mode
            "-F", f"media=@{image_path}", 
            url
        ]
        
        try:
            # Run curl
            log_progress(f"DEBUG: Starting curl for {os.path.basename(image_path)}")
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
            log_progress(f"DEBUG: Curl finished with rc={result.returncode}")
            
            if result.returncode != 0:
                log_progress(f"Curl failed: {result.stderr}")
                return None, None
            
            # log_progress(f"Curl output: {result.stdout}")
            try:
                data = json.loads(result.stdout)
            except json.JSONDecodeError:
                log_progress(f"JSON Decode Error. Curl output: {result.stdout}")
                return None, None

            if "media_id" in data:
                log_progress(f"图片上传成功: {os.path.basename(image_path)}")
                return data["media_id"], data["url"]
            else:
                log_progress(f"图片上传失败: {data}")
                return None, None

        except Exception as e:
            log_progress(f"Upload error (curl): {e}")
            import traceback
            log_progress(traceback.format_exc())
            return None, None

    def add_inline_styles(self, html_content):
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 样式定义
        styles = {
            "h1": "font-size: 22px; font-weight: bold; color: #333; margin: 20px 0 15px; text-align: center;",
            "h2": "font-size: 18px; font-weight: bold; color: #1f8ba3; margin: 25px 0 15px; border-left: 4px solid #1f8ba3; padding-left: 10px;",
            "h3": "font-size: 16px; font-weight: bold; color: #333; margin: 20px 0 10px;",
            "p": "font-size: 16px; color: #333; line-height: 1.8; margin-bottom: 15px; text-align: justify;",
            "li": "font-size: 16px; color: #333; line-height: 1.8; margin-bottom: 8px;",
            "blockquote": "font-size: 15px; color: #666; border-left: 4px solid #ddd; padding: 10px 15px; background-color: #f8f8f8; margin: 15px 0;",
            "strong": "font-weight: bold; color: #1f8ba3;"
        }

        for tag, style in styles.items():
            for element in soup.find_all(tag):
                element['style'] = style
                
        return str(soup)

    def process_content(self, markdown_text):
        # 1. 转换 Markdown 为 HTML
        html = markdown.markdown(markdown_text)
        
        # 2. 处理图片：上传并替换 URL，添加注脚
        def replace_image(match):
            alt_text = match.group(1)
            local_path = match.group(2)
            log_progress(f"Processing image: {alt_text} -> {local_path}")
            
            # 转换为绝对路径
            if not os.path.isabs(local_path):
                local_path = os.path.join(os.getcwd(), local_path)
            
            media_id, result_url = self.upload_image(local_path)
            
            if media_id and not self.cover_media_id:
                self.cover_media_id = media_id
                log_progress(f"已设置封面图 ID: {media_id}")

            if result_url:
                img_tag = f'<img src="{result_url}" alt="{alt_text}" style="width: 100%; border-radius: 6px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); display: block; margin: 0 auto;" />'
                if alt_text:
                    # 使用 span + br 结构避免微信编辑器过滤
                    caption_html = f'<br/><span style="display: block; text-align: center; color: #888; font-size: 14px; margin-top: 6px; line-height: 1.6;">{alt_text}</span>'
                    return f'<span style="display: block; text-align: center; margin: 20px 0;">{img_tag}{caption_html}</span>'
                return f'<span style="display: block; margin: 20px 0;">{img_tag}</span>'
            else:
                return f'<p>[图片上传失败: {alt_text}]</p>'

        pattern = r'!\[(.*?)\]\((.*?)\)'
        processed_md = re.sub(pattern, replace_image, markdown_text)
        
        # 再次转换为 HTML
        final_html = markdown.markdown(processed_md)
        
        # 3. 添加内联样式
        final_html = self.add_inline_styles(final_html)
        
        return final_html

    def strip_html_tags(self, text):
        clean = re.compile('<.*?>')
        return re.sub(clean, '', text)

    def publish_draft(self, title, content, author="AI助手"):
        log_progress(f"Preparing to publish draft with title: {title} (Length: {len(title.encode('utf-8'))} bytes)")
        if self.offline_mode:
            filename = f"preview_{title}.html"
            # 简单的HTML包裹
            full_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>{title}</title>
                <style>
                    body {{ max-width: 800px; margin: 0 auto; padding: 20px; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
                </style>
            </head>
            <body>
                <h1 style="text-align: center;">{title}</h1>
                {content}
            </body>
            </html>
            """
            with open(filename, "w", encoding="utf-8") as f:
                f.write(full_html)
            log_progress(f"离线模式：已生成本地预览文件 {filename}")
            return "offline_success"

        url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={self.access_token}"
        
        if not self.cover_media_id:
            log_progress("Warning: 未找到封面图 (thumb_media_id)，发布可能会失败。")

        # 提取纯文本摘要，避免HTML标签泄露
        digest_text = self.strip_html_tags(content)[:120].replace('\n', ' ').strip()
        log_progress(f"Generated digest: {digest_text}...")

        payload = {
            "articles": [
                {
                    "title": title,
                    "author": author,
                    "digest": digest_text,
                    "content": content,
                    "content_source_url": "",
                    "thumb_media_id": self.cover_media_id,
                    "need_open_comment": 1,
                    "only_fans_can_comment": 0
                }
            ]
        }
        
        # 使用 ensure_ascii=False 确保中文不被转义，并手动 encode 为 utf-8
        json_str = json.dumps(payload, ensure_ascii=False)
        resp = requests.post(url, data=json_str.encode('utf-8'), headers={'Content-Type': 'application/json; charset=utf-8'})
        data = resp.json()
        
        # Write result to file
        with open("publish_result.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
            
        if "media_id" in data:
            log_progress(f"草稿发布成功！Media ID: {data['media_id']}")
            return data['media_id']
        else:
            log_progress(f"草稿发布失败: {data}")
            return None
