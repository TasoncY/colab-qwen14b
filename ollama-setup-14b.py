# Colab 一键重建脚本：装 Ollama + 拉 qwen2.5:14b + 测一遍
# 用法：在 Colab 会话里执行这个文件：colab exec -s <会话名> -f ollama-setup-14b.py --timeout 0
# 注意：Colab 会话是临时的，断开后 Ollama 和模型都会消失，重开会话后重新跑一遍这个脚本即可。
import subprocess, time, re

MODEL = "qwen2.5:14b"


def sh(cmd, timeout=300):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)


# 1. 装 zstd + Ollama（没有就装）
if sh("which ollama").returncode != 0:
    print("== install zstd + ollama ==", flush=True)
    print(sh("apt-get update -qq 2>&1 | tail -1; apt-get install -y -qq zstd 2>&1 | tail -1").stdout[-300:], flush=True)
    print(sh("curl -fsSL https://ollama.com/install.sh -o /tmp/ollama-install.sh && sh /tmp/ollama-install.sh 2>&1 | tail -3").stdout[-500:], flush=True)
print("ollama:", sh("ollama --version 2>&1").stdout.strip(), flush=True)

# 2. 启动服务
r = sh("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:11434/api/version --max-time 5")
if r.stdout.strip() != "200":
    log = open("/tmp/ollama.log", "w")
    subprocess.Popen(["ollama", "serve"], stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(20):
        time.sleep(2)
        r = sh("curl -s http://127.0.0.1:11434/api/version --max-time 5")
        if r.returncode == 0 and "version" in r.stdout:
            print("server up:", r.stdout.strip(), flush=True)
            break
print("gpu:", sh("nvidia-smi --query-gpu=name,memory.free --format=csv,noheader").stdout.strip(), flush=True)

# 3. 拉模型
print("== pull", MODEL, "==", flush=True)
p = subprocess.Popen(["ollama", "pull", MODEL], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
printed = {}
for raw in p.stdout:
    line = raw.strip()
    if not line:
        continue
    low = line.lower()
    if any(k in low for k in ("success", "error", "pulling manifest", "verifying", "writing manifest")):
        print(line[-200:], flush=True)
        continue
    m = re.search(r"(\d+)%", line)
    if m:
        pct = int(m.group(1))
        key = line[:40]
        if pct - printed.get(key, -100) >= 25 or pct == 100:
            printed[key] = pct
            print(line[-200:], flush=True)
p.wait()
print("PULL_RC:", p.returncode, flush=True)

# 4. 测一遍
if p.returncode == 0:
    t = subprocess.run(["ollama", "run", MODEL, "用一句话介绍你自己"], capture_output=True, text=True, timeout=600)
    print("TEST_RC:", t.returncode, flush=True)
    print("ANSWER:", t.stdout.strip()[-500:], flush=True)
    print(subprocess.run(["ollama", "list"], capture_output=True, text=True).stdout, flush=True)
