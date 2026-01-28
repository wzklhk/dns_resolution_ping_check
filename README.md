# DNS Ping 监控器

一个模块化的Python脚本，用于监控指定域名的DNS解析和ping延迟。

## 功能特性

- 解析域名获取IPv4（A记录）和IPv6（AAAA记录）地址
- 对解析出的IP地址进行ping测试以测量延迟和丢包率
- 将结果同时记录到控制台和文件
- 将结果导出到Excel和CSV多种格式进行分析
- 支持自定义DNS服务器
- 可配置ping次数和检查间隔
- **新增：** 支持多线程并发ping测试
- **新增：** 模块化架构，便于维护
- **新增：** 倒数计时器和进度条显示剩余等待时间
- **新增：** 同时输出多种格式的结果文件（Excel和CSV）

## 系统要求

- Python 3.x
- 所需包请参见 [requirements.txt](file:///d:/Users/10346946/Desktop/DnsResolve/requirements.txt)

## 安装

1. 克隆或下载此仓库
2. 安装所需依赖：

```bash
pip install -r requirements.txt
```

## 使用方法

### 命令行选项

脚本接受各种命令行参数：

```bash
python src/main.py \
  --domains www.example.com www.another-domain.com \
  --dns-servers 8.8.8.8 1.1.1.1 \
  --ping-count 5 \
  --interval 600 \
  --max-workers 10 \
  --config config.json
```

- `--domains`: 要监控的域名列表（如果未提供配置文件则必需）
- `--dns-servers`: 用于解析的DNS服务器列表（可选）
- `--ping-count`: 每个IP的ping次数（默认：4）
- `--interval`: 检查间隔时间（秒）（默认：300）
- `--max-workers`: ping测试的最大工作线程数（默认：10）
- `--config`: JSON配置文件路径
- `--excel-file`: 自定义Excel结果文件名

### 使用配置文件

创建一个 [config.json](file:///d:/Users/10346946/Desktop/DnsResolve/config.json) 文件，包含以下结构：

```json
{
  "domains": [
    "www.google.com",
    "www.youtube.com"
  ],
  "dns_servers": [
    "8.8.8.8",
    "1.1.1.1"
  ],
  "ping_count": 4,
  "interval": 600,
  "max_workers": 10,
  "excel_file": "result_dns_ping_monitor.xlsx"
}
```

然后运行脚本：

```bash
python src/main.py --config config.json
```

## 架构

应用程序分为几个模块：

- `dns_resolver.py`: 处理DNS解析功能
- `ping_tester.py`: 管理ping测试功能
- `result_logger.py`: 处理日志记录和多种格式输出（Excel和CSV）
- `config_loader.py`: 从JSON文件加载配置
- `monitor.py`: 包含主要监控逻辑
- `main.py`: 应用程序主入口点

## 输出

结果保存到`result`目录下的Excel和CSV文件中，文件名带有时间戳。
日志保存到`log`目录下，文件名带有时间戳。

## 新功能：多线程

脚本现在支持多线程并发执行ping测试。这在监控多个IP地址时显著提高了性能，因为ping测试是并行而不是串行执行的。`--max-workers` 参数控制线程池的大小，允许您在性能和系统资源之间取得平衡。

## 新功能：多种输出格式

除了Excel文件外，现在程序还会生成CSV格式的结果文件。这两种文件格式都包含相同的数据，用户可以选择最适合其分析需求的格式。文件会在相同的路径下生成，仅扩展名不同。

## 新功能：倒数计时器和进度条

当监控周期完成并且程序正在等待下一个周期开始时，将在控制台上显示一个倒数计时器和可视化进度条。进度条显示当前等待周期的完成百分比，倒数计时器显示距离下次执行还剩多少秒。

## 打包为可执行文件

您可以使用PyInstaller将此脚本打包为可执行文件：

1. 安装PyInstaller:

```bash
pip install pyinstaller
```

2. 打包项目:

```bash
pyinstaller --onefile src/main.py
```

3. 运行可执行文件:

```bash
dist/main.exe --config config.json
```

## 依赖文件

请确保在 [requirements.txt](file:///d:/Users/10346946/Desktop/DnsResolve/requirements.txt) 文件中包含所有必要的包：

```
dnspython
pandas
openpyxl
pyinstaller
```
