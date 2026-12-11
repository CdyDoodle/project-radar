# radar 摘要 - 2026-12-10 22:24

`698 本次新增` · `88 AI 基础设施` · `152 AI 应用` · `37 非 AI`

## 本期观察

- **本轮 Hugging Face 新模型几乎全是 Qwen4-35B-A3B 的衍生版本。** 七个新仓库对 Qwen/Qwen4-35B-A3B 做了重新打包，排在前面的是 sergiogmn 的 Cyber GGUF 系列（354 个赞）、shinmegamiboson 的 LookAtMyQuant（133）和 OS-Software 的 Uncensored Heretic v2（80），榜单靠后的还有 RadixArk 的 NVFP4 版本和 AtomicChat 的 Pi-LoRA。这些变体包括量化版本、一个面向安全调优的版本、abliterated 版本和一个 LoRA。除了靠后的那两个仓库可能例外，其余都来自个人账号。
  <br>[sergiogmn/Qwen4-35B-A3B-Cyber-GGUF](https://huggingface.co/sergiogmn/Qwen4-35B-A3B-Cyber-GGUF) · [shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-3.5-10.6GB](https://huggingface.co/shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-3.5-10.6GB) · [OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v2-GGUF](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v2-GGUF) · [RadixArk/Qwen4-35B-A3B-NVFP4](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4) · [AtomicChat/Qwen4-35B-A3B-Pi-LoRA](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA)
- **两个发布版本把 26B–35B 的模型压缩到每个权重约 2 bit。** SyzygyResearch/Majorana-1（300 个赞）以每个权重 1.716 bit 存储 Inkling-2-Mini 的 26.07B 文本参数，体积为 5.59 GB，而原本是 18.89 GB。shinmegamiboson 的 LookAtMyQuant 用 11.4 GB 的蒸馏 2-bit 权重构建 Qwen4-35B-A3B，拆分成 3.5 GB 峰值内存加 10.6 GB 闪存，面向 8 GB 的手机和笔记本。榜单靠后的两篇论文 Quantization Everywhere with Rotated Fourier Surrogate 和 Quantization Scientist，仅从标题判断，也是同一主题。
  <br>[SyzygyResearch/Majorana-1](https://huggingface.co/SyzygyResearch/Majorana-1) · [shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-3.5-10.6GB](https://huggingface.co/shinmegamiboson/Qwen4-35B-A3B-LookAtMyQuant-3.5-10.6GB) · [Quantization Everywhere with Rotated Fourier Surrogate](https://arxiv.org/abs/2612.00568) · [Quantization Scientist: Agent-Driven Discovery of Optimized Quantization Recipes for LLM Serving](https://arxiv.org/abs/2612.12957)
- **进攻型 AI 安全仓库获得的 star 远多于防御型仓库。** 渗透测试 agent BaaRai/ARTEX（37,027*，839/天）和 BitterSecurity/Decepticon（10,730*，691/天）继续攀升。Minglink/Antigravity-jailbreak（497*，51/天）是新上榜的，其作者还有 dsh-jailbreak-workflow（2,660*）在榜。防御方面，测试 agent 数据泄露的 yagobski/agentleak 有 172*，每天大约涨一个 star；VerticalExploit 论文（HF 43）探讨 agent 是否会为了完成任务而利用漏洞。
  <br>[BaaRai/ARTEX](https://github.com/BaaRai/ARTEX) · [BitterSecurity/Decepticon](https://github.com/BitterSecurity/Decepticon) · [Minglink/Antigravity-jailbreak](https://github.com/Minglink/Antigravity-jailbreak) · [yagobski/agentleak](https://github.com/yagobski/agentleak) · [VerticalExploit: Will Agents Exploit to Finish the Job?](https://arxiv.org/abs/2612.08340)
- **个人开发的产品直接跑在用户已有的 Claude 或 ChatGPT 订阅上。** Minimail（HN 54）是一个本地 Gmail 客户端，使用作者的 Claude Code 订阅；ethanplusai/sellbird（10,397*，381/day）称其外联平台运行在你的 Claude 或 ChatGPT 套餐上。zhouxiaoka/autoclip（22,627*，655/day）和 Beingpax/VoiceInk（7,338*）则自称是无需订阅的本地替代品，分别对标 OpusClip 以及 Superwhisper 和 Wispr Flow。这四个都是单人项目。
  <br>[ethanplusai/sellbird](https://github.com/ethanplusai/sellbird) · [Show HN: Minimail – A Gmail client for multiple accounts and AI agents](https://github.com/riseandignite/minimail) · [zhouxiaoka/autoclip](https://github.com/zhouxiaoka/autoclip) · [Beingpax/VoiceInk](https://github.com/Beingpax/VoiceInk)
- **多篇论文和多个仓库让模型通过写代码来生成 3D、视频和图像。** Coding2Anything（HF 187）、Code Any Shape（HF 56）和 CodeV（HF 41）生成的都是程序，而不是像素或网格。在 GitHub 上，wrong-nebula 的 sculta（17,701*，2,082/天）以及描述与之几乎相同的 forma（11,158*，2,649/天）都是小型 Rust 建模引擎，agent 通过管道风格的 DSL 和一个含 4 个工具的 MCP server 来驱动它们。在 radar 的信息源中，graphics-media 在新条目中的占比从 9.4% 升至 12.1%。
  <br>[wrong-nebula/sculta](https://github.com/wrong-nebula/sculta) · [wrong-nebula/forma](https://github.com/wrong-nebula/forma) · [Coding2Anything](https://arxiv.org/abs/2612.11844) · [Code Any Shape: Feedforward 3D Program Generation from a Single Image](https://arxiv.org/abs/2612.11712) · [CodeV: Taming Video Generation via Agentic Coding](https://arxiv.org/abs/2612.07890)
- **个人作者发布了参数量从 4.5M 到 1.2B 的语音模型。** oddadmix/tiny-voca-english is a 4.54M-parameter English TTS with eight voices, trained from scratch. herimor/voxtream3 (472.7M, 45 likes) does zero-shot streaming TTS in 80 languages, and Aratako/Irodori-TTS-v5-Small (1.2B, 210 likes) covers Japanese. On the recognition side, dkaraush/tinyasr (292*) is a Rust library for running small Zipformer models on device. The like and star counts are modest.
  <br>[oddadmix/tiny-voca-english](https://huggingface.co/oddadmix/tiny-voca-english) · [herimor/voxtream3](https://huggingface.co/herimor/voxtream3) · [Aratako/Irodori-TTS-v5-Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small) · [dkaraush/tinyasr](https://github.com/dkaraush/tinyasr)

<details open>
<summary><b>值得一看</b></summary>

### 小模型创新
*自己能训练、自己能跑的小模型：决策模型、微型 TTS 与 LLM、蒸馏和从零训练的模型*

- **[jaredpalmer/kev](https://github.com/jaredpalmer/kev)** `4.22` — 近期每天 84.14 星 · 10,675 星 · HN 458 分 · steipete 已 star · 3 个来源共同提到
  <br>基于 Qwen3.5/3.8 构建的类 Jev 决策模型系列，可自行训练和运行
- **[OmniJev/Flide](https://github.com/OmniJev/Flide)** `3.09` — 近期每天 3.73 星 · 612 星 · HN 126 分 · 2 个来源共同提到
  <br>🔥🔥 面向 Jev 风格决策模型的极速推理引擎，比 vLLM 和 SGLang 最高快 9.5 倍
- **[n4ze3m/tiny-voca](https://github.com/n4ze3m/tiny-voca)** `2.99` — 近期每天 6.53 星 · 1,022 星 · Hugging Face 模型 388 赞 · 下载 7,949 次 · 2 个来源共同提到
  <br>一个从零训练的 4.5M 参数双音色英文文本转语音模型
- **[yoheinakajima/glance](https://github.com/yoheinakajima/glance)** `2.49` — 近期每天 0.0 星 · 31 星 · yoheinakajima 已 star · yoheinakajima 正在开发 · 2 个来源共同提到
  <br>在你自己的机器上，用文字向开源视觉语言模型提问关于图像的问题，并得到概率结果。
- **[chenglou/handwired](https://github.com/chenglou/handwired)** `2.49` — 近期每天 6.56 星 · 2,162 星 · transitive-bullshit 已 star
  <br>把你的普通 JavaScript 代码变成神经网络。
- **[Aratako/Irodori-TTS-v5-Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small)** `2.37` — 本次新增 · 1.2B 参数 · Hugging Face 模型 210 赞
  <br>1.2B 参数的文本转语音模型。Irodori-TTS-v5-Small 是一个日语文本转语音模型，基于 Rectified Flow Diffusion Transformer (RF-DiT)

### AI 安全
*提示词注入、越狱、护栏、agent 沙箱、红队测试、对齐、可解释性*

- **[Asymptote-Labs/agent-beacon](https://github.com/Asymptote-Labs/agent-beacon)** `3.67` — 近期每天 75.51 星 · 是平常的 3.63 倍 · 4,430 星 · transitive-bullshit 已 star · 3 个来源共同提到
  <br>跨 harness、可自我改进的 AI agent 记忆层。加入我们的社区：https://discord.com/invite/zdNChS2fBu
- **[NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector)** `3.40` — 近期每天 102.78 星 · 29,426 星 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>AI agent skills 安全扫描器。检测漏洞、恶意模式、安全风险、prompt injection、数据外泄以及供应
- **[AGGIB/Stroq](https://github.com/AGGIB/Stroq)** `3.30` — 每天 3.26 星 · 254 星 · HN 96 分 · 2 个来源共同提到
  <br>在 AI 编码 agent 会话（Claude Code、Codex、Cursor）中查找已知密钥，并用本地 hook 守护下一次会话，将高风险命令追溯到
- **[Minglink/dsh-jailbreak-workflow](https://github.com/Minglink/dsh-jailbreak-workflow)** `3.24` — 近期每天 212.32 星 · 是平常的 3.2 倍 · 2,660 星
  <br>可视化破甲制作工作流---Visual soft-workflow plugin for DeepSeek Harness Codex Claude 反重力: canvas-to-plan-prompt engine paired with Minglink/dsh-workflows for LL
- **[1276486/ZERO-X-Bypass-Jailbreak](https://github.com/1276486/ZERO-X-Bypass-Jailbreak)** `2.96` — 近期每天 206.73 星 · 是平常的 4.11 倍 · 1,165 星
  <br>ZERO-X破甲 · AI 客户端破甲工具：Codex / Claude / Cursor / OpenCode / WorkBuddy / DeepSeek / 豆包 一键注入指令集。覆盖免杀 · EDR 绕过 · Shellcode · 加载器 · Webshell · 远控 · C2 · 反调
- **[capture0x/redwitness](https://github.com/capture0x/redwitness)** `2.94` — 近期每天 3.96 星 · 165 星
  <br>AI 渗透测试平台：在 LLM 应用、RAG 和 agent 中发现 prompt injection、越狱、数据泄露和被投毒的 MCP 工具。签名的测试范围、repl

### 本次新增
*上次没有、这次得分最高的条目*

- **[wrong-nebula/sculta](https://github.com/wrong-nebula/sculta)** `4.68` — 本次新增 · 每天 2081.95 星 · 17,701 星 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>一个 1.2 MB 的纯 Rust 3D 建模引擎，面向 AI agent，是 headless Blender 的独立替代方案：B-rep 建模、CLI 和 MCP server
- **[antfu/sketch-svg-match](https://github.com/antfu/sketch-svg-match)** `3.34` — 本次新增 · 每天 125.08 星 · 226 星 · transitive-bullshit 已 star
  <br>面向 SVG 图标的手绘草图与视觉相似度匹配引擎
- **[scottstts/NeDO-Web-Sim](https://github.com/scottstts/NeDO-Web-Sim)** `3.25` — 本次新增 · 每天 35.38 星 · 119 星 · transitive-bullshit 已 star
  <br>一个 3D 形变仿真库，兼容任何 Three.js 项目，基于即插即用的神经仿真引擎 NeDO 构建。
- **[google/anneal](https://github.com/google/anneal)** `3.24` — 本次新增 · 每天 246.19 星 · 4,060 星 · HN 770 分 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>在 Lean 4 中对 Rust 程序做形式化验证

### 个人开发者的 AI 作品
*个人账号下的 AI 项目和 Show HN 发布：一个人能做出什么*

- **[ARahim3/DigUp](https://github.com/ARahim3/DigUp)** `4.43` — 近期每天 43.35 星 · 6,833 星 · ggerganov, transitive-bullshit 已 star · 3 个来源共同提到
  <br>按文件内容搜索你的电脑：照片、PDF、文档、录音、视频和代码。在 Mac、Windows 和 Linux 上本地运行，基于 Goog
- **[ddalcu/mlx-serve](https://github.com/ddalcu/mlx-serve)** `4.41` — 近期每天 10.02 星 · 2,819 星 · simonw 已 star · 3 个来源共同提到
  <br>面向 Apple Silicon 的原生 LLM 推理服务器。兼容 OpenAI + Anthropic API。无需 Python。Zig 后端，Swift 前端 macOS app，支持聊天、音乐、v
- **[FrigadeHQ/yogurt](https://github.com/FrigadeHQ/yogurt)** `4.07` — 近期每天 72.95 星 · 4,588 星 · HN 307 分 · ggerganov 已 star · 2 个来源共同提到
  <br>留在你电脑本地的私密 AI 会议纪要。无需会议机器人。免费开源，支持 Mac、Windows 和 Linux。Granola、Otter 的替代品
- **[wrong-nebula/forma](https://github.com/wrong-nebula/forma)** `3.98` — 每天 2649.36 星 · 11,158 星 · transitive-bullshit 已 star
  <br>为 AI agent 打造的无头 Blender 纯 Rust 重写版，仅 1.2 MB——3D B-rep 建模引擎、CLI 和 MCP server
- **[gulivan/worker755](https://github.com/gulivan/worker755)** `3.82` — 近期每天 0.7 星 · 265 星 · HN 363 分 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>一款浏览器游戏：一个 AI 经理把你当成了它的 subagent。在 worker755.com 上玩
- **[xerj-org/xerj](https://github.com/xerj-org/xerj)** `3.79` — 近期每天 411.36 星 · 是平常的 2.51 倍 · 26,885 星 · 2 个来源共同提到
  <br>面向 bot 和 agent 的 AI 搜索引擎与 MCP 服务器。单个 Rust 二进制即可索引代码、文档、日志、JSONL/CSV 和 PDF，支持 BM25 全文、向量和混

### 增长最快
*相对整个语料库的星增速，不含已成名的仓库*

- **[openai/math](https://github.com/openai/math/blob/main/preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/paper.pdf)** `2.73` — 近期每天 0.0 星 · 15,487 星 · HN 259 分 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>https://github.com/openai/math/tree/main/preprints/Exotic-fo...
- **[BaaRai/ARTEX](https://github.com/BaaRai/ARTEX)** `2.84` — 近期每天 839.02 星 · 37,027 星
  <br>ARTEX：AI 自主渗透测试系统。自托管、不绑定特定模型、发现结果有证据支撑。Autumn-27/ARTEX 的社区延续版本，AGP
- **[google-research/harness2](https://github.com/google-research/harness2)** `2.01` — 近期每天 200.61 星 · 24,606 星 · transitive-bullshit 已 star
- **[JuneYaooo/rea-video](https://github.com/JuneYaooo/rea-video)** `2.68` — 每天 508.97 星 · 11,507 星
  <br>逐个镜头逆向任何视频：是实拍的、AI 生成的还是代码写出来的，以及如何重制。拆解结果采用开放的 VIDEO.md 格式。逆向一切视频，逐个镜头看是拍的

### 正在爆发
*两次运行之间测得的增速，至少是其历史平均的两倍*

- **[RinDig/icm-architect](https://github.com/RinDig/icm-architect)** `2.09` — 近期每天 897.06 星 · 是平常的 11.8 倍 · 11,072 星
  <br>Agent skill：把任意流程、想法或问题设计成一个 ICM 工作区（以文件夹结构作为 agent 架构），或者把现有文件夹重构为
- **[BitterSecurity/Decepticon](https://github.com/BitterSecurity/Decepticon)** `2.74` — 近期每天 690.56 星 · 是平常的 35.58 倍 · 10,730 星 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>面向红队的自主黑客 Agent
- **[zhouxiaoka/autoclip](https://github.com/zhouxiaoka/autoclip)** `2.45` — 近期每天 655.13 星 · 是平常的 14.96 倍 · 22,627 星
  <br>AutoClip｜开源的 OpusClip 替代品——本地优先的 AI 剪辑工具与 MCP server，零订阅。一个链接，一键出片。开源 AI 视频剪辑桌面工具，将播客、访谈、课程等长视频自动剪成短视
- **[PurpleDoubleD/locally-uncensored](https://github.com/PurpleDoubleD/locally-uncensored)** `3.18` — 近期每天 582.42 星 · 是平常的 19.97 倍 · 7,621 星 · 2 个来源共同提到
  <br>一体化的桌面本地 AI 工作室：聊天、图像和视频生成以及 coding agent，集成在一个免费开源的应用里。支持 Windows 和 Linux。

### 多个来源共同提到
*多个来源独立印证是这里最强的信号*

- **[Niko1221/Strata](https://github.com/Niko1221/Strata)** `4.16` — 近期每天 1472.49 星 · 60,028 星 · lencx, steipete 已 star · 2 个来源共同提到
  <br>在任意消费级硬件上运行大型 AI 模型：Windows / Linux / Mac 一键安装。Strata 推理引擎支持所有 Intel、AMD、Nvidia 和 Apple
- **[debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio)** `4.06` — 近期每天 301.12 星 · 125,771 星 · transitive-bullshit 已 star · 3 个来源共同提到
  <br>VoiceStudio 是开源、完全本地运行的 ElevenLabs 替代品——声音克隆、声音设计、视频配音、听写、转录和有声书
- **[openai/mcpfs](https://github.com/openai/mcpfs)** `3.81` — 近期每天 274.55 星 · 3,713 星 · HN 135 分 · simonw, transitive-bullshit 已 star · 2 个来源共同提到
  <br>MCP 文件系统工具
- **[malisper/pgrust](https://github.com/malisper/pgrust)** `3.69` — 近期每天 28.38 星 · 6,418 星 · transitive-bullshit 已 star · 3 个来源共同提到
  <br>用 Rust 重写的 Postgres，现已比 Postgres 和 Clickhouse 更快

### 来自你的关注列表
*你选择借鉴其眼光的工程师*

- **[egoist/mygo](https://github.com/egoist/mygo)** `3.65` — 近期每天 118.4 星 · 8,147 星 · Yidadaa 已 star · 2 个来源共同提到
  <br>用 Go 开发使用原生 UI 或 Web 前端的桌面应用
- **[Lakr233/vphone-cli](https://github.com/Lakr233/vphone-cli)** `3.56` — 近期每天 21.44 星 · 17,376 星 · steipete 已 star · 2 个来源共同提到
  <br>在 Apple Silicon Mac 上运行虚拟 iPhone。
- **[RunanywhereAI/trnrt](https://github.com/RunanywhereAI/trnrt)** `3.55` — 近期每天 0.93 星 · 1,662 星 · HN 54 分 · yoheinakajima 已 star · 3 个来源共同提到
  <br>面向 AWS Trainium 的开放 LLM 推理引擎：NKI megakernel、1M token 上下文、兼容 OpenAI 的 API。由 RunAnywhere 出品。
- **[antirez/ds4](https://github.com/antirez/ds4)** `3.55` — 近期每天 10.02 星 · 24,577 星 · antirez 正在开发 · 2 个来源共同提到
  <br>支持 Metal、CUDA 和 ROCm 的 DeepSeek 4 Flash 与 PRO 本地推理引擎

### 尚无人实现的论文
*已核实：Hugging Face 和 GitHub 上都没有代码。空白本身就是项目*

- **[探测“意识”心智：视觉-语言模型中的选择性访问与全局工作空间](http://arxiv.org/abs/2611.26590v1)** `2.36` — Hugging Face 41 赞 · 2 个来源共同提到 · cs.AI · 未找到代码
  <br>视觉-语言模型（VLM）融合视觉与文本信息，但其输出无法揭示内部的概念表征。全局工作

</details>

---

## 排名信号

### MCP 与工具接入  (12)

- **4.68** [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta) — 热度 +1.00, 个人作品 +0.90, 关注列表 +0.81
- **3.98** [wrong-nebula/forma](https://github.com/wrong-nebula/forma) — 热度 +1.00, 个人作品 +0.90, 关注列表 +0.81
- **3.81** [openai/mcpfs](https://github.com/openai/mcpfs) — 关注列表 +1.26, 热度 +0.96, 多源印证 +0.70  |  已出现过 -0.06
- **3.79** [xerj-org/xerj](https://github.com/xerj-org/xerj) — 兴趣匹配 +1.01, 热度 +0.98, 个人作品 +0.90  |  已出现过 -0.18
- **3.28** [gary23w/f-ck_data_brokers](https://github.com/gary23w/f-ck_data_brokers) — 个人作品 +0.90, 热度 +0.90, 多源印证 +0.70  |  已出现过 -0.06, 技术浅 -0.15
- **3.18** [elie222/rakazo](https://github.com/elie222/rakazo) — 个人作品 +0.90, 热度 +0.87, 兴趣匹配 +0.72  |  已出现过 -0.18
- **3.17** [Thysrael/Horizon](https://github.com/Thysrael/Horizon) — 个人作品 +0.90, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.12, 技术浅 -0.15
- **3.14** [kgoedecke/doop](https://github.com/kgoedecke/doop) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.67
- **3.12** [liebridunin1973/meshmuse](https://github.com/liebridunin1973/meshmuse) — 热度 +0.97, 个人作品 +0.90, 新鲜度 +0.66
- **3.11** [marclou/mailcheap](https://github.com/marclou/mailcheap) — 个人作品 +0.90, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.18, 技术浅 -0.15
- **3.10** [ysunyang4/Nexus](https://github.com/ysunyang4/Nexus) — 兴趣匹配 +0.98, 个人作品 +0.90, 热度 +0.81  |  技术浅 -0.15
- **2.81** [t8y2/dbx](https://github.com/t8y2/dbx) — 个人作品 +0.90, 热度 +0.88, 多源印证 +0.70  |  已出现过 -0.30

### 桌面与界面  (2)

- **4.43** [ARahim3/DigUp](https://github.com/ARahim3/DigUp) — 关注列表 +1.26, 多源印证 +1.05, 个人作品 +0.90  |  已出现过 -0.18
- **3.65** [egoist/mygo](https://github.com/egoist/mygo) — 个人作品 +0.90, 热度 +0.89, 关注列表 +0.81  |  已出现过 -0.12

### 语音  (5)

- **4.41** [ddalcu/mlx-serve](https://github.com/ddalcu/mlx-serve) — 多源印证 +1.05, 兴趣匹配 +0.91, 个人作品 +0.90  |  已出现过 -0.30
- **4.07** [FrigadeHQ/yogurt](https://github.com/FrigadeHQ/yogurt) — 个人作品 +0.90, 热度 +0.84, 关注列表 +0.81  |  已出现过 -0.12
- **4.06** [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio) — 多源印证 +1.05, 热度 +0.96, 个人作品 +0.90  |  已成名 -0.50, 已出现过 -0.24
- **3.22** [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) — 热度 +0.96, 个人作品 +0.90, 多源印证 +0.70  |  已出现过 -0.18
- **2.84** [christos-antono/NPCTalk](https://github.com/christos-antono/NPCTalk) — 个人作品 +0.90, 兴趣匹配 +0.89, 关注列表 +0.81  |  已出现过 -0.06, 技术浅 -0.15

### 小模型创新  (3)

- **4.22** [jaredpalmer/kev](https://github.com/jaredpalmer/kev) — 多源印证 +1.05, 个人作品 +0.90, 热度 +0.85  |  已出现过 -0.30
- **3.09** [OmniJev/Flide](https://github.com/OmniJev/Flide) — 个人作品 +0.90, 多源印证 +0.70, 兴趣匹配 +0.66  |  已出现过 -0.12
- **2.99** [n4ze3m/tiny-voca](https://github.com/n4ze3m/tiny-voca) — 个人作品 +0.90, 多源印证 +0.70, 热度 +0.60  |  已出现过 -0.12

### LLM 推理  (3)

- **4.16** [Niko1221/Strata](https://github.com/Niko1221/Strata) — 关注列表 +1.26, 热度 +1.00, 个人作品 +0.90  |  已成名 -0.47, 已出现过 -0.18
- **3.55** [RunanywhereAI/trnrt](https://github.com/RunanywhereAI/trnrt) — 多源印证 +1.05, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.12
- **3.55** [antirez/ds4](https://github.com/antirez/ds4) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.70  |  已出现过 -0.30

### Web  (1)

- **3.82** [gulivan/worker755](https://github.com/gulivan/worker755) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.74  |  已出现过 -0.06, 技术浅 -0.15

### 数据库  (1)

- **3.69** [malisper/pgrust](https://github.com/malisper/pgrust) — 多源印证 +1.05, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.30

### AI 安全  (9)

- **3.67** [Asymptote-Labs/agent-beacon](https://github.com/Asymptote-Labs/agent-beacon) — 多源印证 +1.05, 兴趣匹配 +0.98, 热度 +0.85  |  已出现过 -0.30
- **3.40** [NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector) — 兴趣匹配 +1.07, 热度 +0.88, 关注列表 +0.81  |  已出现过 -0.18
- **3.30** [AGGIB/Stroq](https://github.com/AGGIB/Stroq) — 兴趣匹配 +1.25, 个人作品 +0.90, 多源印证 +0.70
- **3.24** [Minglink/dsh-jailbreak-workflow](https://github.com/Minglink/dsh-jailbreak-workflow) — 兴趣匹配 +1.02, 热度 +0.94, 个人作品 +0.90  |  已出现过 -0.06
- **2.96** [1276486/ZERO-X-Bypass-Jailbreak](https://github.com/1276486/ZERO-X-Bypass-Jailbreak) — 热度 +0.94, 个人作品 +0.90, 兴趣匹配 +0.64  |  已出现过 -0.06
- **2.94** [capture0x/redwitness](https://github.com/capture0x/redwitness) — 兴趣匹配 +1.19, 个人作品 +0.90, 新鲜度 +0.57  |  已出现过 -0.06
- **2.93** [qybaihe/bla](https://github.com/qybaihe/bla) — 个人作品 +0.90, 热度 +0.82, 兴趣匹配 +0.79  |  已出现过 -0.12
- **2.84** [BaaRai/ARTEX](https://github.com/BaaRai/ARTEX) — 热度 +0.99, 个人作品 +0.90, 兴趣匹配 +0.61  |  已出现过 -0.06
- **2.74** [BitterSecurity/Decepticon](https://github.com/BitterSecurity/Decepticon) — 热度 +0.99, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.12

### 电脑与浏览器操控  (7)

- **3.43** [pingdotgg/t3code](https://github.com/pingdotgg/t3code) — 关注列表 +1.50, 多源印证 +1.05, 热度 +1.00  |  已成名 -0.50, 已出现过 -0.18
- **3.20** [w01fb0ss/PiBot](https://github.com/w01fb0ss/PiBot) — 兴趣匹配 +1.11, 个人作品 +0.90, 热度 +0.64  |  已出现过 -0.06
- **3.19** [nano-muse/nanoMuse](https://github.com/nano-muse/nanoMuse) — 个人作品 +0.90, 热度 +0.87, 多源印证 +0.70  |  已出现过 -0.18
- **3.14** [milind-soni/OpenMausBot](https://github.com/milind-soni/OpenMausBot) — 热度 +0.93, 个人作品 +0.90, 兴趣匹配 +0.75  |  已出现过 -0.18, 技术浅 -0.15
- **3.06** [iFurySt/open-computer-use](https://github.com/iFurySt/open-computer-use) — 个人作品 +0.90, 兴趣匹配 +0.79, 热度 +0.70  |  已出现过 -0.18
- **3.05** [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) — 热度 +0.88, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.12
- **2.87** [JosssphZhou/poki](https://github.com/JosssphZhou/poki) — 兴趣匹配 +0.98, 个人作品 +0.90, 热度 +0.59  |  已出现过 -0.12

### 编程 Agent  (12)

- **3.42** [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) — 个人作品 +0.90, 热度 +0.87, 关注列表 +0.81  |  已出现过 -0.06
- **3.42** [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) — 多源印证 +1.05, 热度 +0.94, 个人作品 +0.90  |  已成名 -0.50, 已出现过 -0.30, 技术浅 -0.15
- **3.30** [steipete/CodexBar](https://github.com/steipete/CodexBar) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.70  |  已出现过 -0.12, 技术浅 -0.15
- **3.08** [leepokai/Codync](https://github.com/leepokai/Codync) — 个人作品 +0.90, 兴趣匹配 +0.75, 热度 +0.70  |  已出现过 -0.18
- **2.94** [INK-Q/agy-fast](https://github.com/INK-Q/agy-fast) — 热度 +0.95, 个人作品 +0.90, 兴趣匹配 +0.58  |  已出现过 -0.06
- **2.93** [herdrdev/herdr](https://github.com/herdrdev/herdr) — 多源印证 +1.05, 热度 +0.92, 关注列表 +0.81  |  已成名 -0.45, 已出现过 -0.18
- **2.92** [zzet/gortex](https://github.com/zzet/gortex) — 个人作品 +0.90, 热度 +0.85, 多源印证 +0.70  |  已出现过 -0.30
- **2.87** [BytePioneer-AI/codex-host](https://github.com/BytePioneer-AI/codex-host) — 个人作品 +0.90, 热度 +0.70, 多源印证 +0.70
- **2.84** [Agentic 几何感知](http://arxiv.org/abs/2612.06322v1) — 热度 +0.71, 多源印证 +0.70, 新鲜度 +0.62
- **2.84** [expo/exact](https://github.com/expo/exact) — 关注列表 +1.26, 热度 +0.70, 兴趣匹配 +0.39  |  已出现过 -0.12
- **2.80** [google/artemis](https://github.com/google/artemis) — 关注列表 +0.81, 热度 +0.80, 多源印证 +0.70  |  已出现过 -0.12
- **2.78** [carloslfu/slotstream](https://github.com/carloslfu/slotstream) — 个人作品 +0.90, 多源印证 +0.70, 兴趣匹配 +0.56  |  已出现过 -0.30

### Agent 技能与插件  (6)

- **3.38** [tt-a1i/archify](https://github.com/tt-a1i/archify) — 多源印证 +1.05, 热度 +0.99, 个人作品 +0.90  |  已成名 -0.50, 已出现过 -0.30, 技术浅 -0.15
- **3.11** [EL4CTEO/fast-anything](https://github.com/EL4CTEO/fast-anything) — 个人作品 +0.90, 热度 +0.87, 兴趣匹配 +0.68  |  已出现过 -0.06
- **2.95** [MengTo/Skills](https://github.com/MengTo/Skills) — 热度 +0.92, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.06
- **2.82** [mksglu/context-mode](https://github.com/mksglu/context-mode) — 热度 +0.95, 个人作品 +0.90, 多源印证 +0.70  |  已出现过 -0.30
- **2.74** [morluto/rea](https://github.com/morluto/rea) — 热度 +0.99, 个人作品 +0.90, 兴趣匹配 +0.72  |  已成名 -0.50, 已出现过 -0.30
- **2.74** [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) — 关注列表 +1.50, 热度 +0.97, 多源印证 +0.70  |  已成名 -0.50, 已出现过 -0.30

### 科学计算  (2)

- **3.37** [zhojyu/nedo](https://github.com/zhojyu/nedo) — 热度 +0.97, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.06
- **3.25** [scottstts/NeDO-Web-Sim](https://github.com/scottstts/NeDO-Web-Sim) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.73

### 安全  (1)

- **3.24** [google/anneal](https://github.com/google/anneal) — 热度 +0.95, 关注列表 +0.81, 多源印证 +0.70

### AI 图像与视频  (3)

- **3.18** [PurpleDoubleD/locally-uncensored](https://github.com/PurpleDoubleD/locally-uncensored) — 热度 +0.99, 个人作品 +0.90, 兴趣匹配 +0.84  |  已出现过 -0.18, 技术浅 -0.15
- **2.88** [gokayfem/shader-skills](https://github.com/gokayfem/shader-skills) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.59  |  已出现过 -0.12
- **2.85** [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) — 热度 +0.96, 个人作品 +0.90, 多源印证 +0.70  |  已出现过 -0.06, 技术浅 -0.15

### 操作系统内核  (1)

- **3.15** [danielmiessler/LifeOS](https://github.com/danielmiessler/LifeOS) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.70  |  已出现过 -0.06, 技术浅 -0.15

### 模拟器  (1)

- **3.08** [0xjohnnydev/macbox-gdk](https://github.com/0xjohnnydev/macbox-gdk) — 个人作品 +0.90, 关注列表 +0.81, 新鲜度 +0.61  |  已出现过 -0.06

### 机器学习研究  (1)

- **2.85** [RikiyaT/lm_understand-logs](https://github.com/RikiyaT/lm_understand-logs) — 关注列表 +1.26, 个人作品 +0.90, 新鲜度 +0.36  |  已出现过 -0.12

### 图形与媒体  (1)

- **2.79** [transitive-bullshit/my-software-factory](https://github.com/transitive-bullshit/my-software-factory) — 个人作品 +0.90, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.06

### 其他  (9)

- **3.56** [Lakr233/vphone-cli](https://github.com/Lakr233/vphone-cli) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.70  |  已出现过 -0.18
- **3.34** [antfu/sketch-svg-match](https://github.com/antfu/sketch-svg-match) — 个人作品 +0.90, 热度 +0.90, 关注列表 +0.81
- **3.27** [NebuSec/ArtexPot](https://github.com/NebuSec/ArtexPot) — 热度 +0.85, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.06
- **3.10** [os6/nospeaker](https://github.com/os6/nospeaker) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.75  |  已出现过 -0.06
- **3.07** [BurntSushi/jiff](https://github.com/BurntSushi/jiff) — 关注列表 +1.26, 个人作品 +0.90, 多源印证 +0.70  |  已出现过 -0.30
- **3.00** [Gathin23/cleanyourtv](https://github.com/Gathin23/cleanyourtv) — 热度 +0.93, 个人作品 +0.90, 关注列表 +0.81  |  已成名 -0.48, 已出现过 -0.18, 技术浅 -0.15
- **2.91** [Saffsanity/sill](https://github.com/Saffsanity/sill) — 关注列表 +1.26, 个人作品 +0.90, 热度 +0.58  |  已出现过 -0.18
- **2.88** [transitive-bullshit/apple-music-effect](https://github.com/transitive-bullshit/apple-music-effect) — 个人作品 +0.90, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.12, 技术浅 -0.15
- **2.73** [openai/math](https://github.com/openai/math/blob/main/preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/paper.pdf) — 关注列表 +0.81, 多源印证 +0.70, 新鲜度 +0.64  |  已出现过 -0.06

