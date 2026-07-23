#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 生成机场自愈图文教程的示意图（泛化界面·假节点·零隐私）。SVG → PNG。
import os, subprocess

OUT = os.path.join(os.path.dirname(__file__), "screens")
os.makedirs(OUT, exist_ok=True)

W, H = 480, 940
# 配色（Shadowrocket 暗色调）
BG="#0b0b0e"; SCREEN="#000000"; CARD="#1c1c1e"; CARD2="#2c2c2e"; LINE="#2f2f33"
INK="#ffffff"; DIM="#8e8e93"; AMBER="#ff9f0a"; GREEN="#30d158"; RED="#ff453a"; BLUE="#0a84ff"
FONT="PingFang SC, -apple-system, 'Helvetica Neue', sans-serif"
MONO="'SF Mono', ui-monospace, Menlo, monospace"

def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def phone(inner, caption):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="{FONT}">
<rect width="{W}" height="{H}" fill="{BG}"/>
<!-- 手机边框 -->
<rect x="14" y="14" width="{W-28}" height="{H-96}" rx="42" fill="#050506" stroke="#1a1a1e" stroke-width="2"/>
<rect x="24" y="24" width="{W-48}" height="{H-116}" rx="34" fill="{SCREEN}"/>
<!-- 状态栏 -->
<text x="52" y="62" fill="{INK}" font-size="15" font-weight="600">9:41</text>
<g fill="{INK}"><rect x="{W-92}" y="50" width="4" height="12" rx="1"/><rect x="{W-85}" y="46" width="4" height="16" rx="1"/><rect x="{W-78}" y="42" width="4" height="20" rx="1"/>
<rect x="{W-64}" y="46" width="18" height="12" rx="3" fill="none" stroke="{INK}" stroke-width="1.5"/><rect x="{W-61}" y="49" width="11" height="6" rx="1.5"/></g>
{inner}
<!-- 说明条 -->
<rect x="0" y="{H-70}" width="{W}" height="70" fill="{BG}"/>
<text x="{W//2}" y="{H-30}" fill="{INK}" font-size="21" font-weight="600" text-anchor="middle">{esc(caption)}</text>
</svg>'''

def node_row(y, name, proto, latency, lat_color, active=False):
    dot = f'<circle cx="58" cy="{y+26}" r="7" fill="{RED if "香港" in name else GREEN if "日本" in name else BLUE}"/>'
    check = f'<circle cx="{W-70}" cy="{y+26}" r="11" fill="{AMBER}"/><path d="M{W-76} {y+26} l4 4 l7 -8" stroke="#000" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' if active else ''
    return f'''<rect x="40" y="{y}" width="{W-80}" height="52" rx="0" fill="{'#26260f' if active else 'none'}"/>
{dot}
<text x="80" y="{y+24}" fill="{INK}" font-size="18" font-weight="500">{esc(name)}</text>
<text x="80" y="{y+43}" fill="{DIM}" font-size="12.5" font-family="{MONO}">{proto}</text>
<text x="{W-90}" y="{y+31}" fill="{lat_color}" font-size="13.5" font-family="{MONO}" text-anchor="end">{latency}</text>
{check}
<line x1="40" y1="{y+52}" x2="{W-40}" y2="{y+52}" stroke="{LINE}" stroke-width="1"/>'''

def tap_badge(x, y, text="点这里"):
    w = 30 + len(text)*20
    return f'''<g><rect x="{x}" y="{y}" width="{w}" height="40" rx="20" fill="{AMBER}"/>
<text x="{x+w//2}" y="{y+27}" fill="#000" font-size="18" font-weight="700" text-anchor="middle">{esc(text)}</text></g>'''

def highlight(x,y,w,h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="none" stroke="{AMBER}" stroke-width="3"/>'

# ─── 图1：首页 · 你的节点 ───
inner1 = f'''<text x="{W//2}" y="112" fill="{INK}" font-size="19" font-weight="700" text-anchor="middle">Shadowrocket</text>
<text x="52" y="168" fill="{DIM}" font-size="14" font-weight="600">我的机场（你自己的订阅）</text>
{node_row(186,"香港 01","SHADOWSOCKS","32ms",GREEN)}
{node_row(238,"香港 02","SHADOWSOCKS","45ms",GREEN)}
{node_row(290,"日本 01","SHADOWSOCKS","58ms",GREEN)}
{node_row(342,"日本 02","SHADOWSOCKS","超时",RED)}
{node_row(394,"新加坡 01","SHADOWSOCKS","71ms",GREEN)}
{node_row(446,"美国 01","SHADOWSOCKS","153ms",DIM)}
<rect x="40" y="540" width="{W-80}" height="70" rx="14" fill="{CARD}"/>
<text x="{W//2}" y="570" fill="{DIM}" font-size="14" text-anchor="middle">这份配置不含任何节点</text>
<text x="{W//2}" y="594" fill="{DIM}" font-size="14" text-anchor="middle">靠你自己订阅里的这些节点做自动切换</text>'''
svg1 = phone(inner1, "① 先加好你的机场订阅")

# ─── 图2：导入配置 ───
inner2 = f'''<text x="52" y="112" fill="{BLUE}" font-size="17">〈 设置</text>
<text x="{W//2}" y="112" fill="{INK}" font-size="19" font-weight="700" text-anchor="middle">配置</text>
{tap_badge(W-150,92,"右上 +")}
<rect x="40" y="150" width="{W-80}" height="58" rx="14" fill="{CARD}"/>
<text x="64" y="185" fill="{INK}" font-size="17">从文件/链接添加</text>
{highlight(40,150,W-80,58)}
{tap_badge(W-190,240,"选这个")}
<rect x="40" y="320" width="{W-80}" height="150" rx="14" fill="{CARD}"/>
<text x="64" y="356" fill="{DIM}" font-size="14">从相册二维码添加</text>
<line x1="40" y1="378" x2="{W-40}" y2="378" stroke="{LINE}"/>
<text x="64" y="410" fill="{DIM}" font-size="14">手动输入</text>
<line x1="40" y1="432" x2="{W-40}" y2="432" stroke="{LINE}"/>
<text x="64" y="464" fill="{DIM}" font-size="14">扫描二维码</text>'''
svg2 = phone(inner2, "② 从文件/链接 导入配置")

# ─── 图3：选中配置 ───
inner3 = f'''<text x="{W//2}" y="112" fill="{INK}" font-size="19" font-weight="700" text-anchor="middle">配置</text>
<text x="52" y="168" fill="{DIM}" font-size="14" font-weight="600">已添加的配置</text>
<rect x="40" y="188" width="{W-80}" height="66" rx="14" fill="{CARD2}"/>
<circle cx="70" cy="221" r="13" fill="{GREEN}"/><path d="M63 221 l5 5 l9 -10" stroke="#000" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<text x="98" y="217" fill="{INK}" font-size="17" font-weight="500">机场节点自动切换.conf</text>
<text x="98" y="238" fill="{DIM}" font-size="13">已选中</text>
{highlight(40,188,W-80,66)}
{tap_badge(W-200,270,"点它·打勾")}
<rect x="40" y="330" width="{W-80}" height="60" rx="14" fill="{CARD}"/>
<text x="64" y="366" fill="{DIM}" font-size="16">你别的配置…</text>'''
svg3 = phone(inner3, "③ 点一下把它选中")

# ─── 图4：全局路由=配置 ───
inner4 = f'''<text x="{W//2}" y="112" fill="{INK}" font-size="19" font-weight="700" text-anchor="middle">Shadowrocket</text>
<rect x="40" y="150" width="{W-80}" height="76" rx="16" fill="{CARD}"/>
<text x="64" y="196" fill="{INK}" font-size="18" font-weight="600">未连接</text>
<rect x="{W-118}" y="168" width="62" height="38" rx="19" fill="{GREEN}"/><circle cx="{W-75}" cy="187" r="15" fill="#fff"/>
{tap_badge(W-150,232,"开关打开")}
<text x="52" y="316" fill="{DIM}" font-size="14" font-weight="600">全局路由</text>
<rect x="40" y="336" width="{W-80}" height="56" rx="14" fill="{CARD}"/>
<rect x="46" y="342" width="{(W-92)//3}" height="44" rx="11" fill="{CARD2}"/>
<text x="{46+(W-92)//6}" y="370" fill="{DIM}" font-size="16" text-anchor="middle">直连</text>
<rect x="{46+(W-92)//3}" y="342" width="{(W-92)//3}" height="44" rx="11" fill="{AMBER}"/>
<text x="{46+(W-92)//2}" y="370" fill="#000" font-size="16" font-weight="700" text-anchor="middle">配置</text>
<text x="{46+5*(W-92)//6}" y="370" fill="{DIM}" font-size="16" text-anchor="middle">全局</text>
{tap_badge(W//2-45,410,"选『配置』")}'''
svg4 = phone(inner4, "④ 开关打开,路由选『配置』")

# ─── 图5：自愈演示 ───
inner5 = f'''<text x="52" y="112" fill="{BLUE}" font-size="17">〈</text>
<text x="{W//2}" y="112" fill="{INK}" font-size="19" font-weight="700" text-anchor="middle">自动切换</text>
<text x="52" y="164" fill="{DIM}" font-size="13.5">故障转移组 · 自动挑第一条能连的</text>
<!-- 挂掉的 -->
<rect x="40" y="188" width="{W-80}" height="58" rx="12" fill="{CARD}" opacity="0.6"/>
<circle cx="66" cy="217" r="12" fill="{RED}"/><path d="M60 211 l12 12 M72 211 l-12 12" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>
<text x="94" y="214" fill="{DIM}" font-size="17" text-decoration="line-through">日本 02</text>
<text x="94" y="235" fill="{RED}" font-size="12.5" font-family="{MONO}">连不上 · 已跳过</text>
<!-- 箭头 -->
<path d="M{W//2} 254 l0 26" stroke="{AMBER}" stroke-width="3" fill="none" marker-end="url(#a)"/>
<defs><marker id="a" markerWidth="10" markerHeight="10" refX="5" refY="5" orient="auto"><path d="M1 1 l6 4 l-6 4" fill="{AMBER}"/></marker></defs>
<text x="{W//2+18}" y="274" fill="{AMBER}" font-size="14" font-weight="600">自动切</text>
<!-- 现在用的 -->
<rect x="40" y="296" width="{W-80}" height="66" rx="14" fill="{CARD2}"/>{highlight(40,296,W-80,66)}
<circle cx="68" cy="329" r="13" fill="{GREEN}"/><path d="M61 329 l5 5 l9 -10" stroke="#000" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<text x="98" y="325" fill="{INK}" font-size="18" font-weight="600">日本 03</text>
<text x="98" y="346" fill="{GREEN}" font-size="12.5" font-family="{MONO}">正在用 · 58ms</text>
<text x="{W-80}" y="335" fill="{GREEN}" font-size="13" font-family="{MONO}" text-anchor="end">✓</text>
<rect x="40" y="410" width="{W-80}" height="120" rx="16" fill="{CARD}"/>
<text x="{W//2}" y="452" fill="{INK}" font-size="16" font-weight="600" text-anchor="middle">节点挂了 → 自动切下一条</text>
<text x="{W//2}" y="482" fill="{DIM}" font-size="14.5" text-anchor="middle">它恢复了 → 自动切回来</text>
<text x="{W//2}" y="508" fill="{AMBER}" font-size="15" font-weight="600" text-anchor="middle">你不用管</text>'''
svg5 = phone(inner5, "⑤ 挂了自动切,你不用管")

for name, svg in [("01-nodes",svg1),("02-import",svg2),("03-select",svg3),("04-mode",svg4),("05-heal",svg5)]:
    sp=os.path.join(OUT,name+".svg"); pp=os.path.join(OUT,name+".png")
    open(sp,"w",encoding="utf-8").write(svg)
    subprocess.run(["rsvg-convert","-w","480","-o",pp,sp],check=True)
    print("rendered",name+".png")
print("done →",OUT)
