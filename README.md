# DJI Mic → OpenCode 语音输入桥接

一键按下 DJI Mic 发射器按钮，唤醒 OpenCode、启动闪电说录音（闪电说的快捷键绑定了 mac的右option）、停止后自动发送转录文字。

## 硬件需求

- DJI Mic 发射器 + 接收器
- 接收器通过 USB-C 连接 Mac
- macOS 12+

## 软件依赖

- Python 3.9+
- [闪电说](https://shandianshuo.cn) v0.6.7+
- [OpenCode](https://opencode.ai)

## 安装

```bash
git clone https://github.com/YOUR_USER/dji-mic-bridge.git ~/dji_mic_bridge
cd ~/dji_mic_bridge
pip3 install -r requirements.txt
```

## 系统权限

**系统设置 > 隐私与安全性 > 辅助功能**，确保 Terminal 在列表中且已勾选。

## 使用

双击 `启动.command`，输入开机密码。终端显示 "Ready" 后：

| 操作 | 效果 |
|------|------|
| 按 DJI Mic 按钮 | 唤醒 OpenCode + 开始闪电说录音 |
| 再按一次 | 停止录音 → 1.5 秒后自动发送 |

`Ctrl+C` 停止 daemon。

## CLI 命令

```bash
python3 cli.py start     # 启动 daemon（同双击脚本）
python3 cli.py stop      # 停止 daemon
python3 cli.py status    # 查看状态
python3 cli.py logs      # 查看最近日志
python3 cli.py test      # 自检
```

## 文件结构

```
dji_mic_bridge/
├── daemon.py              # 主程序入口
├── state_machine.py       # 状态机（IDLE ↔ RECORDING）
├── opencode_client.py     # OpenCode 窗口控制
├── key_simulator.py       # 右 Option 键模拟
├── cli.py                 # CLI 管理工具
├── requirements.txt       # Python 依赖
├── config.example.json    # 配置模板
├── 启动.command            # 双击启动脚本
├── com.dji.micbridge.plist # LaunchAgent 参考
├── tests/                 # 测试脚本
└── README.md
```

## 工作原理

1. 通过 `libusb` 捕捉 DJI Mic 接收器的 HID 中断端点（VID=0x2CA3, PID=0x4011, EP=0x82）
2. 解析按键协议（`06 01 00` = 按下, `06 00 00` = 释放）
3. 通过 `open -a OpenCode` 激活 OpenCode
4. 通过 `pynput` 模拟右 Option 键触发闪电说录音
5. 录音停止后等待 1.5 秒（等转录粘贴完成）→ 自动发送

## 故障排除

| 问题 | 解决 |
|------|------|
| "DJI Mic not found" | 拔掉接收器重插 |
| 闪电说不响应 | 检查辅助功能权限 |
| OpenCode 未唤醒 | 确认 OpenCode 在 /Applications |
| 发送不完整 | 在 `state_machine.py` 增大 `time.sleep` |

## License

MIT
