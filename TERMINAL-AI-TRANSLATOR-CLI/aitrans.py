# -*- coding: utf-8 -*-
"""终端 AI 翻译。兼容服务器上的 Python 3.6。"""
from __future__ import print_function

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

def config_paths():
    """先读系统配置，再读当前用户配置。用户文件里的同名项覆盖系统文件。"""
    home = os.path.expanduser("~/.config/aitrans/aitrans.env")
    return ("/etc/aitrans.env", home)


def load_env_file(path, values):
    if not os.path.isfile(path):
        return
    with open(path, "r", encoding="utf-8") as handle:
        for raw in handle:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[7:].strip()
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key:
                values[key] = value


def load_config():
    """环境变量优先，其次用户配置，再次系统配置。"""
    values = {}
    for path in config_paths():
        load_env_file(path, values)
    for key, value in values.items():
        if key not in os.environ:
            os.environ[key] = value


def settings():
    base = os.environ.get("AITRANS_BASE_URL", "https://api.deepseek.com/v1").strip()
    return {
        "base_url": base.rstrip("/"),
        "api_key": os.environ.get("AITRANS_API_KEY", "").strip(),
        "model": os.environ.get("AITRANS_MODEL", "deepseek-chat").strip(),
    }


def translate(text, target, source):
    cfg = settings()
    if not cfg["api_key"]:
        raise SystemExit(
            "还没有配置 AITRANS_API_KEY。\n"
            "请编辑服务器上的 /etc/aitrans.env，或 ~/.config/aitrans/aitrans.env，填入模型服务商给你的密钥。"
        )

    prompt = (
        "Translate the user's text into {target}. Source language: {source}. "
        "Return only the translation, no quotes or explanation."
    ).format(target=target, source=source)
    payload = {
        "model": cfg["model"],
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": text},
        ],
    }
    req = urllib.request.Request(
        cfg["base_url"] + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + cfg["api_key"],
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        resp = urllib.request.urlopen(req, timeout=60)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        raise SystemExit("翻译接口返回 HTTP {0}: {1}".format(exc.code, detail[:500]))
    except urllib.error.URLError as exc:
        raise SystemExit("连接翻译接口失败: {0}".format(exc.reason))

    try:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, ValueError):
        raise SystemExit("翻译接口返回了无法识别的内容。")


def read_input(args):
    if args.file:
        with open(args.file, "r", encoding="utf-8") as handle:
            return handle.read()
    text = " ".join(args.text).strip()
    if text:
        return text
    if not sys.stdin.isatty():
        piped = sys.stdin.read()
        if piped.strip():
            return piped
    raise SystemExit("请传入要翻译的文本，或用 -f 指定文件。")


def main(argv=None):
    load_config()
    parser = argparse.ArgumentParser(prog="aitrans", description="终端 AI 翻译")
    parser.add_argument("text", nargs="*", help="要翻译的文本")
    parser.add_argument("-t", "--to", default="zh", help="目标语言，默认 zh")
    parser.add_argument("-s", "--source", default="auto", help="源语言，默认 auto")
    parser.add_argument("-f", "--file", help="从 UTF-8 文件读取")
    parser.add_argument("-o", "--output", help="写入文件；默认打印到屏幕")
    args = parser.parse_args(argv)

    result = translate(read_input(args), target=args.to, source=args.source)
    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(result + "\n")
    else:
        sys.stdout.write(result + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
