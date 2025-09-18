#!/usr/bin/env python3
import asyncio
import os
import subprocess
import time
from playwright.async_api import async_playwright

async def take_hq_screenshot():
    # 首先启动HTTP服务器
    server_process = subprocess.Popen(
        ['python3', 'server.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # 等待服务器启动
    print("等待服务器启动...")
    time.sleep(3)
    
    try:
        async with async_playwright() as p:
            # 启动浏览器
            browser = await p.chromium.launch()
            page = await browser.new_page()
            
            # 设置高DPI和视口大小
            await page.set_viewport_size({
                "width": 1080,
                "height": 2340
            })
            
            # 访问页面
            url = "http://localhost:8003/transaction_detail.html"
            print(f"正在访问: {url}")
            
            try:
                await page.goto(url, wait_until="networkidle")
                
                # 等待页面完全加载
                await page.wait_for_timeout(2000)
                
                # 截取高质量PNG截图
                print("正在截取高质量PNG截图...")
                await page.screenshot(
                    path="transaction_detail_hq.png",
                    full_page=True,
                    type="png"
                )
                
                print("✅ 高质量PNG截图已保存为: transaction_detail_hq.png")
                
                # 同时生成JPEG版本
                print("正在生成JPEG版本...")
                await page.screenshot(
                    path="transaction_detail_hq.jpg",
                    full_page=True,
                    quality=95,
                    type="jpeg"
                )
                
                print("✅ JPEG版本已保存为: transaction_detail_hq.jpg")
                
            except Exception as e:
                print(f"❌ 访问页面时出错: {e}")
                print("请确保服务器正在运行并且页面可以访问")
            
            await browser.close()
            
    except Exception as e:
        print(f"❌ 截图过程出错: {e}")
    finally:
        # 关闭服务器
        server_process.terminate()
        server_process.wait()
        print("服务器已关闭")

if __name__ == "__main__":
    asyncio.run(take_hq_screenshot()) 