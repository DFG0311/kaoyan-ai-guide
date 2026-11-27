#!/bin/bash
cd "$(dirname "$0")"
PORT=8788
IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || echo "127.0.0.1")
echo "=================================================="
echo "六校 AI 考研全景对比与真题共享服务已启动！"
echo "本机访问地址：http://127.0.0.1:${PORT}/index.html"
echo "局域网共享地址（同一Wi-Fi手机/平板/研友可访问）："
echo "http://${IP}:${PORT}/index.html"
echo "按 Ctrl+C 可随时停止服务"
echo "=================================================="
(sleep 1 && open "http://127.0.0.1:${PORT}/index.html") &
python3 -m http.server ${PORT} --bind 0.0.0.0
