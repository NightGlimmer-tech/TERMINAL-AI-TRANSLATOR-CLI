#!/bin/bash
# 把翻译命令装到当前这台 Linux 服务器上。
set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"

if command -v python3 >/dev/null 2>&1; then
  PY="$(command -v python3)"
elif command -v python >/dev/null 2>&1; then
  PY="$(command -v python)"
else
  echo "需要先安装 Python 3.6 或更高版本。"
  exit 1
fi

if ! "$PY" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 6) else 1)'; then
  echo "需要 Python 3.6 或更高版本。当前是: $("$PY" -V 2>&1)"
  exit 1
fi

if [ "$(id -u)" -eq 0 ]; then
  APP="/usr/local/aitrans"
  BIN="/usr/local/bin"
  ENV_FILE="/etc/aitrans.env"
else
  APP="${HOME}/.local/share/aitrans"
  BIN="${HOME}/.local/bin"
  ENV_FILE="${HOME}/.config/aitrans/aitrans.env"
fi

mkdir -p "$APP" "$BIN" "$(dirname "$ENV_FILE")"
sed -i 's/\r$//' "$ROOT/aitrans.py" "$ROOT/aitrans.env.example"
install -m 644 "$ROOT/aitrans.py" "$APP/aitrans.py"

cat > "$BIN/aitrans" << EOF
#!/bin/bash
export PYTHONIOENCODING=utf-8
exec ${PY} ${APP}/aitrans.py "\$@"
EOF
chmod 755 "$BIN/aitrans"

if [ ! -f "$ENV_FILE" ]; then
  install -m 600 "$ROOT/aitrans.env.example" "$ENV_FILE"
  echo "已生成配置文件: $ENV_FILE"
  echo "请把 AITRANS_API_KEY 改成你的密钥后再翻译。"
else
  echo "已保留原来的配置文件: $ENV_FILE"
fi

"$PY" -m py_compile "$APP/aitrans.py"

echo "安装完成。命令位置: $BIN/aitrans"
if [ "$(id -u)" -ne 0 ]; then
  case ":$PATH:" in
    *":$BIN:"*) ;;
    *)
      echo "请把下面这一行加入 ~/.bashrc ，然后重新登录："
      echo "export PATH=\"$BIN:\$PATH\""
      ;;
  esac
fi
echo "在这台服务器上测试: aitrans \"Good morning\" -t zh"
