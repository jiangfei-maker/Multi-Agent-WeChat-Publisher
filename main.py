
import sys
import os

# 将 src 目录添加到 Python 路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.core.publisher import WeChatPublisher

def main():
    try:
        publisher = WeChatPublisher()
        # 尝试 Agent 文章发布流程
        try:
            draft_id = publisher.run_agent_pipeline()
            print("\n" + "="*30)
            print(f"发布成功！\n草稿 ID: {draft_id}")
            print("请前往微信公众号后台 -> 草稿箱 查看并发布。")
            print("="*30 + "\n")
        except Exception as e:
            print(f"\n发布失败 (可能是因为 IP 白名单或 Token 问题): {e}")
            print("正在转为本地生成模式...")
            output_path = publisher.generate_local_agent_article()
            print("\n" + "="*30)
            print(f"本地文章生成成功！\n文件路径: {output_path}")
            print("您可以直接使用该 Markdown 文件和生成的图表进行发布。")
            print("="*30 + "\n")
            
    except Exception as e:
        print(f"\n程序运行错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
