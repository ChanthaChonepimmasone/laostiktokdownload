import re, tempfile, shutil
from pathlib import Path
from urllib.parse import urlparse
from flask import Flask, request, render_template, send_file
import yt_dlp

app = Flask(__name__)
HOSTS = {"tiktok.com", "www.tiktok.com", "m.tiktok.com", "vm.tiktok.com", "vt.tiktok.com"}

def error(msg, code=400):
    return render_template("index.html", error=msg), code

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/download")
def download():
    url = request.form.get("url", "").strip()
    p = urlparse(url)
    # ຮັບສະເພາະລິ້ງ TikTok ເພື່ອບໍ່ໃຫ້ server ຖືກໃຊ້ໄປດຶງເວັບອື່ນ
    if p.scheme != "https" or p.netloc.lower() not in HOSTS:
        return error("ກະລຸນາວາງລິ້ງ TikTok ທີ່ຂຶ້ນຕົ້ນດ້ວຍ https://")

    tmp = tempfile.mkdtemp()
    opts = {
        "outtmpl": f"{tmp}/%(id)s.%(ext)s",
        # ຫຼີກລ່ຽງ format "download" ເຊິ່ງເປັນແບບມີລາຍນ້ຳ
        "format": "b[format_id!=download][vcodec^=h264]/b[format_id!=download]",
        "noplaylist": True,
        "quiet": True,
        "max_filesize": 200 * 1024 * 1024,
    }
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        file = next(Path(tmp).glob("*.mp4"))
    except Exception as e:
        app.logger.warning("download failed: %s", e)
        shutil.rmtree(tmp, ignore_errors=True)
        return error("ດາວໂຫຼດບໍ່ໄດ້. ກວດເບິ່ງວ່າວິດີໂອເປັນສາທາລະນະ ແລ້ວລອງໃໝ່.", 502)

    res = send_file(file, as_attachment=True, download_name=f"tiktok-{file.stem}.mp4")
    res.call_on_close(lambda: shutil.rmtree(tmp, ignore_errors=True))
    return res

if __name__ == "__main__":
    app.run(port=5000)
