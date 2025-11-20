import random
import os
from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)

DOWNLOAD_FOLDER = 'downloads'
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

# --- প্রক্সি হ্যান্ডলার ---
def get_random_auth_proxy():
    proxy_file = 'auth_proxies.txt'
    if not os.path.exists(proxy_file):
        return None
    try:
        with open(proxy_file, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
            if not lines: return None
            parts = random.choice(lines).split(':')
            if len(parts) == 4:
                ip, port, user, password = parts
                return f"http://{user}:{password}@{ip}:{port}"
    except Exception as e:
        print(f"Proxy Error: {e}")
        return None

# --- মেইন রুট ---
@app.route('/')
def home():
    return "TikTok Server is Running! 🚀"

@app.route('/download', methods=['POST'])
def download_tiktok():
    data = request.get_json()
    video_url = data.get('url')
    
    if not video_url:
        return jsonify({'error': 'URL is required'}), 400

    # শুধু TikTok চেক করা হচ্ছে
    if "tiktok.com" not in video_url:
        return jsonify({'error': 'Only TikTok URLs are allowed!'}), 400

    try:
        proxy_url = get_random_auth_proxy()
        print(f"Downloading with Proxy: {proxy_url}")

        ydl_opts = {
            'format': 'mp4',
            'outtmpl': f'{DOWNLOAD_FOLDER}/%(title)s.%(ext)s',
            'noplaylist': True,
            'proxy': proxy_url,
            # TikTok এর জন্য ইউজার এজেন্ট জরুরি
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        }

        file_path = ""
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)
            file_path = ydl.prepare_filename(info)

        return send_file(file_path, as_attachment=True)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Codespace এ পোর্ট 8080 বা 5000 দুটোই চলে, আমরা 5000 রাখলাম
    app.run(debug=True, port=5000, host='0.0.0.0')
