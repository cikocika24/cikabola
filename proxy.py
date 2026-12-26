import urllib3
import requests
from flask import Flask, request, render_template_string, Response

# Menonaktifkan peringatan SSL di terminal
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

HTML_FORM = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Web Browser Simulasi US</title>
    <style>
        body { font-family: sans-serif; margin: 0; background: #f1f5f9; }
        .bar { background: #1e293b; color: white; padding: 15px; display: flex; gap: 10px; flex-wrap: wrap; }
        input { padding: 8px; border-radius: 5px; border: none; flex: 1; min-width: 200px; }
        button { padding: 8px 16px; background: #3b82f6; color: white; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }
        .info { padding: 12px 15px; background: #e2e8f0; font-size: 13px; color: #334155; }
    </style>
</head>
<body>
    <form class="bar" method="POST" action="/browse">
        <input type="text" name="proxy" placeholder="Proxy US (contoh: socks5h://192.252.215.5:16137)" value="{{ proxy }}" required>
        <input type="url" name="url" placeholder="URL Tujuan (contoh: https://ipinfo.io)" value="{{ url }}" required>
        <button type="submit">Buka via US</button>
    </form>
    <div class="info">
        Masukkan kredensial <b>Proxy US</b> yang valid, lalu masukkan URL untuk melihat respons seolah-olah diakses dari Amerika Serikat.
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def home():
    return render_template_string(HTML_FORM, proxy="", url="https://ipinfo.io")

@app.route('/browse', methods=['POST'])
def browse():
    target_url = request.form.get('url')
    proxy_url = request.form.get('proxy')

    proxies = {
        "http": proxy_url,
        "https": proxy_url,
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }

    try:
        resp = requests.get(target_url, proxies=proxies, headers=headers, timeout=15, verify=False)
        content_type = resp.headers.get('Content-Type', 'text/html')

        # Menyisipkan tag <base> agar file CSS/gambar dari domain tujuan tetap termuat
        if 'text/html' in content_type:
            html_content = resp.text
            base_tag = f'<base href="{target_url}">'
            if '<head>' in html_content:
                html_content = html_content.replace('<head>', f'<head>{base_tag}', 1)
            else:
                html_content = base_tag + html_content
            return Response(html_content, status=resp.status_code, content_type=content_type)

        return Response(resp.content, status=resp.status_code, content_type=content_type)
    except Exception as e:
        return f"<h3>Gagal terhubung ke Proxy US:</h3><p>{str(e)}</p>", 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
