import requests
import time
import os
from feedgen.feed import FeedGenerator

# 1. 这里一定要填入你抓到的真实 SESSDATA！
import os
SESSDATA = os.getenv('BILI_SESSDATA')
UID = "201541270"

def fetch_bilibili_videos(uid):
    url = f"https://api.bilibili.com/x/space/arc/search?mid={uid}&ps=10&tid=0&pn=1&keyword=&order=pubdate"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Cookie": f"SESSDATA={SESSDATA}",
        "Referer": f"https://space.bilibili.com/{uid}"
    }
    
    print(f"正在请求 B 站 API，UID: {uid}...")
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        print(f"API 返回码: {data.get('code')}，消息: {data.get('message')}")
        
        if data.get('code') == 0:
            vlist = data.get('data', {}).get('list', {}).get('vlist', [])
            print(f"成功抓取到 {len(vlist)} 条视频动态")
            return vlist
        else:
            return []
    except Exception as e:
        print(f"请求发生异常: {e}")
        return []

def generate_xml(vlist):
    try:
        fg = FeedGenerator()
        fg.id(f'https://space.bilibili.com/{UID}')
        fg.title('年年有鱼 B站更新')
        fg.link(href=f'https://space.bilibili.com/{UID}', rel='alternate')
        fg.description('GitHub Actions 自动生成')

        for video in vlist:
            fe = fg.add_entry()
            fe.id(video['bvid'])
            fe.title(video['title'])
            fe.link(href=f"https://www.bilibili.com/video/{video['bvid']}")
            fe.description(f"<img src='{video['pic']}'/><br/>{video['description']}")
            fe.pubDate(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(video['created'])))

        fg.rss_file('bili_feed.xml')
        # 获取文件绝对路径，方便你去找
        print(f"✅ 成功！文件保存在: {os.path.abspath('bili_feed.xml')}")
    except Exception as e:
        print(f"生成 XML 失败: {e}")

if __name__ == "__main__":
    videos = fetch_bilibili_videos(UID)
    if videos:
        generate_xml(videos)
    else:
        print("❌ 未抓取到内容，请检查 SESSDATA 是否失效或被风控。")