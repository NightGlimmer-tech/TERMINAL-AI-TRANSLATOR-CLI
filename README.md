# 终端AI翻译CLI(终端翻译工具)

在黑色窗口里输入一句话，由你自己的 Linux 服务器调用 AI 翻译，译文显示在下一行。

如图所示：  

<img width="1435" height="826" alt="1111" src="https://github.com/user-attachments/assets/4f53c34c-9c2c-4879-bffe-4a48426be9c8" />

  
注意每个人使用自己的服务器和自己的密钥。下载这份文件后，填两处配置就能用：

1. 服务器上的 `AITRANS_API_KEY`：模型服务商给你的密钥。
2. 如果你在 Windows 上输入命令：再填你的服务器地址、登录用户和端口。

填过密钥或服务器地址的文件不要上传回 GitHub。

## 装到你的服务器

服务器需要 Python 3.6 或更高版本。把本文件夹上传到服务器，例如 `/root/aitrans`，然后执行：

```bash
cd /root/aitrans
bash install.sh
```

用 root 安装时，配置文件是 `/etc/aitrans.env`。用普通用户安装时，配置文件是 `~/.config/aitrans/aitrans.env`。

打开那个文件，把密钥贴到第一项：

```text
AITRANS_API_KEY=这里贴密钥
AITRANS_BASE_URL=https://api.deepseek.com/v1
AITRANS_MODEL=deepseek-chat
```

密钥多半以 `sk-` 开头，在 DeepSeek、OpenAI 或其他模型服务商的后台创建。它像一张会员卡：证明这次是你在用，费用记在你的账上。

密钥如果是 DeepSeek 发的，后两行不用改。如果是别的服务商发的，后两行改成那一家提供的地址和模型名。三行必须来自同一家。

保存后，在服务器上试一句：

```bash
aitrans "Good morning" -t zh
```

看到中文译文就说明服务器已经可用。

## 在 Windows 上调用你的服务器

先确认这台电脑能登录你的服务器。在 CMD 里执行（把地址和用户换成你的）：

```bat
ssh root@你的服务器地址
```

能出现 Linux 提示符就可以。然后在本文件夹里：

1. 把 `server.example.cmd` 复制成 `server.cmd`。
2. 打开 `server.cmd`，填上你的信息：

```bat
set "AITRANS_HOST=你的服务器地址"
set "AITRANS_USER=root"
set "AITRANS_PORT=22"
```

`server.cmd` 只留在你自己的电脑上。

新开一个 CMD，进入本文件夹，执行：

```bat
aitrans "Good morning" -t zh
aitrans "你好" -t en
```

句子外面的英文引号留着。`-t` 是要译成的语言：`zh` 中文，`en` 英文，`ja` 日文。不写 `-t` 时默认译成中文。

知道原文语言时用 `-s`：

```bat
aitrans "请把会议改到周五" -t ja -s zh
```

## 翻译服务器上的文件

`-f` 和 `-o` 的路径在服务器上，不是你电脑上的 `D:\`。

```bash
aitrans -f /root/readme.md -t en -o /root/readme.en.md
```

## 窗口里出现这些字时

| 窗口里的字 | 可以怎么做 |
|---|---|
| 还没有配置 AITRANS_API_KEY | 密钥还没填，改服务器上的配置文件后再试 |
| 连接翻译接口失败 | 服务器暂时连不上翻译服务，过一会儿再试 |
| 请传入要翻译的文本 | 命令后面加上要翻译的句子，句子放在英文引号里 |
| Set AITRANS_HOST in server.cmd | `server.cmd` 里的服务器地址还是空的 |
| Copy server.example.cmd to server.cmd | 还没有自己的 `server.cmd` |
