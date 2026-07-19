#!/usr/bin/env python3
"""线路管理器 v4 (canonical) —— 修掉"困在弱节点"缺陷。
偏好顺序 = CANDS 顺序(jp07 > hk01 > cat02)。目标:始终待在"最靠前的健康节点"上。
① 当前节点连续 DEAD 次失败(完全断)→ 立即切到第一个健康的备用(向下兜底)。
② 落在非首选节点时,密集探测更靠前的节点;它连续 BACK 次确认健康 → 无痛切回(向上归位)。
   —— 换挡走 Clash API、interrupt=false,不掐已建连接,所以无需"等空闲"。
③ 三条全死(疑似机场轮换)→ 触发订阅自愈(带冷却)。
"""
import json, urllib.request, subprocess, time, os

API = os.environ.get("LM_API", "http://127.0.0.1:9092")
_c = os.environ.get("LM_CANDS")
CANDS = [(x.split(":")[0], int(x.split(":")[1])) for x in _c.split(",")] if _c else [("ones-jp07", 7921), ("ones-hk01", 7922), ("ones-cat02", 7923)]
PROBE = "https://cp.cloudflare.com/generate_204"
FAST = int(os.environ.get("LM_FAST", "15"))
DEAD = int(os.environ.get("LM_DEAD", "3"))          # 连续几次失败判"完全断"
BACK = int(os.environ.get("LM_BACK", "2"))          # 更优节点连续几次健康才切回(防抖)
HEARTBEAT = int(os.environ.get("LM_HEARTBEAT", "600"))
LOG = os.environ.get("LM_LOG", "/tmp/linetest/line-manager.log")
PORT_MAIN = int(os.environ.get("LM_MAIN", "7920"))
HEAL_CMD = os.environ.get("LM_HEAL_CMD", "true")  # 由 install.sh 覆盖为"重读节点+重载"
HEAL_COOLDOWN = int(os.environ.get("LM_HEAL_COOLDOWN", "1800"))

ORDER = [t for t, _ in CANDS]
PMAP = {t: p for t, p in CANDS}


def log(m):
    open(LOG, "a").write(f"{time.strftime('%H:%M:%S')} {m}\n")


def probe(port, n=1, to=6):
    ok = 0
    for _ in range(n):
        try:
            r = subprocess.run(["curl", "-s", "-o", "/dev/null", "--max-time", str(to),
                                "--proxy", f"http://127.0.0.1:{port}", "-w", "%{http_code}", PROBE],
                               capture_output=True, text=True, timeout=to + 2)
            if r.stdout.strip() in ("204", "200", "401"):
                ok += 1
        except Exception:
            pass
    return ok


def current():
    try:
        return json.load(urllib.request.urlopen(f"{API}/proxies/line", timeout=5)).get("now")
    except Exception:
        return None


def switch(node, why):
    try:
        urllib.request.urlopen(urllib.request.Request(f"{API}/proxies/line", method="PUT",
                               data=json.dumps({"name": node}).encode()), timeout=5)
        log(f"SWITCH → {node} ({why})")
        return True
    except Exception as e:
        log(f"switch fail: {e}")
        return False


def best_healthy_from(top=0):
    """按偏好顺序从第 top 位起,返回第一个健康节点的 tag(探到即停)。"""
    for i in range(top, len(CANDS)):
        t, pt = CANDS[i]
        if probe(pt, 1) > 0:
            return t
    return None


def main():
    fails = 0          # 当前节点连续失败数
    back_ok = 0        # 更优节点连续健康确认数
    last_heal = 0
    last_beat = time.time()
    log(f"line-manager v4 启动 (FAST={FAST}s DEAD={DEAD} BACK={BACK} MAIN={PORT_MAIN})")
    while True:
        cur = current()
        if cur in PMAP:
            cur_idx = ORDER.index(cur)
            if probe(PMAP[cur], 1) == 0:
                # —— 当前节点失败 ——
                back_ok = 0
                fails += 1
                log(f"当前 {cur} 失败 ({fails}/{DEAD})")
                if fails >= DEAD:
                    alt = best_healthy_from(0)
                    if alt and alt != cur:
                        switch(alt, f"{cur} 完全断→立即切")
                        fails = 0
                    elif not alt:
                        log(f"{cur}死,备用也全不通(疑似机场轮换)")
                        if time.time() - last_heal > HEAL_COOLDOWN:
                            log("→ 触发订阅自愈")
                            try:
                                subprocess.Popen(HEAL_CMD, shell=True)
                            except Exception as e:
                                log(f"自愈触发失败:{e}")
                            last_heal = time.time()
                        fails = DEAD  # 钉在阈值,每轮继续找复活的备用
            else:
                # —— 当前节点健康 ——
                fails = 0
                # ② 归位:若在非首选节点,看更靠前的节点是否已恢复
                if cur_idx > 0:
                    tgt = best_healthy_from(0)  # 最靠前的健康节点
                    if tgt and ORDER.index(tgt) < cur_idx:
                        back_ok += 1
                        if back_ok >= BACK:
                            switch(tgt, f"更优节点 {tgt} 已稳定恢复→归位")
                            back_ok = 0
                    else:
                        back_ok = 0
                else:
                    back_ok = 0
        # 心跳(可视化用,低频)
        if time.time() - last_beat >= HEARTBEAT:
            last_beat = time.time()
            log(f"心跳 当前={cur} 健康快照={{{', '.join(f'{t}:{probe(p,1)}' for t,p in CANDS)}}}")
        time.sleep(FAST)


if __name__ == "__main__":
    main()
