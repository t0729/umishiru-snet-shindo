import asyncio
import aiohttp
import requests
import csv
import colorsys
import threading
import numpy as np
from flask import Flask, jsonify
from flask_cors import CORS
from PIL import Image
from io import BytesIO
from datetime import datetime

app = Flask(__name__)
CORS(app)

# --- 設定 ---
PORT = 5000
CSV_PATH = 'snet_msil.csv'
TARGET_TIMES_URL = "https://www.msil.go.jp/data/tiles/smoni/targetTimes.json"
TILE_URL_TEMPLATE = "https://www.msil.go.jp/data/tiles/smoni/tileimage/{basetime}/{validtime}/7/{x}/{y}.png"

# 取得するタイルのリスト
TILES = [
    (113, 50), (113, 51), (114, 47), (114, 48), (114, 49), 
    (114, 50), (114, 51), (115, 47), (115, 48), (115, 49), 
    (115, 50), (116, 47)
]
TILE_SIZE = 256
OFFSET_X = 113 * TILE_SIZE
OFFSET_Y = 47 * TILE_SIZE

msil_points = []
msil_shindo = []

def load_points():
    global msil_points
    """CSVから観測点情報を読み込む (x, y, type, code)"""
    try:
        with open(CSV_PATH, encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader, None)  # ヘッダーを飛ばす

            for row in reader:
                if not row or len(row) < 4: continue
                
                # 文字列を一度floatに変換してから、整数に丸める
                raw_x = float(row[0])
                raw_y = float(row[1])
                code = row[3]
                
                msil_points.append({
                    "x": int(round(raw_x)),
                    "y": int(round(raw_y)),
                    "code": code
                })
        print(f"{len(msil_points)} 点のデータを読み込み")
    except Exception as e:
        print(f"CSV読み取りエラー: {e}")

def color2position(r, g, b):
    """多項式補完(フランソワさんの式)"""
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    if not (v > 0.05 and s > 0.75):
        return None
    if h > 0.1476:
        p = 280.31 * (h ** 6) - 916.05 * (h ** 5) + 1142.6 * (h ** 4) \
            - 709.95 * (h ** 3) + 234.65 * (h ** 2) - 40.27 * h + 3.2217
    elif 0.001 < h <= 0.1476:
        p = 151.4 * (h ** 4) - 49.32 * (h ** 3) + 6.753 * (h ** 2) - 2.481 * h + 0.9033
    else:
        p = -0.005171 * (v ** 2) - 0.3282 * v + 1.2236
    return max(p, 0)

async def fetch_tile(session, url, x, y):
    try:
        async with session.get(url, timeout=5) as resp:
            if resp.status == 200:
                return (x, y, Image.open(BytesIO(await resp.read())).convert("RGB"))
            return (x, y, None)
    except:
        return (x, y, None)

async def update_and_analyze():
    global msil_shindo
    while True:
        try:
            # 1. 最新時刻取得
            r = requests.get(TARGET_TIMES_URL, timeout=5)
            latest = r.json()[-1]
            bt, vt = latest["basetime"], latest["validtime"]

            # 2. タイル取得
            async with aiohttp.ClientSession() as session:
                tasks = [fetch_tile(session, TILE_URL_TEMPLATE.format(basetime=bt, validtime=vt, x=tx, y=ty), tx, ty) for tx, ty in TILES]
                results = await asyncio.gather(*tasks)

            # 3. 画像結合 (横4枚×縦5枚分)
            canvas = Image.new("RGB", (TILE_SIZE * 4, TILE_SIZE * 5), (0, 0, 0))
            for tx, ty, img in results:
                if img:
                    canvas.paste(img, ((tx - 113) * TILE_SIZE, (ty - 47) * TILE_SIZE))
            
            canvas.save("combined_smoni.png")
            
            # 4. 解析
            pix = np.array(canvas)
            new_results = {}
            for pt in msil_points:
                x, y, code = pt["x"], pt["y"], pt["code"]
                
                if 0 <= y < pix.shape[0] and 0 <= x < pix.shape[1]:
                    r, g, b = pix[y, x]
                    pos = color2position(r, g, b)
                    
                    if pos is not None:
                        shindo = round(10.0 * float(pos) - 3.0, 1)
                        shindo = max(-3.0, min(7.0, shindo))
                        new_results[code] = str(shindo)
                    else:
                        new_results[code] = None
                else:
                    new_results[code] = None
            
            new_results["time"] = vt
            msil_shindo = new_results
            print(f"[{datetime.now()}] 更新済み: {vt}")

        except Exception as e:
            print(f"Update Error: {e}")
        
        await asyncio.sleep(30)

@app.route('/shindo')
def get_shindo():
    return jsonify(msil_shindo)

def start_async_loop():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(update_and_analyze())

if __name__ == '__main__':
    load_points()
    threading.Thread(target=start_async_loop, daemon=True).start()
    app.run(host="0.0.0.0", port=PORT)