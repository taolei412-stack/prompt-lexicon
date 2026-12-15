# prompt-lexicon · AI 沟通升维词典 Skill

一个面向 **Antigravity**（并优雅兼容其他 AI 编程/对话工具）的全局 Skill：在正常完成你的核心任务之外，自动识别你表达中的模糊口语（如「高级一点」「别太挤」「切得生硬」「写一半老崩」），实时翻译为精准专业术语，附带「下次直接这样说」可复用 Prompt，并自动沉淀到你的本地个人术语工作台。

---

## 核心特性

- **零心流打扰**：仅在出现模糊/口语化反馈或主动要求查词时触发；同会话自动去重，纯技术指令零打扰。
- **精致外框内联交互卡（Antigravity 默认模式）**：
  - 顶部暖橘 → 钴蓝渐隐微光线 + 双层表面层次 + 指针柔光描边；
  - 手绘红笔划除原口语 → 荧光笔柔扫专业术语；
  - 内嵌「下次直接这样说」微凹话术条，一键复制变绿勾并扫过流光，自动适配系统亮/暗主题。
- **个人专业术语工作台**：通过零依赖 Python 脚本自动落盘至 `data/我的术语本.json`（自动去重并统计频次），输入「打开术语本」即可在侧边栏按领域筛选、搜索、标记已掌握并一键复制话术。
- **双模优雅降级**：在 Antigravity 里渲染交互式 HTML 微件；放到 Claude Code / Cursor / Codex / CLI 等其他 AI 工具时，自动降级为清爽的 Markdown 对比卡片。
- **四大高频领域词库**：预置 `UI与视觉`、`动效与视频`、`工程与架构`、`文案与产品` 四大对照词库（`references/`），支持按需渐进加载。

---

## 目录结构

```text
prompt-lexicon/
├── SKILL.md                        # 核心触发规则、防打扰约束与双模渲染工作流
├── references/                     # 四大高频领域「口语 → 专业术语」对照词库
│   ├── ui_design.md                # UI 与视觉设计
│   ├── motion_video.md             # 动效与视频剪辑
│   ├── engineering.md              # 工程架构与排错
│   └── copy_product.md             # 文案、钩子与产品规划
├── scripts/
│   └── 术语本管理.py                # 零依赖 Python 3 CLI（记录 / 列表 / 导出 / 标记掌握 / 删除）
├── templates/
│   ├── 内联交互卡模板.html          # v1.0 精致外框内联交互卡（Generative UI）
│   └── 个人术语工作台模板.html      # 侧边栏独立个人术语看板
└── data/
    └── .gitkeep                    # 运行后自动在此生成本地 我的术语本.json（已被 .gitignore 忽略）
```

---

## 快速安装

### 1. Antigravity 全局安装（推荐，所有项目生效）

```bash
git clone https://github.com/taolei412-stack/prompt-lexicon.git ~/.gemini/config/skills/prompt-lexicon
```

> 可选：若希望 Antigravity 在日常所有对话中主动启用，可在 `~/.gemini/config/GEMINI.md` 中加入一句提醒：
> `当用户的反馈或需求偏口语、模糊，或要求复盘个人术语时，自动激活全局技能 prompt-lexicon。`

### 2. 单项目安装

```bash
git clone https://github.com/taolei412-stack/prompt-lexicon.git .agents/skills/prompt-lexicon
```

### 3. 其他 AI 编程工具（Claude Code / Cursor / Codex 等）

直接克隆本仓库并将 `SKILL.md` 及 `references/` 引入你的自定义规则或技能目录即可；工具不支持内联 HTML 微件时，会自动切换至 **模式 C（清爽 Markdown 对比卡片）**。

---

## 日常使用方式

- **自然触发**：正常和 AI 沟通需求或提修改意见（例如：「帮我把开头改得更抓人，现在太闷了」「给这个卡片加个框，看着不会那么乱」），AI 完成主任务后会在回复底部自动附上术语升维卡并同步记录到本地术语本。
- **复盘看板**：直接对 AI 说 **`打开术语本`** 或 **`复盘我的专业术语`**，即可打开「个人专业术语工作台」。
- **手动命令行管理（可选）**：
  ```bash
  # 查看已收录术语列表
  python3 ~/.gemini/config/skills/prompt-lexicon/scripts/术语本管理.py 列表

  # 导出完整 JSON
  python3 ~/.gemini/config/skills/prompt-lexicon/scripts/术语本管理.py 导出
  ```

---

## License

MIT
