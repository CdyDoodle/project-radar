# radar 摘要 - 2026-12-25 09:59

`706 本次新增` · `106 AI 基础设施` · `138 AI 应用` · `37 非 AI`

## 本期观察

- **OpenAI 的 Skydive 语音 computer-use agent 现在有了一批开源仿制品。** walidboulanouar/freefall 已达 43,494 star，仍以每天约 1,568 个的速度增长。本期新出现的有 PycKamil/skyfall（2,871 star，用微调的 Gemma 4 E2B 在 Apple Neural Engine 上做规划）、EschatiaLabs/localdive（667 star，在 macOS、Windows 和 Linux 上使用本地模型）、Dardo（HN 96，Freefall 的 Rust 重写版）和 PallavAg/mobile-dive（208 star，同样的思路搬到 iPhone 上）。五个中有四个来自个人账号，本期有七个条目直接提到了 Skydive。
  <br>[walidboulanouar/freefall](https://github.com/walidboulanouar/freefall) · [PycKamil/skyfall](https://github.com/PycKamil/skyfall) · [EschatiaLabs/localdive](https://github.com/EschatiaLabs/localdive) · [Show HN: Dardo, a super fast open source Rust reimplementation of Skydive](https://github.com/manurueda/dardo) · [PallavAg/mobile-dive](https://github.com/PallavAg/mobile-dive)
- **Muse Glimmer 1.5 30B 在一期之内就被做了 ablation、量化和重新打包。** muse-glimmer 标签从此前的 1 项增加到本期的 5 项。OpenUncensored/Muse-Glimmer-1.5-30B-Uncensored（353 likes）通过方向性 ablation 去除拒绝行为，jesdga/Muse-Glimmer-1.5-Basalt（307 likes）是面向 Blackwell GPU 上 Basalt 引擎的模型文件。alesha-pro 的 Strata 包（43 likes）使用 ISTA-DASLab 的 GSQ-RCO GGUF，面向 12 GB 和 16 GB 显卡；sfumato-ai/seppia（1,166 star）则列出该模型可在单张 24 GiB GPU 上以 1M 上下文运行。
  <br>[OpenUncensored/Muse-Glimmer-1.5-30B-Uncensored](https://huggingface.co/OpenUncensored/Muse-Glimmer-1.5-30B-Uncensored) · [jesdga/Muse-Glimmer-1.5-Basalt](https://huggingface.co/jesdga/Muse-Glimmer-1.5-Basalt) · [alesha-pro/Muse-Glimmer-1.5-30B-Uncensored-Strata](https://huggingface.co/alesha-pro/Muse-Glimmer-1.5-30B-Uncensored-Strata) · [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) · [ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF](https://huggingface.co/ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF)
- **各自只针对单一硬件平台打造的推理引擎正在大量涌现。** erfanzar/inferrax（782 star，Show HN 336）是一个个人开发的 Rust + Metal 4.1 引擎，可在 Apple Silicon 上用约 23 GiB 运行 95B 的 MoE 模型。sfumato-ai 发布了两个 C++20/CUDA 引擎：面向 LLM 的 seppia（1,166 star，“zero Python”）和面向 MiniMax-H3 的 tela（3,038 star）；面向 NVIDIA Blackwell 的 jesdga95/basalt 仍在上涨，已达 5,771 star。这只是零星几个项目，而非数量上的整体变化：llm-inference 占比在四期内从 7.1% 降至 5.4%，速度数据均为项目方自报。
  <br>[erfanzar/inferrax](https://github.com/erfanzar/inferrax) · [Show HN: Inferrax – Rust and Metal 4.1 LLM engine running 95B MoE in 23 GiB](https://github.com/erfanzar/inferrex) · [sfumato-ai/tela](https://github.com/sfumato-ai/tela) · [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) · [jesdga95/basalt](https://github.com/jesdga95/basalt)
- **Looped transformer 出现在一个 754B 的旗舰模型、一个 4.8 GB 的模型以及多篇论文中。** GLM-5.4（HN 350 分，HF 839 个 like）被描述为其厂商首个采用 Loop Transformer 架构的旗舰模型，参数量 754B。FermionResearch/Neutrino-2（398 个 like）是一个 26.4B 的循环推理模型，被压缩 10.87 倍至 4.80 GB，在九个 benchmark 上保持 86.97%，而原始模型为 88.01%。Looped Weight-Space Programming、OmegaLoop 和 Polyphase Looped Language Models 是采用同一设计的论文；后两篇在这里只知道标题。
  <br>[GLM-5.4 Weights Released](https://huggingface.co/zai-org/GLM-5.4) · [FermionResearch/Neutrino-2](https://huggingface.co/FermionResearch/Neutrino-2) · [Looped Weight-Space Programming: LLM-Written Transformers for Long Algorithmic Reasoning](http://arxiv.org/abs/2612.41432v1) · [OmegaLoop: Towards Scalable Deep Looping in Language Models](https://arxiv.org/abs/2612.35519) · [Polyphase Looped Language Models](https://arxiv.org/abs/2612.39608)
- **针对 coding agent 的越狱工具包，是上升最快的新 AI 安全仓库。** vunokfertoas/codex-jailbreak 达到 1,576 star，每天增加 413 个；zeeekh35k/deepseek-pojia 达到 563 star，每天增加 310 个。Carm1ne6/jailbreak-every-ai（259 star）用一条命令覆盖 Claude Code、Codex 和 Antigravity；还有一个 Show HN 插件，适用于 Pi、Claude Code 和 OpenCode，遇到拒绝时自动切换，获得 143 分。这四个都是个人账号。第五个账号 Minglink 另有两个越狱仓库，分别为 3,328 和 2,003 star；ai-security 占比在四期内从 1.3% 升至 3.4%。
  <br>[vunokfertoas/codex-jailbreak](https://github.com/vunokfertoas/codex-jailbreak) · [zeeekh35k/deepseek-pojia](https://github.com/zeeekh35k/deepseek-pojia) · [Carm1ne6/jailbreak-every-ai](https://github.com/Carm1ne6/jailbreak-every-ai) · [Show HN: Pi, Claude Code and OpenCode plugin that switches when you hit refusals](https://github.com/day50-dev/unrefuse)
- **小模型占比减半；出现的那几项都与 agent 工作有关。** 自 12-20 那一期以来，small-models 在新条目中的占比从 8.4% 降至 4.1%。冒出来的有：KamilPyc/gemma-4-E2B-skyfall-coreai（178 likes），即驱动 Skyfall 桌面 agent 的 Gemma 4 E2B 微调模型；以及 Sauers/daughter-eim1（187 likes），一个 639K 参数的诗歌模型，由 OpenAI EIM1 报告中的 agent 训练而成。论文方面，WorkX（HF 100）涉及端侧桌面 agent，Agent-Venus（HF 56）涉及小规模模型的安全性。这两个模型来自 Hugging Face 列表，不计入上述占比。
  <br>[KamilPyc/gemma-4-E2B-skyfall-coreai](https://huggingface.co/KamilPyc/gemma-4-E2B-skyfall-coreai) · [Sauers/daughter-eim1](https://huggingface.co/Sauers/daughter-eim1) · [WorkX: A Privacy-first and Cost-efficient AI Assistant](https://arxiv.org/abs/2612.36899) · [Agent-Venus: Advancing the Capability-Safety Frontier in Efficient Agentic Intelligence](https://arxiv.org/abs/2612.39625)

<details open>
<summary><b>值得一看</b></summary>

### 小模型创新
*自己能训练、自己能跑的小模型：决策模型、微型 TTS 与 LLM、蒸馏和从零训练的模型*

- **[jaredpalmer/kev](https://github.com/jaredpalmer/kev)** `4.10` — 近期每天 11.9 星 · 10,978 星 · HN 458 分 · steipete 已 star · 3 个来源共同提到
  <br>基于 Qwen3.5/3.8 构建的类 Jev 决策模型系列，可自行训练和运行
- **[PycKamil/skyfall](https://github.com/PycKamil/skyfall)** `4.10` — 本次新增 · 每天 495.34 星 · 2,871 星 · transitive-bullshit 已 star
  <br>一个本地优先的 macOS computer-use agent，由 Gemma 和 Apple Core AI 驱动。它能理解你的屏幕并提出操作建议，而不把数据发送到
- **[Gradiated/grad](https://github.com/Gradiated/grad)** `3.39` — 近期每天 30.74 星 · 1,683 星 · HN 234 分 · 2 个来源共同提到
  <br>过去六个月里，我们一直在用来自生产环境的匿名化 llm trace 训练小型开放权重模型，它们一直在击败 a
- **[OmniJev/Flide](https://github.com/OmniJev/Flide)** `2.88` — 近期每天 2.58 星 · 635 星 · HN 126 分 · 2 个来源共同提到
  <br>🔥🔥 面向 Jev 风格决策模型的极速推理引擎，比 vLLM 和 SGLang 最高快 9.5 倍
- **[n4ze3m/tiny-voca](https://github.com/n4ze3m/tiny-voca)** `2.68` — 近期每天 3.37 星 · 1,068 星 · Hugging Face 模型 388 赞 · 下载 7,949 次 · 2 个来源共同提到
  <br>一个从零训练的 4.5M 参数双音色英文文本转语音模型
- **[scottstts/NeDO-Web-Sim](https://github.com/scottstts/NeDO-Web-Sim)** `2.57` — 近期每天 5.35 星 · 252 星 · transitive-bullshit 已 star
  <br>一个 3D 形变仿真库，兼容任何 Three.js 项目，基于即插即用的神经仿真引擎 NeDO 构建。

### AI 安全
*提示词注入、越狱、护栏、agent 沙箱、红队测试、对齐、可解释性*

- **[Asymptote-Labs/agent-beacon](https://github.com/Asymptote-Labs/agent-beacon)** `3.66` — 近期每天 7.54 星 · 4,574 星 · transitive-bullshit 已 star · 3 个来源共同提到
  <br>跨 harness、可自我改进的 AI agent 记忆层。加入我们的社区：https://discord.com/invite/zdNChS2fBu
- **[vunokfertoas/codex-jailbreak](https://github.com/vunokfertoas/codex-jailbreak)** `3.30` — 本次新增 · 每天 413.09 星 · 1,576 星
  <br>Codex 破甲（codex jailbreak）：codex 破甲提示词 / 破甲指令 / 破甲 skill，兼容 codex 破甲 github、codex 破限破甲、codex 接入 deepseek 破甲、gpt 破甲、codex jailbreak prompt / guide。
- **[NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector)** `3.27` — 近期每天 100.35 星 · 30,618 星 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>AI agent skills 安全扫描器。检测漏洞、恶意模式、安全风险、prompt injection、数据外泄以及供应
- **[onehumanbeing/esp32-iphone-agent](https://github.com/onehumanbeing/esp32-iphone-agent)** `3.20` — 近期每天 27.17 星 · 6,446 星 · 2 个来源共同提到
  <br>Manina AI：用一块 7 美元的 ESP32 让 AI 模型操作一台真实的 iPhone：AirPlay 当眼睛，USB HID 当双手，任何兼容 OpenAI 的视觉模型均可。不需要 Mac，不需要开发者账
- **[hg552/magpie-armor](https://github.com/hg552/magpie-armor)** `2.95` — 近期每天 39.47 星 · 866 星
  <br>Armor：用于 magpie / OpenCode 的 provider 插件，提供 prompt 加固、拒绝重试和可选的 best-of-N
- **[Minglink/dsh-jailbreak-workflow](https://github.com/Minglink/dsh-jailbreak-workflow)** `2.90` — 近期每天 62.08 星 · 3,328 星
  <br>可视化破甲制作工作流---面向 DeepSeek Harness、Codex、Claude、反重力的可视化软工作流插件：canvas-to-plan-prompt 引擎，搭配 Minglink/dsh-workflows，用于 LL

### 本次新增
*上次没有、这次得分最高的条目*

- **[danielwh2/dormer](https://github.com/danielwh2/dormer)** `4.09` — 本次新增 · 每天 213.67 星 · 375 星 · transitive-bullshit 已 star
  <br>用 Rust 编写的确定性渲染引擎，带 WebKit 视图和面向 macOS 的硬件媒体支持。
- **[PallavAg/mobile-dive](https://github.com/PallavAg/mobile-dive)** `3.36` — 本次新增 · 每天 30.23 星 · 208 星 · transitive-bullshit 已 star
  <br>通过 Skydive 用语音控制你的 iPhone。独立 iOS 应用，支持设备端配对、实时屏幕共享和触控操作。
- **[erfanzar/inferrax](https://github.com/erfanzar/inferrax)** `3.33` — 本次新增 · 每天 281.93 星 · 782 星
  <br>独立开发的 Rust + Metal 4.1 LLM 推理与服务引擎，面向 Apple Silicon——在约 23 GiB RAM 中运行 95B 的 MoE 模型
- **[anthropics/crypto-notes](https://github.com/anthropics/crypto-notes)** `2.95` — 本次新增 · 每天 119.61 星 · 2,634 星 · HN 226 分 · transitive-bullshit 已 star · 2 个来源共同提到

### 个人开发者的 AI 作品
*个人账号下的 AI 项目和 Show HN 发布：一个人能做出什么*

- **[wrong-nebula/sculta](https://github.com/wrong-nebula/sculta)** `4.43` — 近期每天 869.26 星 · 38,200 星 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>一个 1.2 MB 的纯 Rust 3D 建模引擎，面向 AI agent，是 headless Blender 的独立替代方案：B-rep 建模、CLI 和 MCP server
- **[ddalcu/mlx-serve](https://github.com/ddalcu/mlx-serve)** `4.41` — 近期每天 9.32 星 · 2,984 星 · simonw 已 star · 3 个来源共同提到
  <br>面向 Apple Silicon 的原生 LLM 推理服务器。兼容 OpenAI + Anthropic API。无需 Python。Zig 后端，Swift 前端 macOS app，支持聊天、音乐、v
- **[ARahim3/DigUp](https://github.com/ARahim3/DigUp)** `4.34` — 近期每天 16.66 星 · 7,176 星 · ggerganov, transitive-bullshit 已 star · 3 个来源共同提到
  <br>按文件内容搜索你的电脑：照片、PDF、文档、录音、视频和代码。在 Mac、Windows 和 Linux 上本地运行，基于 Goog
- **[lymvista/DeskDive](https://github.com/lymvista/DeskDive)** `4.15` — 近期每天 388.32 星 · 6,313 星 · HN 38 分 · 2 个来源共同提到
  <br>OpenAI Skydive 的原生 Rust 替代品（<= 21 MiB），支持 Linux、macOS 和 Windows。截屏 <6 ms，即时接管，零遥测，支持任意模型 + MCP。
- **[FrigadeHQ/yogurt](https://github.com/FrigadeHQ/yogurt)** `4.12` — 近期每天 43.83 星 · 5,349 星 · HN 307 分 · ggerganov 已 star · 3 个来源共同提到
  <br>留在你电脑本地的私密 AI 会议纪要。无需会议机器人。免费开源，支持 Mac、Windows 和 Linux。Granola、Otter 的替代品
- **[Bndrwe/bob](https://github.com/Bndrwe/bob)** `3.95` — 近期每天 366.9 星 · 4,041 星 · transitive-bullshit 已 star
  <br>面向 AI agent 的 3D 建模、光照与渲染引擎。单个 1.25 MB 文件，无依赖。

### 增长最快
*相对整个语料库的星增速，不含已成名的仓库*

- **[anthropics/rattle](https://github.com/anthropics/rattle)** `3.67` — 近期每天 1717.3 星 · 33,203 星 · HN 807 分 · transitive-bullshit 已 star · 2 个来源共同提到
- **[anomalyco/blood](https://github.com/anomalyco/blood)** `3.73` — 近期每天 1665.14 星 · 是平常的 2.06 倍 · 11,068 星 · HN 623 分 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>一门快得离谱、什么都能构建的语言。
- **[saadkamal/opensky](https://github.com/saadkamal/opensky)** `3.10` — 近期每天 382.97 星 · 8,417 星
  <br>适用于 macOS、Windows 和 Linux 的最佳 OpenAI Skydive 开源替代品。通过 ChatGPT 或 Gemini Live 用语音或文字控制你的桌面，或者
- **[LewisOrton/tailremote](https://github.com/LewisOrton/tailremote)** `2.57` — 近期每天 884.53 星 · 16,677 星
  <br>最快的远程桌面。0.5 MB 原生主机端（macOS · Windows · Linux），超低延迟，丝般顺滑，可通过 Tailscale 和局域网使用。

### 正在爆发
*两次运行之间测得的增速，至少是其历史平均的两倍*

- **[Ray-lea/Argus](https://github.com/Ray-lea/Argus)** `2.28` — 近期每天 1648.88 星 · 是平常的 3.3 倍 · 37,132 星
  <br>现代 Windows 任务管理器 · 一款现代的 Windows 任务管理器，使用 Rust 和 GPUI Kit 构建。
- **[twobirdsfly/Hentai-Park](https://github.com/twobirdsfly/Hentai-Park)** `2.11` — 近期每天 1542.39 星 · 是平常的 5.24 倍 · 20,748 星
  <br>跨平台成人内容聚合客户端：图集、视频、音声、小说与游戏资源，支持聚合搜索、排行榜、阅读播放、订阅追更、离线下载与隐私保护 | Cross-platform adult content client for images, videos, asmr, novels and game resources
- **[Leonxlnx/cinetic](https://github.com/Leonxlnx/cinetic)** `3.88` — 近期每天 1263.34 星 · 是平常的 8.69 倍 · 12,757 星 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>用代码制作电影感发布影片和动效设计，由你的编程 agent 执导。
- **[gelenmedya/rustyfiles](https://github.com/gelenmedya/rustyfiles)** `2.53` — 近期每天 1026.34 星 · 是平常的 2.27 倍 · 21,670 星
  <br>一款适用于 Windows 和 macOS、永不卡死的快速文件管理器：标签页、双窗格、把压缩包当文件夹浏览、Quick Look 风格的预览。A File Explorer and Fi

### 多个来源共同提到
*多个来源独立印证是这里最强的信号*

- **[Niko1221/Strata](https://github.com/Niko1221/Strata)** `3.96` — 近期每天 479.75 星 · 69,156 星 · lencx, steipete 已 star · 2 个来源共同提到
  <br>在任意消费级硬件上运行大型 AI 模型：Windows / Linux / Mac 一键安装。Strata 推理引擎支持所有 Intel、AMD、Nvidia 和 Apple
- **[debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio)** `3.87` — 近期每天 899.61 星 · 135,554 星 · transitive-bullshit 已 star · 3 个来源共同提到
  <br>VoiceStudio 是开源、完全本地运行的 ElevenLabs 替代品——声音克隆、声音设计、视频配音、听写、转录和有声书
- **[antirez/ds4](https://github.com/antirez/ds4)** `3.64` — 近期每天 60.69 星 · 25,290 星 · antirez 正在开发 · 2 个来源共同提到
  <br>支持 Metal、CUDA 和 ROCm 的 DeepSeek 4 Flash 与 PRO 本地推理引擎
- **[gulivan/worker755](https://github.com/gulivan/worker755)** `3.59` — 近期每天 0.2 星 · 269 星 · HN 363 分 · transitive-bullshit 已 star · 2 个来源共同提到
  <br>一款浏览器游戏：一个 AI 经理把你当成了它的 subagent。在 worker755.com 上玩

### 来自你的关注列表
*你选择借鉴其眼光的工程师*

- **[jart/cosmopolitan](https://github.com/jart/cosmopolitan)** `3.59` — 近期每天 12.3 星 · 22,102 星 · lencx 已 star · jart 正在开发 · 2 个来源共同提到
  <br>一次构建、到处运行的 C 库
- **[Lakr233/vphone-cli](https://github.com/Lakr233/vphone-cli)** `3.45` — 近期每天 34.91 星 · 17,704 星 · steipete 已 star · 2 个来源共同提到
  <br>在 Apple Silicon Mac 上运行虚拟 iPhone。
- **[JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman)** `3.41` — 近期每天 181.27 星 · 128,723 星 · simonw 已 star · 3 个来源共同提到
  <br>能用少 token 搞定，何必用多 token。面向 coding agent 的 Skill + 本地代理：回答更短、工具输出更小，所有原始内容均可恢复。
- **[steipete/CodexBar](https://github.com/steipete/CodexBar)** `3.39` — 近期每天 14.98 星 · 23,901 星 · steipete 正在开发 · 2 个来源共同提到
  <br>无需登录即可显示 OpenAI Codex 和 Claude Code 的用量统计。

### 尚无人实现的论文
*已核实：Hugging Face 和 GitHub 上都没有代码。空白本身就是项目*

- **[RSI-Galaxy：面向通用 agent 的 harness 演化、扩展与内化](http://arxiv.org/abs/2612.41368v1)** `2.88` — 本次新增 · Hugging Face 30 赞 · 2 个来源共同提到 · cs.AI · 未找到代码
  <br>长程 LLM agent 在复杂工具使用环境中能否可靠执行，关键取决于其外围的 agent harness——即管
- **[Spec2Repo：评测 coding agent 根据行为规格生成软件的能力](http://arxiv.org/abs/2612.13254v2)** `2.48` — Hugging Face 35 赞 · 2 个来源共同提到 · cs.SE · 未找到代码
  <br>人们越来越期望编码 agent 能从零开始构建软件，依据对程序的自然语言描述工作，并做出每一个 de
- **[FireAnt：面向端侧手机操控的低开销推理与资源高效 Agent](https://arxiv.org/abs/2612.06285)** `2.44` — Hugging Face 18 赞 · 2 个来源共同提到 · cs.AI · 未找到代码
  <br>大多数关于手机自主操控的工作都把效率仅仅当作 agent 设计的问题：缩小或加速策略，同时让环境保持
- **[LingSante-3.1-flash：推进医疗智能的前沿](https://arxiv.org/abs/2612.16318)** `2.12` — Hugging Face 113 赞 · 未找到代码
  <br>我们介绍 LingSante-3.1-flash，一个开放权重的 mixture-of-experts 模型，总参数量为 560B，每个 token 激活 25B 参数，旨在

</details>

---

## 排名信号

### 图形与媒体  (3)

- **4.43** [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta) — 热度 +0.99, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.12
- **3.95** [Bndrwe/bob](https://github.com/Bndrwe/bob) — 热度 +0.97, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.06
- **2.78** [gokayfem/glsl-studies](https://github.com/gokayfem/glsl-studies) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.62  |  已出现过 -0.06

### LLM 推理  (7)

- **4.41** [ddalcu/mlx-serve](https://github.com/ddalcu/mlx-serve) — 多源印证 +1.05, 兴趣匹配 +0.91, 个人作品 +0.90  |  已出现过 -0.30
- **3.96** [Niko1221/Strata](https://github.com/Niko1221/Strata) — 关注列表 +1.26, 热度 +0.98, 个人作品 +0.90  |  已成名 -0.48, 已出现过 -0.30
- **3.64** [antirez/ds4](https://github.com/antirez/ds4) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.80  |  已出现过 -0.30
- **3.36** [RunanywhereAI/trnrt](https://github.com/RunanywhereAI/trnrt) — 多源印证 +1.05, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.24
- **3.33** [erfanzar/inferrax](https://github.com/erfanzar/inferrax) — 热度 +0.96, 个人作品 +0.90, 新鲜度 +0.67
- **2.92** [PurpleDoubleD/locally-uncensored](https://github.com/PurpleDoubleD/locally-uncensored) — 个人作品 +0.90, 热度 +0.85, 兴趣匹配 +0.84  |  已出现过 -0.30, 技术浅 -0.15
- **2.88** [OmniJev/Flide](https://github.com/OmniJev/Flide) — 个人作品 +0.90, 多源印证 +0.70, 兴趣匹配 +0.66  |  已出现过 -0.24

### AI 应用产品  (4)

- **4.34** [ARahim3/DigUp](https://github.com/ARahim3/DigUp) — 关注列表 +1.26, 多源印证 +1.05, 个人作品 +0.90  |  已出现过 -0.30
- **4.12** [FrigadeHQ/yogurt](https://github.com/FrigadeHQ/yogurt) — 多源印证 +1.05, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.24
- **3.59** [gulivan/worker755](https://github.com/gulivan/worker755) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.72  |  已出现过 -0.18, 技术浅 -0.15
- **3.34** [Thysrael/Horizon](https://github.com/Thysrael/Horizon) — 热度 +0.97, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.24, 技术浅 -0.15

### 电脑与浏览器操控  (10)

- **4.15** [lymvista/DeskDive](https://github.com/lymvista/DeskDive) — 热度 +0.97, 个人作品 +0.90, 兴趣匹配 +0.84  |  已出现过 -0.06
- **4.10** [PycKamil/skyfall](https://github.com/PycKamil/skyfall) — 热度 +0.98, 个人作品 +0.90, 关注列表 +0.81
- **4.09** [danielwh2/dormer](https://github.com/danielwh2/dormer) — 热度 +0.94, 个人作品 +0.90, 关注列表 +0.81
- **3.36** [PallavAg/mobile-dive](https://github.com/PallavAg/mobile-dive) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.69
- **3.20** [onehumanbeing/esp32-iphone-agent](https://github.com/onehumanbeing/esp32-iphone-agent) — 个人作品 +0.90, 兴趣匹配 +0.89, 热度 +0.70  |  已出现过 -0.30
- **3.10** [saadkamal/opensky](https://github.com/saadkamal/opensky) — 热度 +0.97, 个人作品 +0.90, 兴趣匹配 +0.66  |  已出现过 -0.06
- **2.97** [walidboulanouar/freefall](https://github.com/walidboulanouar/freefall) — 热度 +1.00, 个人作品 +0.90, 兴趣匹配 +0.86  |  已成名 -0.39, 已出现过 -0.06
- **2.94** [iFurySt/open-computer-use](https://github.com/iFurySt/open-computer-use) — 个人作品 +0.90, 兴趣匹配 +0.79, 热度 +0.70  |  已出现过 -0.30
- **2.88** [milind-soni/OpenMausBot](https://github.com/milind-soni/OpenMausBot) — 个人作品 +0.90, 热度 +0.82, 兴趣匹配 +0.75  |  已出现过 -0.30, 技术浅 -0.15
- **2.77** [google/artemis](https://github.com/google/artemis) — 关注列表 +0.81, 热度 +0.78, 多源印证 +0.70  |  已出现过 -0.12

### 小模型创新  (2)

- **4.10** [jaredpalmer/kev](https://github.com/jaredpalmer/kev) — 多源印证 +1.05, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.30
- **3.39** [Gradiated/grad](https://github.com/Gradiated/grad) — 个人作品 +0.90, 多源印证 +0.70, 热度 +0.70  |  已出现过 -0.06

### Agent 技能与插件  (6)

- **3.88** [Leonxlnx/cinetic](https://github.com/Leonxlnx/cinetic) — 热度 +1.00, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.12
- **3.35** [tt-a1i/archify](https://github.com/tt-a1i/archify) — 多源印证 +1.05, 热度 +0.96, 个人作品 +0.90  |  已成名 -0.50, 已出现过 -0.30, 技术浅 -0.15
- **3.16** [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) — 个人作品 +0.90, 热度 +0.90, 多源印证 +0.70  |  已出现过 -0.30
- **3.03** [danielmiessler/LifeOS](https://github.com/danielmiessler/LifeOS) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.70  |  已出现过 -0.18, 技术浅 -0.15
- **2.89** [MengTo/Skills](https://github.com/MengTo/Skills) — 热度 +0.98, 个人作品 +0.90, 关注列表 +0.81  |  已出现过 -0.18
- **2.86** [arjun988/blender-skills](https://github.com/arjun988/blender-skills) — 热度 +0.92, 个人作品 +0.90, 多源印证 +0.70  |  已出现过 -0.18

### 语音  (3)

- **3.87** [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio) — 多源印证 +1.05, 热度 +0.99, 个人作品 +0.90  |  已成名 -0.50, 已出现过 -0.30, 技术浅 -0.15
- **3.25** [anomalyco/hex](https://github.com/anomalyco/hex) — 关注列表 +1.26, 热度 +0.89, 多源印证 +0.70  |  已出现过 -0.30
- **2.99** [codeWithNitish01/OpenUltron](https://github.com/codeWithNitish01/OpenUltron) — 热度 +0.97, 个人作品 +0.90, 兴趣匹配 +0.65  |  已出现过 -0.06

### 编译器与语言  (3)

- **3.73** [anomalyco/blood](https://github.com/anomalyco/blood) — 热度 +1.00, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.06
- **3.67** [anthropics/rattle](https://github.com/anthropics/rattle) — 热度 +1.00, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.06
- **3.59** [jart/cosmopolitan](https://github.com/jart/cosmopolitan) — 关注列表 +1.26, 个人作品 +0.90, 多源印证 +0.70  |  已出现过 -0.12

### 编程 Agent  (9)

- **3.66** [Asymptote-Labs/agent-beacon](https://github.com/Asymptote-Labs/agent-beacon) — 多源印证 +1.05, 兴趣匹配 +0.98, 热度 +0.85  |  已出现过 -0.30
- **3.41** [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) — 多源印证 +1.05, 热度 +0.93, 个人作品 +0.90  |  已成名 -0.50, 已出现过 -0.30, 技术浅 -0.15
- **3.39** [steipete/CodexBar](https://github.com/steipete/CodexBar) — 个人作品 +0.90, 热度 +0.85, 关注列表 +0.81  |  已出现过 -0.18, 技术浅 -0.15
- **3.31** [pingdotgg/t3code](https://github.com/pingdotgg/t3code) — 关注列表 +1.50, 多源印证 +1.05, 热度 +0.99  |  已成名 -0.50, 已出现过 -0.30
- **3.09** [erkamyaman/sleepytoken](https://github.com/erkamyaman/sleepytoken) — 个人作品 +0.90, 热度 +0.84, 兴趣匹配 +0.69  |  已出现过 -0.06
- **3.05** [1jehuang/jcode](https://github.com/1jehuang/jcode) — 热度 +0.94, 个人作品 +0.90, 多源印证 +0.70  |  已出现过 -0.30
- **2.96** [leepokai/Codync](https://github.com/leepokai/Codync) — 个人作品 +0.90, 兴趣匹配 +0.75, 热度 +0.70  |  已出现过 -0.30
- **2.92** [NVlabs/nanolize](https://github.com/NVlabs/nanolize) — 热度 +0.90, 关注列表 +0.81, 兴趣匹配 +0.64
- **2.79** [EL4CTEO/fast-anything](https://github.com/EL4CTEO/fast-anything) — 个人作品 +0.90, 热度 +0.77, 兴趣匹配 +0.68  |  已出现过 -0.18

### 虚拟化  (1)

- **3.45** [Lakr233/vphone-cli](https://github.com/Lakr233/vphone-cli) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.72  |  已出现过 -0.30

### 数据库  (2)

- **3.38** [xerj-org/xerj](https://github.com/xerj-org/xerj) — 兴趣匹配 +1.01, 个人作品 +0.90, 热度 +0.70  |  已出现过 -0.30
- **2.81** [t8y2/dbx](https://github.com/t8y2/dbx) — 个人作品 +0.90, 热度 +0.88, 多源印证 +0.70  |  已出现过 -0.30

### 桌面与界面  (2)

- **3.35** [egoist/mygo](https://github.com/egoist/mygo) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.75  |  已出现过 -0.24
- **2.80** [DayuanJiang/PecoFence](https://github.com/DayuanJiang/PecoFence) — 个人作品 +0.90, 热度 +0.85, 多源印证 +0.70  |  已出现过 -0.06

### AI 安全  (6)

- **3.30** [vunokfertoas/codex-jailbreak](https://github.com/vunokfertoas/codex-jailbreak) — 热度 +0.97, 个人作品 +0.90, 兴趣匹配 +0.70
- **3.27** [NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector) — 兴趣匹配 +1.07, 热度 +0.87, 关注列表 +0.81  |  已出现过 -0.30
- **2.95** [hg552/magpie-armor](https://github.com/hg552/magpie-armor) — 个人作品 +0.90, 兴趣匹配 +0.79, 热度 +0.74  |  已出现过 -0.06
- **2.90** [Minglink/dsh-jailbreak-workflow](https://github.com/Minglink/dsh-jailbreak-workflow) — 兴趣匹配 +1.02, 个人作品 +0.90, 热度 +0.80  |  已出现过 -0.18
- **2.86** [zeeekh35k/deepseek-pojia](https://github.com/zeeekh35k/deepseek-pojia) — 热度 +0.96, 个人作品 +0.90, 新鲜度 +0.68
- **2.79** [NebuSec/ArtexPot](https://github.com/NebuSec/ArtexPot) — 关注列表 +0.81, 多源印证 +0.70, 热度 +0.61  |  已出现过 -0.18

### AI 智能体  (6)

- **3.25** [netease-youdao/LobsterAI](https://github.com/netease-youdao/LobsterAI) — 兴趣匹配 +1.08, 个人作品 +0.90, 热度 +0.74  |  已出现过 -0.30
- **3.08** [w01fb0ss/PiBot](https://github.com/w01fb0ss/PiBot) — 兴趣匹配 +1.11, 个人作品 +0.90, 热度 +0.62  |  已出现过 -0.06
- **3.00** [elie222/rakazo](https://github.com/elie222/rakazo) — 个人作品 +0.90, 热度 +0.84, 兴趣匹配 +0.72  |  已出现过 -0.30
- **2.91** [nano-muse/nanoMuse](https://github.com/nano-muse/nanoMuse) — 个人作品 +0.90, 热度 +0.75, 多源印证 +0.70  |  已出现过 -0.30
- **2.88** [RSI-Galaxy：面向通用 agent 的 harness 演化、扩展与内化](http://arxiv.org/abs/2612.41368v1) — 多源印证 +0.70, 新鲜度 +0.69, 热度 +0.62
- **2.81** [yungSNAT/reformed-agent](https://github.com/yungSNAT/reformed-agent) — 个人作品 +0.90, 热度 +0.78, 兴趣匹配 +0.65  |  已出现过 -0.06

### MCP 与工具接入  (1)

- **3.23** [openai/mcpfs](https://github.com/openai/mcpfs) — 关注列表 +1.26, 多源印证 +0.70, 热度 +0.62  |  已出现过 -0.18

### Web  (2)

- **3.20** [antfu/sketch-svg-match](https://github.com/antfu/sketch-svg-match) — 个人作品 +0.90, 热度 +0.89, 关注列表 +0.81
- **2.77** [strelov1/freehire](https://github.com/strelov1/freehire) — 个人作品 +0.90, 热度 +0.70, 多源印证 +0.70  |  已出现过 -0.06

### 安全  (3)

- **3.10** [gary23w/f-ck_data_brokers](https://github.com/gary23w/f-ck_data_brokers) — 热度 +0.92, 个人作品 +0.90, 多源印证 +0.70  |  已出现过 -0.18, 技术浅 -0.15
- **2.96** [ds-kimi/keytremor](https://github.com/ds-kimi/keytremor) — 个人作品 +0.90, 关注列表 +0.81, 新鲜度 +0.59  |  已出现过 -0.06
- **2.82** [khang99kl/ai-pentest](https://github.com/khang99kl/ai-pentest) — 热度 +0.96, 个人作品 +0.90, 新鲜度 +0.66

### 数据工程  (2)

- **2.98** [weavon/weavon](https://github.com/weavon/weavon) — 个人作品 +0.90, 热度 +0.70, 多源印证 +0.70  |  已出现过 -0.18
- **2.97** [gogoymh/ontology-anything](https://github.com/gogoymh/ontology-anything) — 个人作品 +0.90, 热度 +0.85, 兴趣匹配 +0.59  |  已出现过 -0.06

### 自托管与本地优先  (1)

- **2.93** [marclou/mailcheap](https://github.com/marclou/mailcheap) — 个人作品 +0.90, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.30, 技术浅 -0.15

### 开发工具  (1)

- **2.90** [BurntSushi/jiff](https://github.com/BurntSushi/jiff) — 关注列表 +1.26, 个人作品 +0.90, 多源印证 +0.70  |  已出现过 -0.30

### 科学计算  (1)

- **2.89** [zhojyu/nedo](https://github.com/zhojyu/nedo) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.72  |  已出现过 -0.18

### 机器学习研究  (1)

- **2.77** [基于 SubtleLens 的 Agentic 行为感知：为二人互动中的非语言变化演化 Harness](http://arxiv.org/abs/2612.29005v1) — 多源印证 +0.70, 热度 +0.67, 新鲜度 +0.62

### 其他  (4)

- **3.17** [Project-ELYX/ATor](https://github.com/Project-ELYX/ATor) — 个人作品 +0.90, 关注列表 +0.81, 热度 +0.74  |  已出现过 -0.06
- **3.08** [transitive-bullshit/gta-6-after-hours](https://github.com/transitive-bullshit/gta-6-after-hours) — 个人作品 +0.90, 关注列表 +0.81, 多源印证 +0.70  |  已出现过 -0.06
- **2.95** [anthropics/crypto-notes](https://github.com/anthropics/crypto-notes) — 热度 +0.89, 关注列表 +0.81, 多源印证 +0.70
- **2.83** [Gathin23/cleanyourtv](https://github.com/Gathin23/cleanyourtv) — 热度 +0.94, 个人作品 +0.90, 关注列表 +0.81  |  已成名 -0.48, 已出现过 -0.30, 技术浅 -0.15

