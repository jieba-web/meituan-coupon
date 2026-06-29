import requests
import time
import os
import hmac
import hashlib
import random

# 从 GitHub Secrets 读取
COOKIE = os.environ.get("MEITUAN_COOKIE", "")
PUSH_TOKEN = os.environ.get("PUSHPLUS_TOKEN", "")

def send_push(content):
    """通过 PushPlus 推送消息到微信"""
    if not PUSH_TOKEN:
        print("未配置 PushPlus Token，跳过推送")
        return
    url = "https://www.pushplus.plus/api/send"
    data = {"token": PUSH_TOKEN, "title": "美团抢券结果", "content": content}
    try:
        requests.post(url, json=data, timeout=5)
    except Exception as e:
        print("推送失败:", e)

def grab_coupon():
    """抢券主函数 - 需要替换成实际的接口"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Cookie": COOKIE,
        "Referer": "https://waimai.meituan.com/"
    }
    
    # ⚠️ 重点：这里的 URL 是示例，实际需要你自己抓包获取真实的领券接口
    # 不同活动接口不同，需要替换
    url = "https://waimai.meituan.com/api/coupon/receive"
    
    # 这里需要根据实际接口填写参数
    params = {
        "actId": "你的活动ID",  # 需要自己抓包获取
        "token": COOKIE.split("token=")[1].split(";")[0] if "token=" in COOKIE else ""
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=5)
        result = response.text
        print("抢券结果:", result)
        
        # 简单的成功判断（实际需根据返回内容调整）
        if "成功" in result or "领取" in result:
            send_push(f"✅ 抢券成功！\n{result[:200]}")
        else:
            send_push(f"❌ 未抢到或已领完\n{result[:200]}")
    except Exception as e:
        print("请求失败:", e)
        send_push(f"⚠️ 脚本执行异常: {str(e)}")

def wait_until_target_time():
    """等待到 11:00、17:00、21:00 执行"""
    target_hours = [11, 17, 21]
    while True:
        now = time.localtime()
        if now.tm_hour in target_hours and now.tm_min == 0 and now.tm_sec <= 3:
            print(f"到达目标时间 {now.tm_hour}:00，开始执行...")
            grab_coupon()
            # 执行后等待一分钟，避免重复触发
            time.sleep(60)
        # 每2秒检查一次，频率不要太高
        time.sleep(2)

if __name__ == "__main__":
    if not COOKIE:
        print("❌ 未检测到 COOKIE，请检查 GitHub Secrets 配置")
        send_push("⚠️ 脚本启动失败：未配置 Cookie")
    else:
        print("✅ 脚本已启动，等待整点...")
        wait_until_target_time()
