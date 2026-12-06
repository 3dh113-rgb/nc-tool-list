# nc-tool-list

从 Fanuc 风格 NC 文本中提取 T 代码及邻近注释，输出简易刀号表。

Extract T-codes and nearby comments from a Fanuc-style NC file into a simple table.

## Features / 功能

- 识别 `T` / `T01` 等形式
- 附带同行或上一行注释中的刀具说明（若有）
- 默认每个刀号只列首次出现；`--all` 列出全部出现位置

## Limits / 局限

**不是完整 CAM 刀单，也不能保证可上机。** 仅文本提取。  
**Not a complete CAM tool list and not machine-ready.** Text extract only.

示例为合成演示程序，不是真实生产程序。  
The example is a synthetic/demo program, not real production NC.

## Requirements / 依赖

Python 3.9+ (stdlib only).

## Usage / 用法

```bash
python3 nc_tool_list.py examples/synthetic_demo.nc
python3 nc_tool_list.py examples/synthetic_demo.nc --all
```

## Tests / 测试

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT © 2026 Steven Yu
