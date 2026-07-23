# 图文教程 · 机场节点自动切换

两个版本，按需选：

| | 基础版（一个 .conf） | 进阶版（sing-box，本仓库） |
|---|---|---|
| 安装 | 导入一个文件 | 跑一次 `install.sh` |
| 换线掐不掐连接 | 可能掐 | **不掐** |
| 全死自愈 | 靠 Shadowrocket 更新订阅 | **自动重读节点** |
| 适合 | 图省事 | 要稳、长连接场景 |

---

## 基础版：一份 .conf（Shadowrocket 原生）

Shadowrocket 自带 `fallback`（故障转移）组：用列表里第一条能连的节点，它挂了自动切下一条，它恢复了自动切回，而且不像 `url-test` 那样比速度乱切。

直接下载现成的 [shadowrocket-basic.conf](../shadowrocket-basic.conf)（已含国内直连规则），或自己新建，核心就这几行：

```ini
[Proxy Group]
# 从订阅里按【文字】关键词自动挑节点做故障转移；换地区改 policy-regex-filter
自动切换 = fallback, policy-regex-filter=(?i)日本|Japan|JP, interval=45, timeout=5, url=http://cp.cloudflare.com/generate_204

[Rule]
GEOIP, CN, DIRECT
FINAL, 自动切换
```

**用法**：Shadowrocket → 先加好你自己的机场订阅 → 设置 · 配置 · 从文件/链接添加导入这个 `.conf` → 选中它。三步。

> ⚠️ **换地区的一个大坑**：`policy-regex-filter` 要用**文字**关键词（`日本|Japan`），**别只用国旗 emoji `🇯🇵`**——很多机场的节点名里根本没旗子，只有「日本 01」「Japan-05」这种文字，只填 emoji 会一个都匹配不到、组是空的、直接连不上。想用全部节点就把关键词换成一个点 `.`。

---

## 进阶版：sing-box（换线不掐连接 + 自愈）

### 第 0 步 · 前提

- macOS
- 已装 Shadowrocket，并加好你自己的机场订阅（本工具复用它已解码好的节点，你不用自己解析）

### 第 1 步 · 下载

```bash
git clone https://github.com/Hype-yolo/airport-heal.git
cd airport-heal
```

### 第 2 步 · 安装

```bash
./install.sh
```

会看到：

```
① 检查 sing-box
② 从 Shadowrocket 节点生成配置(地区=日本|Japan|JP 端口=7799)
   池成员探测口: node1:7411,node2:7412,node3:7413,...
③ 装 sing-box 常驻服务
④ 装自动切换守护(坏了自动切/主力恢复自动回/全死重生成配置自愈)
✅ 装好了。本地代理: 127.0.0.1:7799
```

想要别的地区/端口：`./install.sh "香港|HK" 7788`

### 第 3 步 · 让程序用它

把要防挂的程序代理指向 `127.0.0.1:7799`，或：

```bash
export HTTPS_PROXY=http://127.0.0.1:7799
```

### 看它在干活

它坏了自动切的实时日志长这样：

```
当前 node1 失败 (1/3)
当前 node1 失败 (2/3)
当前 node1 失败 (3/3)
SWITCH → node2 (node1 完全断→立即切)
```

主力恢复后会自动切回：

```
SWITCH → node1 (更优节点 node1 已稳定恢复→归位)
```

### 卸载

```bash
./uninstall.sh
```

一条不留。

---

## 挑节点的一个提醒

自动切换只有在**节点是真独立**时才有意义。同一家机场列出来的一堆「节点」，很多是同一台机器的不同端口，那台一挂全挂。想要真冗余，挑不同机场、不同物理入口的节点。
