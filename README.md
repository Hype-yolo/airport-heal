<p align="center">
  <img src="docs/architecture.png" width="840">
</p>

<h1 align="center">机场自愈 · Airport Heal</h1>

<p align="center">
机场节点总挂？这套东西让你的节点<b>自动故障转移</b>：固定用最优的一条，它挂了秒切备用，它恢复了自动切回，换线不掐正在传的连接。
</p>

<p align="center">
  <img src="https://img.shields.io/badge/platform-macOS-000000">
  <img src="https://img.shields.io/badge/engine-sing--box-c62828">
  <img src="https://img.shields.io/badge/deps-Shadowrocket-333333">
  <img src="https://img.shields.io/badge/license-MIT-3aa757">
</p>

---

## 它解决什么

机场（代理服务）的节点会偶发挂。你手动一个个试、一个个换，试到能用的那条，已经过去几分钟。这套东西在本地后台帮你自动干这件事。

## 特性

- **秒级故障转移** —— 当前节点连续几次探不通，自动切到健康的备用（约 10–30 秒）。
- **主力自动归位** —— 挂掉的主力恢复后自动切回，平时固定一条、不乱动。
- **换线不断连接** —— 切换走接口指令、进程不重启，正在下载 / 上传的一秒不停。
- **全死自愈** —— 所有节点被机场整批换掉时，自动重读你的节点、重建配置。
- **零密钥分发** —— 复用你 Shadowrocket 里已有的节点（Shadowsocks / AnyTLS / Trojan / VMess / SOCKS5），仓库不含任何节点和密码，分发安全。

## 安装

前提：macOS，已装 Shadowrocket 并加好你自己的机场订阅。

```bash
git clone https://github.com/Hype-yolo/airport-heal.git
cd airport-heal
./install.sh                 # 默认日本，本地端口 7799
# 换地区 / 端口：  ./install.sh "香港|HK" 7788
```

装完本地代理在 `127.0.0.1:7799`。把要防挂的程序指向它，或：

```bash
export HTTPS_PROXY=http://127.0.0.1:7799
```

## 卸载

```bash
./uninstall.sh
```

## 它怎么工作

1. `gen-config.py` 读你 Shadowrocket 已解码的节点，按地区筛出来，生成一份 sing-box 配置（一个 selector 组 + 每条节点一个探测口）。
2. `line-manager.py` 后台常驻，每几秒探一次当前节点。连续几次探不通 → 通过 sing-box 的本地接口把出口切到健康的备用；主力恢复 → 切回。切换不重启进程，所以不掐正在传的连接。
3. 三条全挂 → 触发 `install` 里配好的自愈命令，重读节点、重建配置。

## 调参

守护参数在 `~/Library/LaunchAgents/com.airport-heal.manager.plist`：

| 变量 | 默认 | 作用 |
|------|------|------|
| `LM_FAST` | 5 | 每几秒探一次当前节点 |
| `LM_DEAD` | 3 | 连续几次失败判「完全断」→ 决定切换快慢 |
| `LM_BACK` | 2 | 更优节点连续几次健康才切回（防抖） |

改完 `launchctl unload/load` 那个 plist 生效。

## 只想图省事？一份 .conf 也行

不需要「换线不断连接」这种保证的话，Shadowrocket 自带的 `fallback` 组也能做基础的自动故障转移，一个文件导入即可，见 [docs/tutorial.md](docs/tutorial.md) 里的对比与配置。

## 诚实边界

- 节点在你传输**正中间**猝死的那一个请求还是会断，但秒级切下一条、不再卡几分钟。
- 挑节点尽量跨不同机场 / 不同入口，冗余才是真的（同一台机器的不同端口一荣俱荣一损俱损）。
- 目前只在 macOS + Shadowrocket 上跑。

## 关于作者

我 16 岁，不会写代码。这套东西是我指挥 AI 一句句做出来的。你也可以。

## License

[MIT](LICENSE)
