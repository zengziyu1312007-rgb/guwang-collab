#!/usr/bin/env python3
"""蛊王切片作品榜后端：链接解析(自动抓封面/标题/平台) + 作品提交入库 + 排行榜读取"""
import json, os, re, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, quote

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.environ.get('DATA_FILE', os.path.join(BASE, 'data.json'))

# 影响力指数公式（暂定，待用户确认）
# impact = 点赞*0.1 + 收藏*0.2 + 评论*0.5 + 转发*1.0
def calc_impact(likes, collects, comments, shares):
    return round(likes * 0.1 + collects * 0.2 + comments * 0.5 + shares * 1.0, 2)

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except Exception:
                return []
    return []

def save_data(data):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def encode_url(u):
    """对含中文/非 ASCII 的路径与查询串做百分号编码，避免 urllib ascii 报错"""
    p = urlparse(u)
    path = quote(p.path, safe="/%")
    query = quote(p.query, safe="=&%")
    return p._replace(path=path, query=query).geturl()

def parse_url(url):
    """请求链接，解析 og:image / og:title 等元信息"""
    ua = ('Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) '
          'AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1')
    req = urllib.request.Request(encode_url(url), headers={'User-Agent': ua})
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            html = resp.read().decode('utf-8', errors='ignore')
            final_url = resp.geturl()
    except Exception as e:
        return {'ok': False, 'error': '抓取失败：' + str(e)}

    def og(prop):
        for pat in (r'property=["\']og:' + prop + r'["\'][^>]*content=["\']([^"\']*)',
                    r'content=["\']([^"\']*)["\'][^>]*property=["\']og:' + prop + r'["\']'):
            m = re.search(pat, html, re.I)
            if m:
                return m.group(1)
        return ''

    title = og('title')
    if not title:
        m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
        if m:
            title = m.group(1).strip()
    image = og('image')
    host = urlparse(final_url).netloc.lower()
    if 'xiaohongshu' in host or 'xhslink' in host:
        platform = '小红书'
    elif 'douyin' in host:
        platform = '抖音'
    else:
        platform = '其他'
    return {'ok': True, 'title': title, 'image': image, 'platform': platform, 'finalUrl': final_url}

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body=b'', ctype='application/json'):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Cache-Control', 'no-cache')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        if body and self.command != 'HEAD':
            self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(200)

    def do_POST(self):
        path = self.path.split('?')[0]
        length = int(self.headers.get('Content-Length', 0))
        raw = self.rfile.read(length) if length else b''
        try:
            payload = json.loads(raw) if raw else {}
        except Exception:
            payload = {}
        if path == '/api/parse':
            url = payload.get('url', '').strip()
            if not url:
                self._send(400, json.dumps({'ok': False, 'error': '缺少 url'}).encode())
                return
            result = parse_url(url)
            self._send(200, json.dumps(result, ensure_ascii=False).encode())
        elif path == '/api/submit':
            try:
                likes = int(payload.get('likes', 0) or 0)
                collects = int(payload.get('collects', 0) or 0)
                comments = int(payload.get('comments', 0) or 0)
                shares = int(payload.get('shares', 0) or 0)
            except Exception:
                likes = collects = comments = shares = 0
            work = {
                'title': payload.get('title', ''),
                'author': payload.get('author', ''),
                'platform': payload.get('platform', ''),
                'image': payload.get('image', ''),
                'likes': likes,
                'collects': collects,
                'comments': comments,
                'shares': shares,
                'impact': calc_impact(likes, collects, comments, shares)
            }
            data = load_data()
            data.append(work)
            save_data(data)
            self._send(200, json.dumps({'ok': True, 'impact': work['impact']}, ensure_ascii=False).encode())
        else:
            self._send(404, json.dumps({'error': 'not found'}).encode())

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = self.path.split('?')[0]
        if path == '/api/works':
            self._send(200, json.dumps(load_data(), ensure_ascii=False).encode())
            return
        if path == '/':
            path = '/rank.html'
        fp = os.path.join(BASE, path.lstrip('/'))
        if not os.path.isfile(fp):
            self._send(404, b'not found', 'text/plain')
            return
        ext = os.path.splitext(fp)[1]
        ctypes = {
            '.html': 'text/html; charset=utf-8', '.css': 'text/css',
            '.js': 'application/javascript', '.png': 'image/png',
            '.jpg': 'image/jpeg', '.json': 'application/json'
        }
        with open(fp, 'rb') as f:
            body = f.read()
        self._send(200, b'' if self.command == 'HEAD' else body, ctypes.get(ext, 'application/octet-stream'))

    def log_message(self, *a):
        pass

if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    HOST = os.environ.get('HOST', '127.0.0.1')
    print('serving on', HOST, PORT)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
