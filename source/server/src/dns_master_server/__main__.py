import os
import sys

import httpx

WELCOME_BANNER = r"""
 _____                                                     _____ 
( ___ )                                                   ( ___ )
 |   |~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|   | 
 |   |                                                     |   | 
 |   |   ____  _   _ ____  __  __           _              |   | 
 |   |  |  _ \| \ | / ___||  \/  | __ _ ___| |_ ___ _ __   |   | 
 |   |  | | | |  \| \___ \| |\/| |/ _` / __| __/ _ \ '__|  |   | 
 |   |  | |_| | |\  |___) | |  | | (_| \__ \ ||  __/ |     |   | 
 |   |  |____/|_| \_|____/|_|  |_|\__,_|___/\__\___|_|     |   | 
 |   |                                                     |   | 
 |___|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|___| 
(_____)                                                   (_____)
"""

SERVER = os.environ.get("SERVER", "")
SECRET = "y0u-4r3-7h3-dn5-m4573r-wh!ch-!5-0nly-0n3-573p-70-5ucc355"
FLAG = os.environ.get("FLAG", "flag{INVALID_FLAG_CONTACT_ADMIN}")

# 平台侧 API 的常见坑：SERVER 漏写 scheme，或者写成 https:// 但实际只提供明文 HTTP，
# 后者会让 TLS 握手被对端直接关闭（EOF occurred in violation of protocol）。
TIMEOUT = 5.0


def _candidates(server: str) -> list[str]:
    base = server.strip().rstrip("/")
    if "://" not in base:
        return [f"http://{base}", f"https://{base}"]
    if base.startswith("https://"):
        return [base, f"http://{base[len('https://'):]}"]
    return [base]


def validate_code(code: str) -> bool:
    """向平台查询身份码，成功返回 True。失败时打印原因而不是抛栈。"""
    try:
        code_int = int(code, 16)
    except ValueError:
        print("[!] Malformed code. It should be a hex string, e.g. 1a2b3c4d.")
        return False

    last_error = None
    for base in _candidates(SERVER):
        url = f"{base}/api/account/query"
        try:
            # trust_env=False：容器里若注入了 HTTP(S)_PROXY，httpx 默认会走代理，
            # 这里直连平台 API，避免被无关的代理配置干扰。
            resp = httpx.get(
                url,
                params={"code": code_int},
                timeout=TIMEOUT,
                trust_env=False,
                follow_redirects=True,
            )
        except httpx.HTTPError as exc:
            last_error = exc
            continue

        if resp.status_code == 200:
            return True
        print(f"[!] Invalid code. Please check your code and try again. (HTTP {resp.status_code})")
        return False

    print(f"[!] Cannot reach the platform API at {SERVER}: {last_error}")
    return False


def main() -> None:
    print(WELCOME_BANNER)
    print("Welcome to be here! There's only one step to your success.")

    if SERVER:
        print("But first, you need to give me you identity code.")
        print("You can find it on the platform. Simply click on your avatar in the top right corner")
        print("And click [Identity Code] to get one.")
        try:
            code = input("ENTER YOUR CODE HERE: ").strip()
        except EOFError:
            return
        if not code:
            print("[!] Empty code.")
            sys.exit(1)
        if not validate_code(code):
            sys.exit(1)
        print("[✓] Your code has been validated.")

    print("Tell me my secret and I will give you the flag.")
    try:
        secret = input("ENTER YOUR SECRET HERE: ").strip()
    except EOFError:
        return
    if secret == SECRET:
        print(f"[✓] Congratulations! Here is your flag: {FLAG}")
    else:
        print("[!] Wrong secret. The answer is out there, keep digging.")


if __name__ == "__main__":
    main()
