# Строки OK-WW для подключения к gettext

Список составлен по реестру русского интерфейса. Ссылки ведут к местам, где приложение передаёт текст напрямую или собирает сообщение до перевода. Для общих статусов каталог уже переводит строку в таблице задачи, но тот же текст в собственном виджете может выводиться напрямую.

Для Qt-виджетов проекта вызывать перевод приложения в момент построения или обновления. Для сообщений с подстановками сначала переводить постоянный шаблон, затем подставлять значения. В сообщениях об ошибках перевод должен работать также для уведомлений и журнала. Названия аккаунтов, результат OCR, исходные идентификаторы и сохранённые статусы остаются данными.

HTML в описании программы содержит три абзаца предупреждений. Переводить при выводе с сохранением тегов, атрибутов и разрывов строк. Название облачного клиента локализовать только для штатной конфигурации.

Ссылки и исходные строки ниже относятся к текущей версии кода.

## config.py

- [Строка 259](../../config.py#L259) — <code>云游戏(需要Win11并安装Chrome或Edge)</code>.
- [Строка 284](../../config.py#L284) — <code>\n    &lt;p style="color:red;"&gt;\n    &lt;strong&gt;本软件是免费开源的。&lt;/strong&gt; 如果你被收费，请立即退款。\n    &lt;/p&gt;\n    &lt;p style="color:red;"&gt;\n        &lt;strong&gt;本软件仅供个人使用，用于学习Python编程、计算机视觉、UI自动化等。&lt;/strong&gt; 请勿将其用于任何营利性或商业用途。\n    &lt;/p&gt;\n    &lt;p style="color:red;"&gt;\n        &lt;strong&gt;使用本软件可能会导致账号被封。&lt;/strong&gt; 请在了解风险后再使用。\n    &lt;/p&gt;\n</code>.

## src/gui/MultiAccountConfigTab.py

- [Строка 93](../../src/gui/MultiAccountConfigTab.py#L93) — <code>新账号</code>.
- [Строка 95](../../src/gui/MultiAccountConfigTab.py#L95) — <code>无</code> (запись уже есть в русском PO).
- [Строка 119](../../src/gui/MultiAccountConfigTab.py#L119) — <code>未运行</code>.
- [Строка 122](../../src/gui/MultiAccountConfigTab.py#L122) — <code>启用 / 停用</code>.
- [Строка 127](../../src/gui/MultiAccountConfigTab.py#L127) — <code>去掉所有 *，例如 1231234 或 Ab12@outlook.com</code>.
- [Строка 130](../../src/gui/MultiAccountConfigTab.py#L130) — <code>账号标识</code>.
- [Строка 136](../../src/gui/MultiAccountConfigTab.py#L136) — <code>无</code> (запись уже есть в русском PO).
- [Строка 144](../../src/gui/MultiAccountConfigTab.py#L144) — <code>任务不可用：{self.reference['class']}，请重新选择</code>.
- [Строка 147](../../src/gui/MultiAccountConfigTab.py#L147) — <code>执行任务</code> (запись уже есть в русском PO).
- [Строка 147](../../src/gui/MultiAccountConfigTab.py#L147) — <code>选择一次性任务；“无”仅测试切号。</code>.
- [Строка 155](../../src/gui/MultiAccountConfigTab.py#L155) — <code>删除账号</code>.
- [Строка 201](../../src/gui/MultiAccountConfigTab.py#L201) — <code>未运行</code>.
- [Строка 202](../../src/gui/MultiAccountConfigTab.py#L202) — <code>该账号尚无运行记录</code>.
- [Строка 209](../../src/gui/MultiAccountConfigTab.py#L209) — <code>时间未知</code>.
- [Строка 211](../../src/gui/MultiAccountConfigTab.py#L211) — <code>失败</code>.
- [Строка 211](../../src/gui/MultiAccountConfigTab.py#L211) — <code>已停止</code> (запись уже есть в русском PO).
- [Строка 211](../../src/gui/MultiAccountConfigTab.py#L211) — <code>成功</code>.
- [Строка 211](../../src/gui/MultiAccountConfigTab.py#L211) — <code>未知</code>.
- [Строка 213](../../src/gui/MultiAccountConfigTab.py#L213) — <code>上次运行：{label}\n结束时间：{stamp}\n{result.get('message', '')}</code>.
- [Строка 228](../../src/gui/MultiAccountConfigTab.py#L228) — <code>新账号</code>.
- [Строка 229](../../src/gui/MultiAccountConfigTab.py#L229) — <code>任务不可用，请重新选择</code>.
- [Строка 250](../../src/gui/MultiAccountConfigTab.py#L250) — <code>多账号配置</code>.
- [Строка 254](../../src/gui/MultiAccountConfigTab.py#L254) — <code>开始执行</code>.
- [Строка 255](../../src/gui/MultiAccountConfigTab.py#L255) — <code>停止执行</code>.
- [Строка 261](../../src/gui/MultiAccountConfigTab.py#L261) — <code>按卡片顺序执行。配置独立保存，任务失败时停止后续账号。</code>.
- [Строка 263](../../src/gui/MultiAccountConfigTab.py#L263) — <code>账号统一删除所有 * 后完整匹配，保留大小写。例如 Ab****12@outlook.com 填 Ab12@outlook.com；159****1234 填 1591234。</code>.
- [Строка 272](../../src/gui/MultiAccountConfigTab.py#L272) — <code>运行状态 / 日志</code>.
- [Строка 288](../../src/gui/MultiAccountConfigTab.py#L288) — <code>新增账号</code>.
- [Строка 289](../../src/gui/MultiAccountConfigTab.py#L289) — <code>保存配置</code>.
- [Строка 304](../../src/gui/MultiAccountConfigTab.py#L304) — <code>多账号配置</code>.
- [Строка 367](../../src/gui/MultiAccountConfigTab.py#L367) — <code>请先新增并启用至少一个账号。</code>.

## src/task/BaseWWTask.py

- [Строка 751](../../src/task/BaseWWTask.py#L751) — <code>wait main esc={esc}</code>.
- [Строка 766](../../src/task/BaseWWTask.py#L766) — <code>in main esc={esc}</code>.

## src/task/GalGameTask.py

- [Строка 368](../../src/task/GalGameTask.py#L368) — <code>无法打开{title}。</code>.
- [Строка 395](../../src/task/GalGameTask.py#L395) — <code>无法确认{title}的领取状态。</code>.
- [Строка 416](../../src/task/GalGameTask.py#L416) — <code>领取奖励后无法返回活动菜单。</code>.
- [Строка 715](../../src/task/GalGameTask.py#L715) — <code>无法读取日程中的疲劳度预览。</code>.
- [Строка 743](../../src/task/GalGameTask.py#L743) — <code>找不到可加入日程的课程。</code>.
- [Строка 792](../../src/task/GalGameTask.py#L792) — <code>无法关闭学院手册。</code>.
- [Строка 947](../../src/task/GalGameTask.py#L947) — <code>无法进入活动旅程，奖励进度 {self._claim_log}</code>.
- [Строка 952](../../src/task/GalGameTask.py#L952) — <code>请先打开「第二索拉：未名之梦」活动首页或当前旅程。</code>.
- [Строка 980](../../src/task/GalGameTask.py#L980) — <code>旅程已返回活动首页，奖励进度 {self._claim_log}</code>.
- [Строка 1006](../../src/task/GalGameTask.py#L1006) — <code>活动界面重复出现：{'，'.join(signature[:12])}</code>.
- [Строка 1013](../../src/task/GalGameTask.py#L1013) — <code>无法识别下一步：{'，'.join(signature[:16])}</code>.
- [Строка 1016](../../src/task/GalGameTask.py#L1016) — <code>超过学期操作次数上限。</code>.

## src/task/RahaiBlocksTask.py

- [Строка 55](../../src/task/RahaiBlocksTask.py#L55) — <code>请将鸣潮窗口保持在前台。</code>.
- [Строка 64](../../src/task/RahaiBlocksTask.py#L64) — <code>滑动后无法识别拉海洛方块关卡列表。</code>.
- [Строка 76](../../src/task/RahaiBlocksTask.py#L76) — <code>无法定位到拉海洛方块关卡列表起点。</code>.
- [Строка 83](../../src/task/RahaiBlocksTask.py#L83) — <code>挑战结束后无法返回关卡列表。</code>.
- [Строка 99](../../src/task/RahaiBlocksTask.py#L99) — <code>无法确认退出挑战界面。</code>.
- [Строка 102](../../src/task/RahaiBlocksTask.py#L102) — <code>退出挑战后无法返回关卡详情。</code>.
- [Строка 107](../../src/task/RahaiBlocksTask.py#L107) — <code>无法打开关卡「{title.name}」。</code>.
- [Строка 117](../../src/task/RahaiBlocksTask.py#L117) — <code>无法选择{difficulty}难度。</code>.
- [Строка 119](../../src/task/RahaiBlocksTask.py#L119) — <code>无法识别关卡目标。</code>.
- [Строка 122](../../src/task/RahaiBlocksTask.py#L122) — <code>无法识别开始挑战按钮。</code>.
- [Строка 132](../../src/task/RahaiBlocksTask.py#L132) — <code>开始挑战按钮未响应。</code>.
- [Строка 135](../../src/task/RahaiBlocksTask.py#L135) — <code>无法识别棋盘。</code>.
- [Строка 153](../../src/task/RahaiBlocksTask.py#L153) — <code>领取奖励后无法识别关卡详情。</code>.
- [Строка 158](../../src/task/RahaiBlocksTask.py#L158) — <code>拉海洛方块需要 16:9 的 Windows PC 客户端。</code>.
- [Строка 161](../../src/task/RahaiBlocksTask.py#L161) — <code>请先打开简体中文的「拉海洛方块·逆转」活动关卡列表。</code>.
- [Строка 166](../../src/task/RahaiBlocksTask.py#L166) — <code>请将鸣潮窗口切到前台后再次启动任务。</code>.
- [Строка 195](../../src/task/RahaiBlocksTask.py#L195) — <code>已通关 {cleared} 个难度，未完成：{'、'.join(failures)}</code>.
- [Строка 196](../../src/task/RahaiBlocksTask.py#L196) — <code>已通关 {cleared} 个难度，所有已解锁关卡已检查。</code>.
- [Строка 198](../../src/task/RahaiBlocksTask.py#L198) — <code>扫描关卡列表达到上限。</code>.
- [Строка 257](../../src/task/RahaiBlocksTask.py#L257) — <code>Game lost foreground focus during a drag</code>.
- [Строка 279](../../src/task/RahaiBlocksTask.py#L279) — <code>Game lost foreground focus during a drag</code>.
- [Строка 326](../../src/task/RahaiBlocksTask.py#L326) — <code>棋盘消失，未确认通关。</code>.
- [Строка 333](../../src/task/RahaiBlocksTask.py#L333) — <code>Game lost foreground focus; no further moves were sent.</code>.
- [Строка 336](../../src/task/RahaiBlocksTask.py#L336) — <code>剩余方块无合法落点。</code>.
- [Строка 341](../../src/task/RahaiBlocksTask.py#L341) — <code>连续三次未能匹配落点预览。</code>.
- [Строка 378](../../src/task/RahaiBlocksTask.py#L378) — <code>Board unchanged after 4 consecutive moves; placement appears to have no effect.</code>.
- [Строка 383](../../src/task/RahaiBlocksTask.py#L383) — <code>达到落块次数上限，未确认通关。</code>.

## Границы отбора

Из 125 записей вне прежних каталогов в русский PO включены 47. Это метаданные задач, сообщения с вызовом перевода и статические подписи или значения, которые таблица состояния передаёт в переводчик. Пять строк с вызовами из установленного ok-script оставлены владельцу компонента. OCR-образцы, идентификаторы, технические обозначения и шаблоны, выводящие только значения, не требуют новых ключей приложения.

Для языкового ревью рабочие названия персонажей, боссов, наборов эхо и событий отмечены в PO на показательных записях. Написание терминов сверять с [глоссарием](ru-ui-glossary.md), в частности для энергии концерта, зон безмолвия и испытаний синтеза.
