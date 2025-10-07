# ai_web_handler.py
import logging
import re
import traceback

from playwright.async_api import async_playwright

import asyncio
import os

from models.Response import Response


async def set_up_browser(user_data_dir: str):
    try:
        playwright = await async_playwright().start()
        if not os.path.exists(user_data_dir):
            print("-" * 50)
            print(f"认证文件夹 '{user_data_dir}' 不存在。")
            print("即将启动 Firefox 浏览器，请在打开的窗口中手动登录 Telegram。")
            print("登录成功后，请手动关闭浏览器窗口，程序将继续。")
            print("您的登录状态将被保存，下次运行时无需再次登录。")
            print("-" * 50)

        browser = await playwright.firefox.launch_persistent_context(user_data_dir, headless=eval(os.getenv('headless_browser')))  # 启动Firefox浏览器

        if not browser.pages:
            await browser.new_page()
        return playwright, browser
    except Exception as e:
        logging.error(f"Error setting up driver: {traceback.format_exc()}")
        return None, None


async def interact_with_ai(page, user_message: str) -> Response:
    with open('prompt.txt', 'r', encoding='utf-8') as f:
        prompt = f.read()
    prompt = prompt.replace("{symbol}", user_message).replace('\n', ' ')
    await asyncio.sleep(2)  # 等待页面加载

    # 输入消息（替换 selector 为实际输入框）
    text_area = page.locator('textarea[autocapitalize="sentences"][autocomplete="on"]').first
    await text_area.type(prompt)  # 模拟人类输入，延迟100ms
    # 模拟按下 Enter 键提交
    await text_area.press("Enter")

    await asyncio.sleep(3)
    latest_response = page.locator('div[class="css-175oi2r r-13qz1uu"]').first
    await asyncio.sleep(12)
    code_element = latest_response.locator('code')
    if await code_element.count() > 0:
        raw_text = await code_element.first.inner_html()
        clean_text = re.sub(r'<[^>]+>', '', raw_text)
        response_text = ' '.join(clean_text.split()).strip()
    else:

        response_text = await latest_response.locator('div[class="css-175oi2r r-3pj75a"]').locator(
            'div[dir="ltr"]').locator(
            'span[class="css-1jxf684 r-bcqeeo r-1ttztb7 r-qvutc0 r-poiln3"]').first.inner_text()
    if not response_text:
        return None
    rsp = Response()
    rsp.parse_response(response_text)
    return rsp
