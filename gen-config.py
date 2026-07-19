#!/usr/bin/env python3
"""从 Shadowrocket 已导入的节点,按地区生成 sing-box 自动切换配置。
复用小火箭已解码好的节点(任何协议),按地区正则筛,产出 selector + 探测口 + Clash API。
用法: python3 gen-config.py "日本|Japan|JP" 7899
"""
import plistlib, json, os, sys, re

SR = os.path.expanduser("~/Library/Group Containers/group.com.liguangming.Shadowrocket/ServerManager")
REGION = sys.argv[1] if len(sys.argv) > 1 else "日本|Japan|JP|🇯🇵"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 7899
API_PORT = PORT + 1992           # 9891 for 7899
PROBE_BASE = PORT - 388          # 7511.. 探测口基址
OUT = os.path.expanduser("~/.config/airport-heal/config.json")

with open(SR, "rb") as f:
    objs = plistlib.load(f)["$objects"]
def rv(v): return objs[v.data] if isinstance(v, plistlib.UID) else v

# Shadowrocket 类型 → sing-box outbound
def to_outbound(tag, n):
    t = n.get("type"); host = n.get("host"); port = int(n.get("port") or 0)
    base = {"tag": tag, "server": host, "server_port": port, "connect_timeout": "4s"}
    if t == "Shadowsocks":
        return {**base, "type": "shadowsocks", "method": n.get("method"), "password": str(n.get("password"))}
    if t == "AnyTLS":
        return {**base, "type": "anytls", "password": str(n.get("password")),
                "tls": {"enabled": True, "server_name": n.get("peer") or host, "insecure": bool(n.get("allowInsecure"))}}
    if t == "Trojan":
        return {**base, "type": "trojan", "password": str(n.get("password")),
                "tls": {"enabled": True, "server_name": n.get("peer") or host, "insecure": bool(n.get("allowInsecure"))}}
    if t in ("VMess",):
        return {**base, "type": "vmess", "uuid": str(n.get("password") or n.get("uuid")), "security": "auto"}
    if t == "Socks5":
        return {**base, "type": "socks", "version": "5", "username": str(n.get("user","")), "password": str(n.get("password",""))}
    return None  # 未支持协议

rgx = re.compile(REGION, re.I)
nodes = []
for o in objs:
    if isinstance(o, dict) and "title" in o:
        title = str(rv(o.get("title")))
        typ = rv(o.get("type"))
        if typ in ("Subscribe",) or typ is None: continue
        if rgx.search(title):
            n = {k: rv(v) for k, v in o.items() if isinstance(k, str)}
            nodes.append((title, n))

# 去重(同host:port算一条),最多取8条做池子
seen = set(); picked = []
for title, n in nodes:
    key = (n.get("host"), n.get("port"))
    if key in seen: continue
    seen.add(key); picked.append((title, n))
    if len(picked) >= 8: break

inbounds = [{"type": "mixed", "tag": "in-main", "listen": "127.0.0.1", "listen_port": PORT}]
outbounds = []
members = []
skipped = []
for i, (title, n) in enumerate(picked):
    tag = f"node{i}"
    ob = to_outbound(tag, n)
    if not ob:
        skipped.append(f"{title}({n.get('type')})"); continue
    ob["bind_interface"] = "en0"; ob["domain_resolver"] = "ali"
    outbounds.append(ob)
    inbounds.append({"type": "mixed", "tag": f"probe-{tag}", "listen": "127.0.0.1", "listen_port": PROBE_BASE + i})
    members.append(tag)

outbounds.append({"type": "selector", "tag": "line", "outbounds": members,
                  "default": members[0] if members else None, "interrupt_exist_connections": False})
rules = [{"inbound": ["in-main"], "outbound": "line"}]
for i, tag in enumerate(members):
    rules.append({"inbound": [f"probe-node{i}"], "outbound": tag})

cfg = {"log": {"level": "warn", "output": os.path.expanduser("~/.config/airport-heal/sing-box.log"), "timestamp": True},
       "dns": {"servers": [{"type": "udp", "tag": "ali", "server": "223.5.5.5", "bind_interface": "en0"}], "final": "ali", "strategy": "ipv4_only"},
       "inbounds": inbounds, "outbounds": outbounds,
       "route": {"rules": rules, "final": "line", "default_domain_resolver": "ali"},
       "experimental": {"clash_api": {"external_controller": f"127.0.0.1:{API_PORT}"}}}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f: json.dump(cfg, f, ensure_ascii=False, indent=2)
os.chmod(OUT, 0o600)
# 输出探测口映射(给守护用)
cands = ",".join(f"{t}:{PROBE_BASE+i}" for i,t in enumerate(members))
print(f"OK region='{REGION}' 选中{len(members)}条 池成员={members}")
print(f"跳过(未支持协议): {skipped or '无'}")
print(f"主口={PORT} API口={API_PORT} 探测口基址={PROBE_BASE}")
print(f"LM_CANDS={cands}")
