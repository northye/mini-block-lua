# 🧱 迷你积木编程 (Mini Block Lua)

一个**积木式（Block-based）Lua 代码生成器桌面软件**，用于为 **迷你世界 UGC3.0** 编写脚本。
拖拽积木即可自动生成可运行的 Lua 脚本，无需手写代码。

基于开源 [Google Blockly](https://github.com/google/blockly) 积木编辑器 + Electron 桌面壳，
并内置迷你世界 UGC3.0 官方 API（来自 [迷你世界UGC3.0脚本Wiki](https://dev-wiki.mini1.cn/ugc-wiki/)）。

## ✨ 功能

- 🧩 **积木式编程**：拖拽积木拼接，实时生成 Lua 代码
- 📦 **迷你世界 API 全覆盖**：47 个模块、**897 个可用接口**（Player / Actor / World / CustomUI / Model / Block / Backpack / Item / Graphics / GameObject / Trigger / Area / BlockObject …），每个接口含**参数类型、返回类型、中文说明、用法示例**
- 🗂️ **二级分类工具箱**：`事件`（游戏 / 玩家 / 方块 / 界面 / 特效 / 对象 / 角色 / 投掷物 / 掉落物…）与 `函数库`（按 47 个模块分组的子分类，标注 服务/组件/对象 类型）
- 🇨🇳 **全中文界面**：所有积木、模块、函数、事件、参数、枚举均翻译为中文标签（鼠标悬停可查看完整中文说明）
- 🛡️ **权限标注**：接口权限一目了然 —— ✅/🟢 全员可用、⚠️🟡 权限不足（普通地图可能失败）、🚫 受限/禁用
- 📖 **官方文档标注**：W=官方文档收录、H=解析补充（悬停可见）
- ⚡ **触发器事件**：172 个 TriggerEvent 事件积木（玩家点击方块、进入游戏、按键、方块事件、UI 事件…），自动生成 `self:AddTriggerEvent(...)`
- 🔢 **184 个枚举 / 2534 个常量**：FaceDir、WorldType、KeyCode、RoleAttr、BiomeType、AliveState、AnimMode… 以下拉框选择（显示中文说明，来自 8848-009 v1.2 枚举参考）
- 📦 **迷你世界变量 API**：普通变量（`Data`）、数组（`Data.Array`）、二维表（`Data.Table`）、KV表/排行榜（`Data.Map`）共 **54 个接口**；「新建变量」先填写变量 ID，调用时自动填入变量 ID 与作用域（全局 `nil` / 玩家 `Player:GetHostUin()`）
- 🔍 **迷你世界 ID 库**：27,466 个官方 ID（道具/方块、生物、状态、皮肤、附魔、动作、特效、坐骑技能、模型、法术…），按 13 个分类，可搜索名称或 ID，一键复制 ID 或 名称(ID)（数据来自 [sjy1218.com ID 查询](https://www.sjy1218.com/idqianru)）
- 🔁 **控制流**：if / 循环 / 数学 / 文本 / 变量
- 📤 **导出**：一键导出 `Script.lua`，直接放入迷你世界脚本组件即可运行
- 💾 **工程保存**：保存/加载 `.json` 积木工程
- ✅ **标准结构**：自动生成 `local Script = {}` / `function Script:OnStart()` / `return Script`

## 🚀 运行

```bash
cd app
npm install
npm start
```

> 需要 Node.js 18+（本机无需管理员权限，可解压使用便携版 Node）。

## 📦 打包为可执行程序

```bash
cd app
npm run dist
```

生成 `app/dist/win-unpacked/迷你积木编程.exe`（免安装的**便携版**文件夹，双击即可运行），
并已附上 `迷你积木编程-win64-便携版.zip` 压缩包方便分发。

> ⚠️ 说明：本机无管理员权限，无法使用 NSIS 单文件安装包（`portable` 目标）与代码签名；
> 因此打包采用 `dir` 目标（`win.target = "dir"`，`signAndEditExecutable=false`），
> 输出为可直接运行的文件夹，功能完全一致。

## 🖱️ 使用方法

1. 左侧工具箱选择积木，拖入中央画布拼接。
2. 顶部「导出 Lua」把生成的代码保存为 `Script.lua`。
3. 在迷你世界 3.0 地图中，创建脚本组件，把 `Script.lua` 内容粘贴进去。

## 📁 项目结构

```
mini-block-lua/
├─ docs/                 # 解析后的 API 数据（规范文件 api_data.json + 中间产物）
├─ tools/
│  ├─ api_zh.py          # API 中英文翻译词库（模块/函数/参数/事件）
│  ├─ parse_api_v2.py    # 解析 迷你世界API全集.txt -> api_v2.json（897接口/47模块）
│  ├─ parse_api_v2_perm.py  # 解析接口权限 -> api_v2_perm.json（1077 处标注）
│  ├─ parse_api_v2_enums.py # 解析 接口的枚举参考.md -> enums_v2.json（184枚举/2534常量）
│  ├─ build_api_v2.py    # 合并 接口+权限+事件+枚举 -> docs/api_data.json（规范文件）
│  ├─ gen_blocks.py      # docs/api_data.json -> app/custom.js（积木定义 + 二级工具箱）
│  ├─ download_api_v12.py  # 下载 8848-009 的 v1.2 资料压缩包（重试断点续传）
│  ├─ combine_id_library.py  # 13 个 ID JSON -> docs/id_library.json
│  └─ gen_id_library_js.py   # docs/id_library.json -> app/id_library.js
└─ app/                  # Electron 桌面应用
   ├─ main.js            # 主进程（窗口/菜单/文件对话框）
   ├─ preload.js         # 安全桥接
   ├─ index.html         # 界面
   ├─ renderer.js        # Blockly 初始化 + 代码生成 + ID 库面板
   ├─ generator.js       # Lua 生成器（迷你世界结构 + API 调用）
   ├─ custom.js          # 自动生成的积木定义/工具箱（勿手改）
   ├─ id_library.js      # 自动生成的 ID 库数据（勿手改）
   └─ style.css
```

## 🔄 重新生成积木（升级API）

```bash
python tools/parse_api_v2.py         # 解析接口全集 -> api_v2.json
python tools/parse_api_v2_perm.py    # 解析权限标注 -> api_v2_perm.json
python tools/parse_api_v2_enums.py   # 解析枚举参考 -> enums_v2.json
python tools/build_api_v2.py         # 合并 -> docs/api_data.json（规范文件）
python tools/gen_blocks.py           # 生成 app/custom.js
```

## 📜 生成示例

拖入「当组件启动时」和「当玩家点击任意方块」，在事件下拼上：

- `Block.ReplaceBlock`：`blockid=452`，`x/y/z` = 事件参数 `x/y/z`

即可生成：

```lua
local Script = {}

function Script:OnStart()
    self:AddTriggerEvent(TriggerEvent.PlayerClickBlock, self.PlayerClickBlock)
end

function Script:PlayerClickBlock(event)
    Block:ReplaceBlock(452, event.x, event.y, event.z)
end

return Script
```

## 🙏 致谢

- [Google Blockly](https://github.com/google/blockly) — 开源积木编辑器
- [迷你世界UGC3.0脚本Wiki](https://dev-wiki.mini1.cn/ugc-wiki/) — API 数据来源
- [8848-009 Mini-World-AI-Assisted-Development-Documentation](https://github.com/8848-009/Mini-World-AI-Assisted-Development-Documentation) — 接口/权限/枚举资料（v1.2）
- [迷你世界触发器文档](https://dev-wiki.mini1.cn/wiki/683568439e5be60034fc169b) — 积木分类参考
- [sjy1218.com 迷你世界ID查询](https://www.sjy1218.com/idqianru) — ID 库数据来源
