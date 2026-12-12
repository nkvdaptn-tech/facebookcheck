import re
import os
from datetime import datetime, timezone, timedelta
from urllib.parse import urlparse
import requests
import yt_dlp

TZ = timezone(timedelta(hours=7))

def allowed(url):
    p = urlparse(url)
    return p.scheme == 'https' and (p.hostname == 'facebook.com' or (p.hostname or '').endswith('.facebook.com') or p.hostname == 'fb.watch') and not p.username and not p.password and p.port in (None, 443)

def inspect(url):
    if not allowed(url):
        raise ValueError('Link Facebook không hợp lệ')
    original = url
    try:
        for _ in range(6):
            with requests.get(url, timeout=12, allow_redirects=False, stream=True) as r:
                if not r.is_redirect: break
                from urllib.parse import urljoin
                target = urljoin(url, r.headers['Location'])
                if not allowed(target): break
                url = target
    except requests.RequestException:
        url = original
    info = {}
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True, 'skip_download': True, 'no_playlist': True, 'socket_timeout': 15, 'retries': 0, 'extractor_retries': 0, 'allowed_extractors': ['facebook.*']}) as ydl:
            info = ydl.extract_info(url, download=False) or {}
    except Exception:
        pass
    data = {'name': info.get('uploader') or info.get('channel'), 'username': None, 'followers': info.get('channel_follower_count'), 'views': info.get('view_count'), 'timestamp': info.get('timestamp'), 'date': info.get('upload_date')}
    profile = info.get('uploader_url') or info.get('channel_url')
    if profile and allowed(profile):
        path = urlparse(profile).path.strip('/')
        if re.fullmatch(r'[A-Za-z0-9.]+', path) and not path.isdigit() and path not in ('profile.php','watch','reel','video','share','login.php'):
            data['username'] = path
    if os.getenv('USE_BROWSER') == '1' and any(data[k] is None for k in ('name','views','followers','username')):
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                try:
                    page = browser.new_page(locale='en-US')
                    page.goto(url, wait_until='domcontentloaded', timeout=20000)
                    for label in ('Close','Dismiss','Not now'):
                        try:
                            dialog = page.get_by_role('dialog')
                            btn = dialog.get_by_role('button', name=label, exact=True).first
                            if btn.is_visible(): btn.click(timeout=1000)
                        except Exception: pass
                    # Only use explicit video metadata, not arbitrary page-wide counts.
                    for key, selector in [('views','meta[itemprop="interactionCount"]')]:
                        if data[key] is None:
                            # interactionCount alone is ambiguous; do not treat as views.
                            pass
                    if data['timestamp'] is None and data['date'] is None:
                        el = page.locator('meta[itemprop="uploadDate"]').first
                        if el.count():
                            value = el.get_attribute('content')
                            if value:
                                dt = datetime.fromisoformat(value.replace('Z','+00:00'))
                                if dt.tzinfo: data['timestamp'] = dt.timestamp()
                    # Read profile only when extractor identifies its URL.
                    if profile and allowed(profile) and data['followers'] is None:
                        page.goto(profile, wait_until='domcontentloaded', timeout=20000)
                        header = page.get_by_role('main').first
                        if header.count():
                            lines = header.inner_text(timeout=3000).splitlines()[:12]
                            matches = [m.group(1) for line in lines if (m := re.fullmatch(r'\s*([\d,.]+\s*[KMB]?)\s+followers\s*', line, re.I))]
                            if len(matches)==1: data['followers'] = matches[0] + ' (hiển thị)'
                finally: browser.close()
        except Exception:
            pass
    return data

def format_result(data):
    def show(v):
        if v is None or v == '': return 'Không truy xuất được'
        return f'{v:,}'.replace(',', '.') if isinstance(v,int) else str(v)
    date = 'Không truy xuất được'; age = 'Không xác định'; status = '⚠️ Chưa xác định điều kiện 30 ngày'
    now = datetime.now(TZ)
    try:
        if data['timestamp'] is not None:
            dt = datetime.fromtimestamp(data['timestamp'], TZ)
            delta = now - dt
            date = dt.strftime('%d/%m/%Y %H:%M:%S (GMT+7)')
            age = f'{delta.days} ngày trước' if delta.total_seconds() >= 0 else 'Ngày trong tương lai'
            status = '✅ Trong vòng 30 ngày' if timedelta(0) <= delta <= timedelta(days=30) else '❌ Ngoài điều kiện 30 ngày'
        elif data['date']:
            dt = datetime.strptime(data['date'], '%Y%m%d')
            date = dt.strftime('%d/%m/%Y') + ' (chưa rõ giờ/múi giờ)'
    except (ValueError, TypeError, OverflowError): pass
    return '\n'.join(['FACEBOOK', '👤 Tên: '+show(data['name']), '🔗 Username: '+show(data['username']), '👥 Followers: '+show(data['followers']), '👁 Views: '+show(data['views']), '📅 Ngày đăng: '+date, '⏳ Thời gian: '+age, status])
