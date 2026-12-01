# Changelog 更新日志

All notable changes will be recorded here. 所有更新都会记录在这里。

## 0.6.35 (2026-12-01) 按 Bug 小本子修 46 项 + 随包 Python runtime
根据 F:\银狼\Bug小本子.md（另一 Agent 全量通读后的清单）逐条修复 H1-H9 / M1-M17 / L1-L13 / C1-C7：
- H1 配置旧快照整份覆盖：settings._collect / pet.set_size / _toggle_follow 改为先 config.load() 再只改自己的键，删 _chosen_character
- H2 插件调用卡主线程：pet._try_plugin / app._demo_plugin 改 threading.Thread + after(0,...) 回主线程
- H3 键盘钩子关不掉：新增 UnhookWindowsHookEx 卸载函数，关闭功能时真卸载并改说明文案
- H4 切角色失败定格：reload_character 保存旧 anim/config，失败回滚 + 重建菜单，开头复位 _action_live
- H5 插件只拿原文：pet._plugin_args 按 id 提取 action/content/emotion/timezone/ocr；各插件同时兼容顶层与 args 字段
- H6 提醒不定时检查：pet 加 60s 轮询，后台线程问 reminder.check，due_reminders 弹气泡
- H7 exe 找不到素材：plugins_engine._call 注入 SILVERWOLF_APP_DIR=sys._MEIPASS / app_dir
- H8 AI content:null 静默死：ai_client 非字符串抛 AIError，_chat_worker except Exception 兜底
- H9 配置损坏启动崩：config.load 捕获 Exception + 坏文件改 .bak + 非 dict 退默认；save 用 .tmp + os.replace 原子写
- M1 切主题边角旧色：_build_edge 给 grip/strip 重上色；M2 重建前 stash chat_log 和设置表单再回填
- M3 滚轮只在空白处：ScrollablePage Enter→bind_all / Leave→unbind_all；M8 切角色按 anim 键重建动作菜单
- M4 假动作/循环不停：pet-actions ACTIONS 只留真实状态 + 宿主 after 回 idle；M5 关键词收紧（陪陪我/今日总结/打盹）
- M6 三插件统一读 config.json.character；M7 角色插件去掉单字「选/用」
- M9 设置窗可缩放 + 限高；M10 提示改「已启用，现在就能用」；M11 bob 可取消；M12 切角色复位 _action_live
- M13 主窗/桌宠拖出屏幕：标题栏拖动边界 + ensure_on_screen；M14 引擎超时 30s + 天气坐标缓存
- M15 OCR 默认 chi_sim+eng；M16 clock 内置城市时区/UTC 偏移兜底；M17 FocusIn 判断 event.widget is root
- L1 无 idle 用首状态顶替；L2 move_to 清 _goto_job；L3 interop 二进制偏移 + 4MiB 滚动
- L4 updater.check 返回 (info,error) CheckResult 兼容旧调用，settings 显式解包；L5 base_url 端点去重
- L6 无 Pillow 缺图兜底；L7 各处 wraplength 跟随宽度；L8 气泡随跑动 + 用 char_name
- L9 先显示后标记 + except 写日志；L10 自定义厂商不清空地址；L11 export_petpack 版本动态读 + 真 LICENSE
- L12 bat 排除 WindowsApps 假 Python；L13 _foreground_exe 设 ctypes restype
- C1 删未用导入；C2 清 pet.py 死代码；C3 公开版中文注释改英文；C4 .gitignore 注释；C5 新增 test_config.py
- 随包 runtime：官方 embeddable Python 3.13.17 放 runtime/，仅系统无 Python 时兜底，老用户行为零变化
- check_mirror → ALL_EQUIVALENT（13 模块）；unittest → 18 tests OK；插件 E2E 10/10；fulltest 14/14
- 交接文档更新到 v0.6.35；C6 中文注释镜像翻译落差已在文档中告知用户

## 0.6.34 (2026-12-01) 修保存密钥后状态牌不刷新
- 现象：设置页填好 base_url / api_key / model 点保存，聊天正常，
  但主页状态牌仍显示「AI 未接线 · 去设置」
- 根因：_refresh_status() 只在 show_page('home') 和 attach_pet 时调用，
  SettingsPanel._save() 保存配置后没有触发重新读取
- settings.SettingsPanel / SettingsWindow 增加 on_saved 回调；
  _save() 末尾调用；app 主界面面板与 pet 右键独立设置窗口分别接入
  app._refresh_status，保存后状态牌即时更新
- plugins_engine._python_exe 增加最后兜底：exe 旁 runtime/python.exe（发布包自带
  官方 embeddable Python 3.13.17，约 40MB）。仅在系统无可用 Python 时启用——
  已装 Python 的用户行为完全不变（优先系统解释器，第三方库不受影响）。
  11 个插件用 runtime 实测 hello/ask 全通过（screen 缺 mss/Pillow 时按设计降级提示）
- 验证：Tk 实测保存前「AI 未接线」→ 保存后「AI 就绪 · deepseek-chat」，
  回调在 pet 上正确挂载；check_mirror → ALL_EQUIVALENT

## 0.6.33 (2026-11-27) 修插件误认 Windows 商店假 Python
- plugins_engine._python_exe：Windows 的 App Execution Alias（%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe）
  只是跳转微软商店的占位符，shutil.which 会命中它，导致插件 stderr 报
  "Python was not found; run without arguments to install from the Microsoft Store..."
- 新增 _is_store_stub() 跳过 WindowsApps 路径；新增 _works() 对每个候选实际跑 `-c print(1)` 验证；
  结果缓存 _PY_EXE_CACHE 避免重复探测；全部不可用时返回 "" 走既有中文提示
- check_mirror → ALL_EQUIVALENT（plugins_engine.py 已纳入比对清单）

## 0.6.32 (2026-11-26) 修开心版混入冷淡帧 + 打包版插件解释器
- assets/stand 的 idle_03/idle_28/turn_right_06/turn_left_06 被冷淡版同名片污染（MAE 0.04~0.39），
  从 v0.6.30 发布 exe 内嵌素材解出干净开心版恢复；删除未被 frames.json 引用的孤儿 idle_31/32（冷淡脸）
- plugins_engine._python_exe：frozen 模式下 sys.executable 是桌宠 exe 不是 Python，
  旧逻辑拿它跑插件=再开一个桌宠窗口、stdin 无应答→全部超时；改为 PATH/常见安装位找真 Python，
  找不到时返回明确错误提示（装 Python 或插件提供 command/exe）
- check_mirror → ALL_EQUIVALENT

## 0.6.31 (2026-11-25) 右跑镜像重建 + 公告黑块 + 坏角色兜底
- 冷淡版右跑 18 帧全部用左跑对应帧水平镜像重建（run_right_i = mirror(run_left_i) 逐像素相等），
  解决「右跑素材没抠干净、与左跑不对称」
- 修公告页黑块：ui.py Card 非 stretch 也监听 <Configure> 重绘，body 宽度跟随布局宽度，
  长公告卡片铺满整行不再露底（560~1300px 窗宽实测正常）
- 修跑步朝向：pet.py 竖直拖动不再切左右（dy>0→run_right 的旧判向删除，沿用 _last_face 水平朝向），
  _face_travel / _tick_anim 两处 + set_anim_state 同步；FLIP_MIN_PX 微抖不再翻转
- 角色页 0 帧角色显示「不可切换」；_switch_character 先数帧、0 帧拒绝且不写配置
- pet.py _open_fallback：主图/高清图缺失时回退默认立绘 → 1x1 透明图，坏配置不再启动崩溃
  （实测 character=silver_wolf_lv999 坏配置可正常启动，sprite 134x200）
- check_mirror → ALL_EQUIVALENT

## 0.6.30 (2026-11-24) 即时切换角色 + 修待机半垂眼
- 切换角色立刻生效：之前点「切换」只保存配置、要重启才换，现在当场切换
  （pet.py reload_character + app.py _switch_character，用 _anim_gen 代际计数让旧动画链自动退出）
- 修「停下时表情突然变冷淡」：待机动画开头两帧眼睛半垂，每次停下从第一帧播会先冷一下；
  把这两帧挪到循环末尾当一次自然眨眼
- check_mirror → ALL_EQUIVALENT

## 0.6.29 (2026-11-24) 冷淡素材重新抠图
- 冷淡版 86 帧全部重抠：白边 0、脚底对齐 210、水平中心 95、画布 190×216

## 0.6.28 (2026-11-24) 冷淡角色不再借开心脸
- 删除借用逻辑 _borrow_missing_states：冷淡角色只用自己有的 5 个动作，
  缺的 6 个动作（挥手/打盹/伸懒腰/吃棒棒糖/敲键盘/玩掌机）点了不响应，不再突然变开心脸

## 0.6.27 (2026-11-24) 修 turn 帧污染 + 素材彻底隔离
- 严重事故：v0.6.26 把冷淡帧写进了开心版的 assets/stand/turn_*，普通银狼转身时突然变冷淡脸；
  从备份恢复并彻底分离两套素材（开心 assets/stand，冷淡 characters/silver_wolf_cold/stand）
- 打包时把 characters 目录一起带进 exe，冷淡角色才能在角色页显示
- 修正反馈邮箱（多打了一个 a → dafeiyutanchi@qq.com）、删除废弃旧素材目录
- LIMITATIONS / PROTOCOL / TERMS 落款版本改 v0.6.27

## 0.6.26 (2026-11-24) 冷淡角色 + 修两个空白 bug
- 新增角色「银狼（冷淡）」：半垂眼、86 帧（待机含 5 次眨眼 / 转身左右各 9 / 跑步左右各 18）
- 修公告页、角色页打开空白：Card(stretch=True) 在 ScrollablePage 里塌成 1px，改用非 stretch
- 修加新角色时代码插入位置错误导致启动闪退

## 0.6.25 (2026-11-24) 边缘拉伸 + 反馈邮箱
- 无边框窗口加三条隐形拉伸边（左/右/下），像普通窗口那样拖边缘即可缩放
- 修滚动条被右侧拉伸条盖住：_sync_edge_strips 在有滚动条时隐藏右侧条
- 右键菜单加「意见反馈（作者邮箱）」→ dafeiyutanchi@qq.com

## 0.6.24 (2026-11-23) 插件系统 + 插件市场

第三方反馈之后最大的一个功能更新。目标是把项目从"一个人的桌宠"
变成"别人能兼容我、我也能兼容别人"的开放生态。

### 新增：插件引擎（plugins_engine.py）
- 插件是独立子进程，stdin/stdout 每行一个 JSON 通信
- ask / reply / hello 三种消息
- 15 秒超时保护，插件卡死不会拖垮桌宠
- 支持 plugin.json 里的 command 字段 → 任何语言都能写插件
- frozen 模式下 app_dir() 刻意用 sys.executable 而非 _MEIPASS，
  保证插件目录在 exe 旁边、用户可编辑

### 新增：插件市场页
- 导航加「插件」页，列出 plugins/ 下所有插件
- 每个插件能启用/关闭、能「试一下」立即演示
- 启用状态存在 config 的 plugins_enabled 列表

### 新增：聊天调用插件
- pet.py 里加 _try_plugin()，聊天时先做关键词匹配
- 命中已启用插件就直接返回插件回答，不走 AI、不联网
- 插件失败时明确告诉用户"插件没成功"，不静默降级成 AI 的泛泛回答

### 随包插件
- clock：零依赖示例，问"现在几点"直接答
- weather：和风天气模板（国内服务，免费，避免需要外卡的 OpenWeatherMap）

### 文档
- 插件开发说明.md：给大一计算机学生看的中文教程，
  含英文词注音、三条踩坑规矩、跟 MCP 的关系说明

### 验证
- 报时插件端到端通过；聊天触发通过；开关持久化通过
- frozen 路径测试 PASS：插件目录指向 exe 旁边
- check_mirror → ALL_EQUIVALENT

### 踩坑
- 镜像同步时 builders 字典是三行写法，两行替换模板没匹配上，
  导致等价性检查失败——发版前一定要跑 check_mirror

## 0.6.23 (2026-11-23) 公告文案重写

- 公告栏的文案全部重写：之前是「新增/修复 + 条目」的版本日志语气，现在改成第一人称，
  说清楚**为什么**改、**哪些建议没做以及为什么**、有些坑直接认
- 每个版本加了副标题（如「这次的」「立绘又抠了一遍」「她倒着跑了」），折叠时也能看出这版讲了什么
- 清掉公告里夹着的英文词（dumped 等），中文用户不用猜
- 顺带把 v0.6.22 里没写清楚的取舍原因补上了（API 密钥不加密、钩子不换轮询、DPI 暂不做）

## 0.6.22 (2026-11-23) 窗口可缩放 + 页面可滚动

回应第三方反馈的第一条（界面尺寸与缩放）。这一版只做两件事，交互保持原样。

### 新增：resize 手柄
- 右下角新增 `ResizeGrip`，拖动即可改变窗口大小（之前 `overrideredirect` 去掉了系统边框，
  窗口大小完全固定）
- 手柄画成三道小斜线，悬停变色，光标是标准的拉伸箭头
- 拖动后窗口不会被内容高度自动改回去（新增 `_user_sized` 标志）
- 最小尺寸 560×420（原 760×560）

### 新增：页面滚动
- 新增 `ScrollablePage`：内容放进 Canvas，溢出时右侧出现滚动条，鼠标滚轮可滚
- 解决小屏幕（1366×768）或字体放大时页面底部被裁掉且无法到达的问题
- 内容放得下时滚动条自动隐藏，不浪费空间
- 切页时滚动位置复位到顶部
- 滚动条宽度从内容宽度里扣除，避免冒出横向滚动条

### 实现要点
- 滚动条的显隐用数值判断（`first > 0.001 or last < 0.999`）而不是 `winfo_ismapped()`：
  pack 控件不会立刻映射，要等事件循环，用可见性判断会慢一拍导致滚动条永远不出现
- `_fit_window` 改测滚动区内部内容高度，而不是滚动区本身

### 修复的踩坑
- Tk 不认 `nwse-resize` 光标名，Windows 上要用 `size_ne_sw`
- `root` 是 Tk 根窗口，没有 `root` 属性；`winfo_minwidth()` 也不存在

### 验证
- 手柄拖动：1200×825 → 850×565 ✓
- 内容溢出时滚动条出现，放得下时不出现 ✓
- 滚轮滚动 yview 0 → 0.239 ✓
- 五个页面在缩小状态下均正常 ✓
- 放大后画布宽 = 内容宽，无横向滚动条 ✓
- `check_mirror.py` → ALL_EQUIVALENT

## 0.6.21 (2026-11-23) 立绘重抠 + 公告栏

### 素材：idle 组 6 帧精修
- 186 帧重新抠图，其中 idle 组的 6 帧做了重点修正
- **idle_18 修正抠过头**：之前把头发边缘误删了 144 像素，这次补回
  （补回内容 43% 是紫灰色调 RGB≈(121,118,160)，即银狼的头发；纯白仅 3px）
- idle_04 / 13 / 14 / 15 / 16 清掉脸颊、衣物上的残留白点
- **逐帧核对眼白安全**：用黄星锚点实测眼睛位置在 y≈88~95，
  这 6 帧的改动距眼睛 35~64px，全部远离眼部

### 新增：公告栏
- 左侧导航多一项「**公告**」，每次更新改了什么，这里写得清清楚楚
- 最新版本默认展开，历史版本折叠成一行，点标题展开
- 公告内容写在程序目录的「**公告.md**」，**改完保存重启即可，不用重新打包**
- exe 里也内置了一份，放 exe 同级的 公告.md 会覆盖它

### 修复
- 文档版本号滞后：README 和「★先看我」一直写着 v0.6.17，实际发的是 v0.6.18。
  新增 `_sync_version.py`，以 app.py 的 VERSION 为唯一来源自动同步。
  只替换「当前版本引用」，README 里的历史功能清单（"v0.6.17 引入 xxx"）保持原样
- 右键菜单新增「关于『跟着我做事』」：说明键盘钩子**只记录按键时间，不记录按键和内容**，
  并给出关闭入口 —— 全局键盘钩子容易触发安全软件告警，事先说清边界比事后解释省事

## 0.6.20 (2026-11-23) 全新重抠素材 + 角色页

### 素材：186 帧全部重做
- `assets/stand` 的 **186 张 PNG 全部重新抠图**（自动规则 + 人工手涂逐帧修）
- 重点解决：角色身上被画住、**没连到画面边缘的封闭背景白洞**，同时**眼白一个像素不动**
- 之前三版自动规则都在挖眼睛：`抠图任务交接文档.md` 把 idle 第 20 帧的两个洞标反了
  （洞 116 被标成背景楔，实际是左眼眼白），已按 y=340 扫描线取证纠正
- 人工手涂合计改 **45 帧、擦除 2085 px**，涂回 0 px（没有擦多又补）
- 规格校验全绿：190×216、alpha 只有 {0,255}、主目录与中文镜像 186/186 逐字节相同、
  `run_left` 与 `flip(run_right)` 18/18 一致、`baseline_y` 仍为 210（站立不会浮空或陷入任务栏）

### 新增：角色页
- 左侧导航多一项「**角色**」，列出所有已加入的角色（不再挤在设置页的一行按钮里）
- 每行显示：当前标记（●/○）、角色名、**磁盘上真实存在的帧数**、切换按钮
- 帧数按磁盘实际文件统计，不读配置声明 —— 素材没做完会老实显示「素材未就位」
- 每次进页面重扫目录，丢一个新角色包进去不用重启就能看到
- 切换只写配置，**重启后生效**（换角色要重载 186 帧 + 重建窗口，中途换会留下半新半旧状态）

### 新增：角色包系统（characters.py）
- 一个角色 = `characters/<id>/` 一个文件夹 + `character.json`，丢进去就能被识别
- 未知 id / 损坏的角色包**自动回落到默认角色**，配置写错也不会让人没有桌宠
- 为「银狼 Lv999」预留了 `characters/silver_wolf_lv999/`，素材就位即可启用

### 修复
- 设置页点「保存」会**把主题、跟随开关、条款状态、更新记录全部抹掉**（只返回 5 个字段，
  其余键丢失）。改为先复制现有配置再覆盖本面板负责的字段
- 修复打包版本号错位：PyInstaller 复用缓存导致 v0.6.19 的 exe 内部仍是 v0.6.18，
  会让用户陷入「一直提示更新、更新完还是旧版」。现在打包一律 `--clean`，
  并从 exe 内解包核对 `VERSION` 后才发布

## 0.6.18 (2026-11-23)

- 修复（重要）：**鼠标转圈时她倒着跑**。真因是朝向只在 _start_goto 里按目标方向算一次就定死，
  一旦进入 `run_left`/`run_right` 就再也不更新 —— 于是整段拖拽保持第一个方向，人往左跑、画还朝右。
  改为 _face_travel()：**每帧按真实位移重新决定朝向**
- 细节：先移动再定朝向（原先在移动前采样，方向反转的首帧会差一帧）；
  跑动中改方向**瞬切**循环（插转身会让她顶着旧朝向继续走）；站立起步仍播**完整转身**（8 帧）
- 细节：加 FLIP_MIN_PX = 6 迟滞，避免光标悬停时 1~2px 抖动导致频繁翻转
- 细节：转身播完后按**当前目标**重新定向，避免沿用转身前选的方向
- 实测：逐帧采样 89 帧，朝向与位移方向一致率 100%（修复前绕圈 1 圈就有 4 次反向）
- 版本 v0.6.17 → v0.6.18

## 0.6.17 (2026-11-23) 环境说明与环境闸门

- 明确环境要求（README「系统与环境要求」+ LIMITATIONS「零、环境要求」）：
  **Windows 10/11 64 位**、源码运行需 **Python ≥ 3.10（64 位）**、**Pillow ≥ 10 必需**
- 下限依据实测：3.10.11 / 3.12 / 3.13.17 / 3.14 全部编译+导入通过；
  3.10.11 与 3.13.17 **实测能正常起窗口**（真启动，非仅 import）
- 修正 README 原先写的「Python 3.9+」——未经验证，改为实测过的 3.10
- 新增启动环境闸门（main.py）：版本过低 / 非 Windows / 32 位解释器时，
  给出中文弹窗与 stderr 提示，**不再抛一大堆 traceback**
- 新增缺 Pillow 警告：明说帧动画已退化为单帧，附安装命令（原先静默降级，极易误判为动画坏了）
- `requirements.txt` 补版本与环境注释

## 0.6.17 (2026-11-23) 续

- 修复：跑步一卡一卡。真因是**每个鼠标事件都在重置速度计时基准**（dt 塌到 1ms，每帧走不到 1px）+ **移动和动画两个独立 after 循环互相漂移**。改成单一时钟驱动移动，并按真实 dt 计算步长
- 跑步帧时长从 42ms 加速到约 27ms（21fps → 约 37fps），每帧位移从 60px 降到约 27px；实测掉帧 0%
- 修复：**从正脸转侧身的转身动画丢失**。上一版为了起步别等把过渡截成 3 帧，等于看不见。现已恢复完整 9 帧转身，转身期间不移动（否则又变滑冰）
- 修复：跑向落点途中被活动跟随抢走状态，导致卡在跑步帧不回待机
- 修复：一次性动作（挥手等）播到一半被活动跟随打断
- 新增 interop.py：L3 互通事件通道（文件即接口，零依赖）；外部可发 activity / say / play / move_to / theme，她会回报 state / chat
- 新增 scripts/export_petpack.py：导出 L1 素材包（任何引擎可读）
- 新增 LIMITATIONS.md（局限说明）与 PROTOCOL.md（桌宠互操作协议草案）
- README 增加先看这两个文档入口

## 0.6.17 (2026-11-23)

- 修复：拖拽时"原地踏步"的观感。**拖拽仍然是"只瞄准"**（窗口一动不动、她原地转身面朝拖拽方向），松手后她以 `320px/s` 自己的速度跑向你松手的位置，跑到停回待机 —— 保持你验收过的这套手感，只把松手后的落点算得更准
- 修复：点最小化后窗口从任务栏消失。原来用 `withdraw()` 把窗口摘掉，Windows 连任务栏条目一起撤。改用 `SW_MINIMIZE`，窗口保持图标化但不摘除，**任务栏按钮一直在，点一下就能还原**；「打开主界面」也补了 `SW_RESTORE`
- 修复：任务栏图标是 Python 的 logo。根因是进程就是 `python.exe`，Windows 按 exe 身份给任务栏按钮配图标。新增 `SetCurrentProcessExplicitAppUserModelID`，并给 `ICON_BIG / ICON_SMALL / ICON_SMALL2` 三个槽位都发 `WM_SETICON`，任务栏和 Alt-Tab 都是银狼
- 修复：启动时旁边那个黑控制台窗口。新增 `hide_own_console()`：只有挂在这个控制台上的进程全是 Python 启动器时才隐藏（用户自己的 cmd / PowerShell / Windows Terminal 不会被误藏）
- 新增：窗口外轮廓。浅色主题下纯白无边框窗口在白桌面上没有边界，现在用两层 1px 边框（`edge` + `edge_in`）框出窗口，三套主题各有配色
- 调整：等待 AI 回复时的气泡台词从"让我黑进服务器看看"改为"嗯……等我想一下"
- 打包：spec 补 `icon.ico`（之前的 exe 里没有它，`set_window_icon` 取不到文件）；仓库清掉 `__pycache__` 与 `assets/stand/preview_*.gif`（开发期核对图，程序不引用）

## 0.6.16 (2026-11-23)

- 修复：打字时不敲键盘。原来只有编辑器/终端白名单里的进程才算"在打字"，在豆包客户端等任意应用里打字都被忽略。改为：**任何应用里按键盘都触发 typing，只有桌面/资源管理器除外，游戏优先走 console**
- 新增低级键盘钩子（`WH_KEYBOARD_LL`），只记录最后一次按键时间，能区分"按键盘"和"只滑鼠标"；装不上自动降级
- 拖拽手感：按住不动时她改为**慢速小碎步原地倒腾**（不再无限全速空跑），手一动立刻提速
- 代码清理：删除 `EDITOR_EXES` 白名单等死代码，修 `settings.py` 里 `except` 变量被 `del` 后延迟调用导致的 `NameError`（表现为"测试接口失败时界面毫无反应"），pyflakes 零告警
- 源码注释全部改为英文（公开仓库只留代码与英文注释，中文注释版单独在本地保留，不随仓库发布）

## 0.6.15 (2026-11-23)

- 拖拽重做：拖拽时窗口不再跟鼠标飞（转身过渡不再"滑步"），松手后银狼以自己的速度（320px/s）跑向鼠标落点，跑到停回待机；跑途中再抓住可取消
- 移除 v0.6.13 的"量子传送"（用户验收：很怪）
- 抠图回退到原版规则：补洞规则会误删个别帧眼白，用户拍板保留原样（眼白完整性优先）
- 主界面左下角版本号与"非官方粉丝作品"之间加空行，避免误读为官方版本
- `requirements.txt` 补版本与环境注释
- 清理仓库内开发期临时脚本；.gitignore 补虚拟环境/打包产物/系统垃圾文件
- 修复：无 Pillow 降级模式下松手落点直接落位；自动驾驶期间被右键动作抢状态时不留僵尸目标；双击聊天取消自动驾驶

## 0.6.14 (2026-11-23)

- 热修：v0.6.13 补洞规则误删眼白（眼白是实心月牙不是环），改用"与逐帧外背景基准色偏差≤8"判别；个别帧仍误删，于 0.6.15 整体回退

## 0.6.13 (2026-11-23)

- 修复"松手后原地还在跑"：拖拽事件改绑整个 canvas + Motion 丢左键位兜底补松手
- 修复待机不眨眼：idle 手工锁 4~31 帧全取 28 帧（含两次闭眼），100ms/帧
- 主窗口去系统标题栏：自绘 TitleBar（图标+标题+版本+最小化/关闭+拖窗），无边框窗口键盘焦点修复（AttachThreadInput）
- 新增 typing / console 状态与前台进程触发逻辑（编辑器打字→敲键盘；游戏→玩掌机），右键"跟着我做事"开关
- 新增量子传送（0.6.15 移除）；表情贴纸功能应用户要求取消
- 修复首次双击聊天 AttributeError（chat_win 未初始化）

## 0.4.0 (2026-11-21)

- 新增多帧动画状态机：待机（呼吸/前倾/眨眼循环）、被拖拽时按方向播放左右跑步循环、拎住不动时挣扎
- 动画由"部件拼装"生成：角色拆成 14 个零件（头/躯干/大小臂/大小腿/脚），程序按骨骼层级驱动，头身比永远一致
- 新增 assets/stand/frames.json 动画规格（与豆包协作的帧描述格式）
- 拖拽方向自动切换跑步朝向，松手回待机
- Add a multi-state frame animation engine (idle / drag / run left / run right) driven by parts-assembled frames.

## 0.3.2 (2026-11-21)

- 主界面全面改版：浅色卡片风（白卡片 + 紫强调 + 扁平按钮 + 悬停反馈）
- 主页横幅换为正常比例官方画风立绘（非 Q 版）
- 修复：PyInstaller 启动画面不再残留（打开主窗口即自动关闭）
- 修复：主窗口启动即弹到最前
- 快聊卡片去系统标题栏：自绘暗色头栏（可拖动 + ✕ 关闭）
- 设置页浅色化，输入框/按钮统一扁平风
- Main UI redesign to a light card theme, normal-proportion banner art, splash auto-close fix, and various UX polish.

## 0.3.0 (2026-11-21)

- 新增主程序界面：侧边栏导航（主页 / 聊天 / 设置），双击 exe 打开完整应用，桌宠作为置顶随从同时出现
- 新增聊天页：完整聊天记录（彩色角色标记）+ 输入框，与桌宠气泡实时同步
- 新增主页横幅与状态灯（AI 已就绪 / 未配置一目了然）
- 桌宠改为子窗口架构：菜单新增"打开主界面 / 隐藏桌宠"，关闭主窗口即退出
- 图标重制：ComfyUI 生成银狼特征头像（护目镜 + 蝴蝶结 + 毛领），exe 图标 / 主界面 / 快捷方式全套换装
- 启动体验：双击立即显示启动画面（splash），就位后自动打招呼
- Add a full main window UI (home/chat/settings), chat log page, banner, new identity-accurate icon, and a splash screen.

## 0.2.0 (2026-11-21)

- 新增 AI 聊天：支持任意 OpenAI 兼容接口，设置窗口内置厂商预设（DeepSeek / 智谱 / 通义 / Kimi / 豆包方舟 / OpenAI / Ollama 本地）
- 新增人设提示词系统：完整版 / 平衡版 / 省token版 一键填入，可自由编辑
- 新增尺寸调节：迷你 100px / 小 140px / 标准 200px / 大 280px / 特大 400px，右键切换并记住偏好
- 新增聊天窗（双击银狼打开）与短期记忆（最近 6 句）
- 首次提供打包版 SilverWolfPet.exe（无需 Python，解压即用）：双击立即显示启动画面，就位后自动打招呼
- Add AI chat via any OpenAI-compatible endpoint, editable persona prompts (3 presets), sprite size presets, and a standalone Windows build.

## 0.1.0 (2026-11-21)

- 首个版本：单帧立绘 + 上下浮动 + 台词气泡 + 拖拽 + 右键菜单。
- Initial release with sprite, idle bobbing, speech bubbles, dragging and context menu.
