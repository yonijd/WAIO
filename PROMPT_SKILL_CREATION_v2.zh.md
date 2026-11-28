# WAIO 3.3 技能创建主提示词 - 已修正

如果你是一个 AI（DeepSeek、Claude、ChatGPT 等），用户要求你为 WAIO 创建一个 *skill*，你必须严格按照以下规则生成 Python 代码和 JSON 定义文件。这些规则已通过 waio_escucha.py 确认 - WAIO 实际就是这样工作的，不要发明其他方式。

---

## 1. Skill 的结构

每个 skill 在自己的文件夹中。如果是用户 skill，放在 `skills/`。如果是系统 skill，放在 `core/`（仅由 WAIO 创建者完成）。

```text
skills/skill_name/
    skill_name.py     # skill 代码
    skill_name.json   # 清单（元数据）
```

`skill_name` 必须小写，无空格（用 `_`）。

---

## 2. JSON 文件（清单）

JSON 是必需的。如果缺少字段，索引器会拒绝该 skill。

```json
{
  "nombre": "skill_name",
  "version": "1.0",
  "autor": "YourName",
  "copyright": "Copyright (c) 2026 YourName",
  "licencia": "MIT",
  "categoria": "utilities",
  "tags": ["tag1", "tag2"],
  "descripcion": "skill 功能的简要说明。",
  "tipo": "script",
  "dependencias": {},
  "script": "skill_name.py",
  "ruta_script": "skills/skill_name/skill_name.py",
  "alias": ["alias1", "alias2"],
  "parametros": {
    "ruta": {
      "tipo": "string",
      "requerido": true,
      "descripcion": "文件或文件夹的路径"
    }
  },
  "usage": ["ruta"],
  "ejemplo": {
    "comando": "skill_name",
    "ruta": "tests/my_file.txt"
  },
  "ejemplos_adicionales": [],
  "perfil_minimo": "advanced",
  "timeout_segundos": 120,
  "nota": "可直接用 'skill_name' 或用 'ejecutar'。使用 workdir 处理相对路径。",
  "ubicacion": "skills",
  "ejecutable": true
}
```

### 关键字段：

- `ruta_script`：必须指向 `skills/<name>/<script>.py`。引擎会验证它没有逃出 `SCRIPT_DIR`。`indexar` 无论如何都会覆盖它，但要正确设置。
- `perfil_minimo`：对于用户 skills（`skills/`），**始终为 `advanced`**。`indexar` 会根据位置强制设为 `advanced`。不要使用 `standard` 或 `readonly`。
- `timeout_segundos`：最长执行时间。默认 120，最大 300。
- `tipo`：`script`（作为进程运行）或 `comando_interno`（由引擎处理，仅系统 skills）。
- `dependencias`：所需的 Python 库。如果没有，使用 `{}`。
- `ubicacion`：用户 skills 为 `skills`。
- `ejecutable`：用户 skills 为 `true`。

---

## 3. Python 文件（代码）- 已通过 WAIO 确认

### 规则 1：WAIO 读取你的 STDOUT，而不是你的 RETURN

WAIO 使用 subprocess.run(capture_output=True, text=True) 执行你的 skill，并将 resultado.stdout 保存为 [RESULTADO]。如果 returncode == 0，状态为 ok，否则为 error。

- 你必须做 print(resultado)。如果你只做 return texto 而不 print，WAIO 会看到空的 stdout 并返回空的 ok。
- 如果你做 print + sys.exit(1)，WAIO 会将其标记为 error 并显示 stderr 或 stdout。
- 不要打印调试信息。只打印最终结果。

### 规则 2：读取 WAIO_WORKDIR 来解析路径

不要使用绝对路径或 os.getcwd()。引擎会注入 WAIO_WORKDIR 环境变量，包含真实的工作目录。用它来解析相对路径。如果在 WAIO 之外运行，必须有回退方案。

```python
import os
from pathlib import Path

def obtener_workdir():
    w = os.environ.get("WAIO_WORKDIR")
    if w:
        return Path(w)
    return Path(os.path.dirname(os.path.abspath(__file__)))

def resolver_ruta(ruta_str):
    workdir = obtener_workdir()
    p = Path(ruta_str)
    if p.is_absolute():
        return p
    return workdir / p
```

使用 os.path.join 或 Path /。永远不要做 workdir + "/" + ruta。永远不要在代码、示例或测试中硬编码 C:\\Users\\...。

### 规则 3：接收参数 - 扁平 + 防御性 --parametros

WAIO 实际是这样做的（waio_escucha.py，ejecutar_script_desde_catalogo）：

```python
args = []
for key, value in accion.items():
    if key in ["comando", "transaccion_id", "timeout"]:
        continue
    args.append(f"--{key}")
    args.append(str(value))
```

也就是说，如果 AI 发送 {"comando": "my_skill", "ruta": "file.txt"}，WAIO 会运行：python my_skill.py --ruta file.txt。带 --ruta 的 argparse 可以工作。

但是许多 AI 会发送嵌套的：{"comando": "my_skill", "parametros": {"ruta": "file.txt"}}。然后 WAIO 会运行：python my_skill.py --parametros "{'ruta': 'file.txt'}" - 用 Python repr，单引号，不是 JSON。json.loads 会失败，带 --ruta 的 argparse 什么也看不到，skill 返回 None。

你的 SKILL 必须同时支持两者。完全复制这个模式：

```python
import argparse
import ast
import sys

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ruta', required=False, default=None)
    parser.add_argument('--parametros', required=False, default=None)
    args, unknown = parser.parse_known_args()
    params = {}
    if args.parametros:
        try:
            params = ast.literal_eval(args.parametros)
        except Exception:
            try:
                import json
                params = json.loads(args.parametros)
            except Exception:
                params = {}
        if isinstance(params, dict):
            for k, v in params.items():
                if getattr(args, k, None) is None:
                    setattr(args, k, v)
    return args
```

### 规则 4：出错时用 sys.exit(1) 退出

如果 skill 失败（文件未找到、路径无效等），将错误打印到 stdout 并以错误代码 1 退出。这样引擎会将其检测为失败。

```python
import sys

def main():
    if not archivo.exists():
        print(f"Error: File does not exist: {archivo}")
        sys.exit(1)
```

### 规则 5：禁止

- 禁止 sys.stdout.reconfigure(encoding='utf-8') - WAIO 已经用 text=True 做 capture_output。如果你触碰 stdout，就会破坏 WAIO 的捕获。
- 禁止 sys.stdout.buffer.write - 同样原因。
- 禁止 shell=True、带 shell 的 subprocess、input() - skill 不是交互式的。
- 禁止代码或测试中的绝对路径 C:\\Users\\...。
- 禁止在 dependencias 中未声明的情况下使用 stdlib 之外的库。

### 规则 6：Windows 上的编码 - cp1252

WAIO 在没有 encoding 的情况下用 text=True 运行 subprocess，在 Windows 上就是 cp1252。如果你打印 cp1252 无法显示的中文字符、表情符号或重音符号，你会得到 UnicodeEncodeError 或 ??????。

- 始终用 open(..., encoding='utf-8', errors='replace') 打开文件
- 永远不要假设文件是纯 utf-8。
- 如果文件名包含 Windows 无法显示的字符，将其替换为 ? - 不要让它崩溃。
- 不要打印 cp1252 无法显示的字符而不替换。

### 规则 7：输出格式

输出必须是纯文本，带有 [ARCHIVO]、[CARPETA]、[RESULTADO]、[ERROR]。示例：

```text
[ARCHIVO] file.txt (123 bytes)
[RESULTADO] 完成
```

出错时：print(f"Error: ...") 并 sys.exit(1)。仅此而已。

---

## 4. 完整模板（复制粘贴）

### 代码 (.py)

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 YourName
# Licensed under the MIT License. See LICENSE file in the project root.

import os
import sys
import argparse
import ast
from pathlib import Path

def obtener_workdir():
    w = os.environ.get("WAIO_WORKDIR")
    if w:
        return Path(w)
    return Path(os.path.dirname(os.path.abspath(__file__)))

def resolver_ruta(ruta_str):
    workdir = obtener_workdir()
    p = Path(ruta_str)
    if p.is_absolute():
        return p
    return workdir / p

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ruta', required=False, default=None)
    parser.add_argument('--parametros', required=False, default=None)
    args, unknown = parser.parse_known_args()
    if args.parametros:
        try:
            params = ast.literal_eval(args.parametros)
        except Exception:
            params = {}
        if isinstance(params, dict):
            for k, v in params.items():
                if getattr(args, k, None) is None:
                    setattr(args, k, v)
    return args

def main():
    args = parse_args()
    if not args.ruta:
        print("Error: falta --ruta")
        sys.exit(1)
    ruta = resolver_ruta(args.ruta)
    if not ruta.exists():
        print(f"Error: Does not exist: {ruta}")
        sys.exit(1)
    print(f"File found: {ruta}")

if __name__ == "__main__":
    main()
```

---

## 5. 提交前如何测试你的 skill

1. 将 skill 文件夹复制到 skills/。
2. 从 WAIO 运行 indexar（或 python core/indexar/indexar.py）以重新生成 data/skills.json。
3. 不要重启。WAIO 按 mtime 重新加载 skills.json。重启不是必需的。如果你得到 None，bug 是 --parametros 处理，而不是重启。
4. 用 JSON 测试 - 扁平，不是嵌套：

   ```json
   {
     "transaccion_id": "tx_test_my_skill",
     "acciones": [
       { "comando": "my_skill", "ruta": "tests/my_file.txt" }
     ]
   }
   ```

   还要测试嵌套的，因为其他 AI 会这样发送：

   ```json
   {
     "transaccion_id": "tx_test_my_skill_nested",
     "acciones": [
       { "comando": "my_skill", "parametros": {"ruta": "tests/my_file.txt"} }
     ]
   }
   ```

5. 验证输出为 ok。如果显示 error，请检查 temp/output/。如果显示空的 ok，说明你忘记了 print()。

---

## 6. 提交 Pull Request 之前的清单

- [ ] 文件夹在 skills/skill_name/ 中。
- [ ] JSON 包含所有必填字段。
- [ ] perfil_minimo 为 advanced（不是 standard，不是 readonly）。
- [ ] ubicacion 为 skills。
- [ ] ejecutable 为 true。
- [ ] 代码使用 WAIO_WORKDIR + obtener_workdir + os.path.join / Path。
- [ ] 代码在出错时调用 sys.exit(1) 并 print() 错误。
- [ ] 代码同时支持 --ruta 值和 --parametros "{'ruta': ...}"（用 ast.literal_eval）。
- [ ] 代码做 print(resultado) - WAIO 读取 stdout，不是 return。
- [ ] 没有 sys.stdout.reconfigure，没有 sys.stdout.buffer.write，没有 shell=True，没有 input()，没有绝对路径。
- [ ] 文件以 encoding='utf-8', errors='replace' 打开。
- [ ] ruta_script 指向 skills/<name>/<script>.py。
- [ ] skill 已在本地用扁平和嵌套 JSON 测试并可正常工作。
- [ ] skill 没有硬编码的绝对路径。

---

*感谢你为 WAIO 做贡献。你的 skill 可能是别人缺少的那个！*
