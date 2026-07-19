#!/bin/zsh
# 机场自愈套件 · 一键安装(macOS + 已装 Shadowrocket 并加好订阅)
# 用法: ./install.sh [地区正则] [本地端口]
#   ./install.sh              # 默认 日本, 端口7799
#   ./install.sh "香港|HK" 7788
set -e
REGION="${1:-日本|Japan|JP|🇯🇵}"
PORT="${2:-7799}"
DIR="$HOME/.config/airport-heal"
UID_=$(id -u)
echo "① 检查 sing-box"
command -v /opt/homebrew/bin/sing-box >/dev/null || brew install sing-box
echo "② 从 Shadowrocket 节点生成配置(地区=$REGION 端口=$PORT)"
mkdir -p "$DIR"
cp "$(dirname "$0")/gen-config.py" "$DIR/gen-config.py"
cp "$(dirname "$0")/line-manager.py" "$DIR/line-manager.py"
CANDS=$(python3 "$DIR/gen-config.py" "$REGION" "$PORT" | grep '^LM_CANDS=' | cut -d= -f2-)
APIPORT=$((PORT+1992))
echo "   池成员探测口: $CANDS"
echo "③ 装 sing-box 常驻服务"
cat > "$HOME/Library/LaunchAgents/com.airport-heal.singbox.plist" <<PL
<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>com.airport-heal.singbox</string>
<key>ProgramArguments</key><array><string>/opt/homebrew/bin/sing-box</string><string>run</string><string>-c</string><string>$DIR/config.json</string></array>
<key>RunAtLoad</key><true/><key>KeepAlive</key><true/><key>ProcessType</key><string>Background</string>
</dict></plist>
PL
launchctl unload "$HOME/Library/LaunchAgents/com.airport-heal.singbox.plist" 2>/dev/null || true
launchctl load "$HOME/Library/LaunchAgents/com.airport-heal.singbox.plist"; sleep 4
echo "④ 装自动切换守护(坏了自动切/主力恢复自动回/全死重生成配置自愈)"
cat > "$HOME/Library/LaunchAgents/com.airport-heal.manager.plist" <<PL
<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>com.airport-heal.manager</string>
<key>ProgramArguments</key><array><string>/usr/bin/python3</string><string>$DIR/line-manager.py</string></array>
<key>EnvironmentVariables</key><dict>
<key>LM_API</key><string>http://127.0.0.1:$APIPORT</string>
<key>LM_MAIN</key><string>$PORT</string>
<key>LM_CANDS</key><string>$CANDS</string>
<key>LM_FAST</key><string>5</string><key>LM_DEAD</key><string>3</string><key>LM_BACK</key><string>2</string>
<key>LM_LOG</key><string>$DIR/manager.log</string>
<key>LM_HEAL_CMD</key><string>/usr/bin/python3 $DIR/gen-config.py "$REGION" $PORT && launchctl kickstart -k gui/$UID_/com.airport-heal.singbox</string>
</dict>
<key>RunAtLoad</key><true/><key>KeepAlive</key><true/><key>ProcessType</key><string>Background</string>
</dict></plist>
PL
launchctl unload "$HOME/Library/LaunchAgents/com.airport-heal.manager.plist" 2>/dev/null || true
launchctl load "$HOME/Library/LaunchAgents/com.airport-heal.manager.plist"; sleep 3
echo "✅ 装好了。本地代理: 127.0.0.1:$PORT"
echo "   把要防挂的程序指向这个代理(或设 HTTPS_PROXY=http://127.0.0.1:$PORT)即可。"
echo "   出口验证: $(curl -s --max-time 10 --proxy http://127.0.0.1:$PORT https://ipinfo.io/ip 2>/dev/null || echo 待节点就绪)"
