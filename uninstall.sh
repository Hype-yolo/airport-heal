#!/bin/zsh
for L in com.airport-heal.singbox com.airport-heal.manager; do
  launchctl unload "$HOME/Library/LaunchAgents/$L.plist" 2>/dev/null
  rm -f "$HOME/Library/LaunchAgents/$L.plist"
done
rm -rf "$HOME/.config/airport-heal"
echo "✅ 已卸载干净。"
