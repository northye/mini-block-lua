# -*- coding: utf-8 -*-
"""
迷你世界 UGC3.0 API 中文翻译词库
用于 gen_blocks.py 把积木标签翻译成中文（尽量覆盖全部 API）。
原则：
  - 函数名按驼峰切分，逐词翻译，再拼接。
  - 无法识别的片段保留英文（best-effort）。
  - 事件直接用文档的中文 desc 作为中文名。
"""

# 模块 key -> 中文模块名
MODULE_ZH = {
    "gameobject": "对象", "actor": "角色", "player": "玩家",
    "monster": "生物", "block": "方块", "backpack": "背包",
    "customui": "界面", "graphics": "图文", "area": "区域",
    "worldcontainer": "容器", "mod": "资源", "timer": "计时器",
    "buff": "状态", "chat": "消息", "data": "数据", "array": "数组",
    "table": "二维表", "map": "键值表", "world": "世界", "item": "道具",
    "timeline": "剧情动画", "displayboard": "显示板", "componentevent": "组件事件",
}

# 英文单词 -> 中文（逐词翻译）
WORD_ZH = {
    # 通用动词
    "Add": "添加", "Remove": "移除", "Delete": "删除", "Del": "删除",
    "Set": "设置", "Get": "获取", "Create": "创建", "Destroy": "销毁",
    "Is": "是否", "Has": "拥有", "Can": "可以", "Play": "播放", "Stop": "停止",
    "Show": "显示", "Hide": "隐藏", "Open": "打开", "Close": "关闭",
    "Send": "发送", "Load": "加载", "Save": "保存", "Update": "更新",
    "Change": "更改", "Chang": "更改", "Modify": "修改", "Clear": "清空",
    "Reset": "重置", "Copy": "复制", "Move": "移动", "Replace": "替换",
    "Insert": "插入", "Append": "追加", "RemoveAt": "移除指定", "Find": "查找",
    "Sort": "排序", "Filter": "过滤", "Refresh": "刷新", "Apply": "应用",
    "Enable": "启用", "Disable": "禁用", "Switch": "切换", "Swap": "交换",
    "Check": "检查", "Test": "测试", "Compare": "比较", "Join": "加入",
    "Kick": "踢出", "Kill": "击杀", "Revive": "复活", "Respawn": "重生",
    "Teleport": "传送", "Spawn": "生成", "Despawn": "取消生成",
    "Pick": "拾取", "Pickup": "拾取", "Discard": "丢弃", "Use": "使用",
    "Equip": "装备", "Unequip": "卸下", "Mount": "骑乘", "Dismount": "下骑",
    "Jump": "跳跃", "Attack": "攻击", "Hurt": "受伤", "Heal": "治疗",
    "Give": "给予", "Take": "拿走", "Buy": "购买", "Sell": "出售",
    "Rent": "租用", "Trade": "交易", "Craft": "合成", "Grow": "生长",
    "Plant": "种植", "Place": "放置", "Fill": "填充", "Break": "破坏",
    "Dig": "挖掘", "Put": "放入", "PutIn": "放入", "TakeOut": "取出",
    "Push": "推", "Pull": "拉", "Throw": "投掷", "Shoot": "射击",
    "Call": "调用", "Invoke": "调用", "Notify": "通知", "Report": "上报",
    "Print": "打印", "Calc": "计算", "Encode": "编码", "Decode": "解码",
    "Clone": "克隆", "CopyTo": "复制到", "Register": "注册",
    "Unregister": "取消注册", "Bind": "绑定", "Unbind": "解绑",
    "Listen": "监听", "Cancel": "取消", "Pause": "暂停", "Resume": "继续",
    "Skip": "跳过", "Try": "尝试", "Force": "强制", "Lock": "锁定",
    "Unlock": "解锁", "Select": "选择", "Focus": "聚焦", "Scroll": "滚动",
    "Drag": "拖动", "Drop": "掉落", "Rotate": "旋转", "Scale": "缩放",
    "Translate": "平移", "Transform": "变换", "Clamp": "限制", "Snap": "吸附",
    "Normalize": "归一化", "Lerp": "插值", "Mix": "混合", "Random": "随机",
    "Generate": "生成", "Parse": "解析", "Format": "格式化", "Concat": "拼接",
    "Split": "分割", "Substring": "子串", "Trim": "去空格", "ToLower": "转小写",
    "ToUpper": "转大写", "Start": "开始", "Finish": "完成", "End": "结束",
    "Begin": "开始", "Done": "完成", "Finished": "已完成", "Complete": "完成",
    "Cancel": "取消", "Confirm": "确认", "Enter": "进入", "Exit": "退出",
    "Escape": "逃出", "Leave": "离开", "Back": "返回", "Forward": "前进",
    "Backward": "后退", "Up": "向上", "Down": "向下", "Left": "向左",
    "Right": "向右", "Turn": "转向", "Look": "看向", "Aim": "瞄准",
    "Shake": "震动", "Vibrate": "震动", "PlaySound": "播放声音",
    "StopSound": "停止声音", "Fade": "淡入淡出", "Flash": "闪烁",
    "Blink": "闪烁", "Explode": "爆炸", "Ignite": "点燃", "Extinguish": "熄灭",
    "Freeze": "冻结", "Stun": "眩晕", "Silence": "沉默", "Blind": "致盲",
    "Invisible": "隐形", "Visible": "可见", "Show": "显示",
    # 名词
    "Player": "玩家", "Players": "玩家", "Mob": "生物", "Monster": "怪物",
    "Actor": "角色", "Actors": "角色", "Block": "方块", "Blocks": "方块",
    "Item": "道具", "Items": "道具", "World": "世界", "Area": "区域",
    "Object": "对象", "Objects": "对象", "Obj": "对象", "Objs": "对象",
    "Entity": "实体", "Projectile": "弹射物", "Missile": "弹道",
    "Game": "游戏", "Map": "地图", "Maps": "地图", "Array": "数组",
    "Table": "表格", "MapTable": "键值表", "Data": "数据", "Info": "信息",
    "Infos": "信息", "Info2": "信息", "Value": "值", "Values": "值",
    "Type": "类型", "Types": "类型", "Name": "名称", "ID": "ID",
    "Id": "ID", "Ids": "ID", "Uuid": "UUID", "Uin": "唯一编号",
    "Count": "数量", "Num": "数字", "Number": "数字", "Size": "尺寸",
    "Szie": "尺寸", "Length": "长度", "Width": "宽度", "Height": "高度",
    "Depth": "深度", "Radius": "半径", "Distance": "距离", "Range": "范围",
    "Speed": "速度", "Velocity": "速度", "Acceleration": "加速度",
    "Angle": "角度", "Degree": "度", "Pitch": "俯仰", "Yaw": "偏航",
    "Direction": "方向", "Dir": "方向", "Position": "位置", "Pos": "位置",
    "Pos2": "位置", "Coord": "坐标", "Offset": "偏移", "Origin": "原点",
    "Center": "中心", "Point": "点", "Vector": "向量", "Rot": "旋转",
    "Color": "颜色", "Colour": "颜色", "Alpha": "透明度", "Texture": "纹理",
    "Material": "材质", "Model": "模型", "Sprite": "精灵", "Image": "图片",
    "Img": "图片", "Icon": "图标", "Font": "字体", "Text": "文本",
    "Txt": "文本", "String": "字符串", "Line": "线", "Rect": "矩形",
    "Box": "盒子", "Grid": "网格", "Grids": "网格", "Pixel": "像素",
    "Screen": "屏幕", "Camera": "相机", "Light": "光", "Shadow": "阴影",
    "Sound": "声音", "Music": "音乐", "Effect": "效果", "Particle": "粒子",
    "Anim": "动画", "Animation": "动画", "Spine": "骨骼", "Timeline": "时间轴",
    "Skill": "技能", "Spell": "法术", "Buff": "状态", "Buffid": "状态ID",
    "Hp": "生命", "Mp": "法力", "Exp": "经验", "Level": "等级",
    "Rank": "排名", "Team": "队伍", "Role": "职业", "Class": "职业",
    "Currency": "货币", "Gold": "金币", "Money": "金钱", "Cost": "消耗",
    "Price": "价格", "Damage": "伤害", "Defense": "防御", "AttackPower": "攻击力",
    "Gravity": "重力", "Mass": "质量", "Weight": "重量", "Power": "功率",
    "Energy": "能量", "Mana": "法力", "Stamina": "体力",
    "Weather": "天气", "Day": "白天", "Night": "夜晚", "Time": "时间",
    "Timer": "计时器", "Hours": "小时", "Minute": "分钟", "Second": "秒",
    "Date": "日期", "Daytime": "白天", "Season": "季节", "Biome": "生态",
    "Environment": "环境", "Ecosystem": "生态系统", "Climate": "气候",
    "Chunk": "区块", "Terrain": "地形", "Liquid": "液体", "Water": "水",
    "Lava": "岩浆", "Air": "空气", "Solid": "固体", "Surface": "表面",
    "Sky": "天空", "Cloud": "云", "Rain": "雨", "Snow": "雪",
    "Space": "空间",
    "Status": "状态", "State": "状态", "Mode": "模式", "Setting": "设置",
    "Config": "配置", "Cfg": "配置", "Option": "选项", "Property": "属性",
    "Attr": "属性", "Att": "属性", "Attribute": "属性",
    "Key": "键", "Keys": "按键", "Button": "按钮", "Wnd": "窗口",
    "Window": "窗口", "Dialog": "对话框", "Menu": "菜单", "Tab": "标签页",
    "Page": "页", "Panel": "面板", "Board": "显示板", "Slider": "滑块",
    "Bar": "条", "Scroll": "滚动", "View": "视图", "Layout": "布局",
    "Margin": "边距", "Padding": "内边距", "Row": "行", "Rows": "行",
    "Col": "列", "Cols": "列", "Column": "列", "Index": "索引",
    "Indexs": "索引", "ItemAt": "第几项", "First": "第一", "Last": "最后",
    "Next": "下一个", "Prev": "上一个", "Current": "当前", "Cur": "当前",
    "Max": "最大", "Min": "最小", "Total": "总", "Sum": "和",
    "Avg": "平均", "All": "全部", "Any": "任一", "None": "无",
    "Bool": "布尔", "Float": "浮点", "Int": "整数", "Var": "变量",
    "Local": "本地", "Global": "全局", "Static": "静态", "Public": "公开",
    "Private": "私有", "Parent": "父级", "Child": "子级", "Root": "根",
    "Self": "自身", "Owner": "拥有者", "Host": "主机", "Server": "服务器",
    "Client": "客户端", "LocalPlayer": "本地玩家", "Target": "目标",
    "Source": "来源", "From": "来自", "To": "到", "By": "按",
    "With": "携带", "And": "与", "Or": "或", "Not": "非", "No": "否",
    "Yes": "是", "Bad": "坏", "Good": "好", "New": "新建", "Old": "旧",
    "Empty": "空", "Full": "满", "Exist": "存在", "Active": "激活",
    "Enable": "启用", "Loaded": "已加载", "Loading": "加载中",
    "Custom": "自定义", "Default": "默认", "Normal": "正常", "Detailed": "详细",
    "Relative": "相对", "Absolute": "绝对", "LocalPos": "本地位置",
    "WorldPos": "世界位置", "Nearest": "最近", "Farthest": "最远",
    "Inner": "内部", "Outer": "外部", "Front": "前", "Rear": "后",
    "Top": "顶", "Bottom": "底", "Left": "左", "Right": "右",
    # 领域名词
    "Gun": "枪械", "Weapon": "武器", "Magazine": "弹夹", "Bullet": "子弹",
    "Arrow": "箭头", "Bomb": "炸弹", "Tool": "工具", "Brush": "笔刷",
    "Banner": "旗帜", "Sign": "标牌", "Door": "门", "Chest": "箱子",
    "Furnace": "熔炉", "Beacon": "信标", "Portal": "传送门",
    "Backpack": "背包", "Inventory": "背包", "Storage": "存储",
    "Container": "容器", "Holder": "容器", "Chest": "箱子",
    "Shortcut": "快捷栏", "Shotcut": "快捷栏", "Slot": "格子",
    "Skill": "技能", "Quest": "任务", "Achievement": "成就",
    "Friend": "好友", "Guild": "公会", "Chat": "聊天", "Msg": "消息",
    "Message": "消息", "Mail": "邮件", "Notice": "公告",
    "Advertising": "广告", "Report": "举报", "Vip": "VIP",
    "Permission": "权限", "Permissions": "权限", "Admin": "管理员",
    "Dev": "开发", "Debug": "调试", "Trace": "追踪", "Log": "日志",
    "Record": "记录", "History": "历史", "Version": "版本", "Progress": "进度",
    "Percent": "百分比", "Rate": "速率", "Ratio": "比例", "Rank": "排名",
    "Score": "分数", "Win": "胜利", "Lose": "失败", "Victory": "胜利",
    "Defeat": "失败", "Death": "死亡", "Die": "死亡", "Revive": "复活",
    "Respawn": "重生", "DropItem": "掉落物", "DropItems": "掉落物",
    "PickupItem": "拾取物", "Loot": "战利品", "Reward": "奖励",
    "Buff": "增益", "Debuff": "减益", "Immune": "免疫", "Resistance": "抗性",
    "Enhancement": "强化", "Upgrade": "升级", "Enchant": "附魔",
    "Repair": "修复", "Durability": "耐久", "Density": "密度",
    "Hardness": "硬度", "Crack": "裂纹", "Facade": "外观",
    "Facing": "朝向", "Face": "朝向", "Head": "头部", "Body": "身体",
    "Arm": "手臂", "Leg": "腿", "Eye": "眼睛", "Hand": "手",
    "Mount": "坐骑", "Riding": "骑乘", "Pet": "宠物", "Creature": "生物",
    "Creatures": "生物", "Tame": "驯服", "Tamed": "已驯服", "Breed": "繁殖",
    "Egg": "蛋", "Grow": "成长", "Adult": "成年", "Baby": "幼年",
    "Nav": "导航", "Path": "路径", "Waypoint": "航点", "Marker": "标记",
    "Btree": "行为树", "AI": "AI", "Brain": "大脑", "Behavior": "行为",
    "Detect": "侦测", "Detection": "侦测", "Aggro": "仇恨", "Leash": "牵引",
    "Bound": "边界", "Border": "边境", "Barrier": "屏障", "Wall": "墙",
    "Floor": "地板", "Ceiling": "天花板", "SpawnPoint": "出生点",
    "HomePoint": "重生点", "Anchor": "锚点", "Node": "节点",
    "Tag": "标签", "Tags": "标签", "Group": "组", "Layer": "层",
    "Mask": "遮罩", "Filter": "过滤", "Query": "查询",
    "Boss": "首领", "Elite": "精英", "Mini": "迷你", "Big": "大型",
    "Small": "小型", "Thin": "细", "Wide": "宽", "Long": "长", "Short": "短",
    "Fast": "快", "Slow": "慢", "Strong": "强", "Weak": "弱",
    "Light": "亮", "Dark": "暗", "Bright": "明亮", "Blue": "蓝色",
    "Red": "红色", "Green": "绿色", "Yellow": "黄色", "White": "白色",
    "Black": "黑色", "Gray": "灰色", "Orange": "橙色", "Purple": "紫色",
    "Pink": "粉色", "Brown": "棕色", "Cyan": "青色",
    # 特殊复合词（无法按驼峰切分）
    "Recoverinitial": "恢复初始", "Createflotage": "创建漂浮",
    "Makeflotage": "制作漂浮", "Minitimer": "迷你计时器",
    "GameAnyPlayer": "任意玩家", "PlayerClick": "玩家点击",
    "BlockAdd": "方块放置", "BlockRemove": "方块移除",
    "AreaIn": "进入区域", "AreaOut": "离开区域", "IsSolidBlock": "是否固体方块",
    "IsEmpty": "是否为空", "HasItem": "是否拥有道具", "GetPos": "获取位置",
    "SetPos": "设置位置", "GetPlayer": "获取玩家", "GetMob": "获取生物",
    "GetItem": "获取道具", "SetItem": "设置道具", "GetAttr": "获取属性",
    "SetAttr": "设置属性", "GetState": "获取状态", "SetState": "设置状态",
    "GetOwner": "获取拥有者", "GetParent": "获取父级", "GetChild": "获取子级",
    "GetChildCount": "获取子级数量", "AddChild": "添加子级",
    "RemoveChild": "移除子级", "GetWorld": "获取世界", "GetBlock": "获取方块",
    "GetObject": "获取对象", "GetEntity": "获取实体", "GetActor": "获取角色",
    "GetData": "获取数据", "SetData": "设置数据", "GetVar": "获取变量",
    "SetVar": "设置变量", "GetTime": "获取时间", "SetTime": "设置时间",
    "GetId": "获取ID", "GetUuid": "获取UUID", "GetName": "获取名称",
    "SetName": "设置名称", "GetType": "获取类型", "SetType": "设置类型",
    "GetCount": "获取数量", "GetSize": "获取尺寸", "GetLength": "获取长度",
    "GetValue": "获取值", "SetValue": "设置值", "GetIndex": "获取索引",
    "SetIndex": "设置索引", "GetKey": "获取键", "SetKey": "设置键",
    "GetColor": "获取颜色", "SetColor": "设置颜色", "GetAlpha": "获取透明度",
    "SetAlpha": "设置透明度", "GetVisible": "获取可见", "SetVisible": "设置可见",
    "GetEnable": "获取启用", "SetEnable": "设置启用", "GetSpeed": "获取速度",
    "SetSpeed": "设置速度", "GetAngle": "获取角度", "SetAngle": "设置角度",
    "GetDirection": "获取方向", "SetDirection": "设置方向", "GetScale": "获取缩放",
    "SetScale": "设置缩放", "GetHp": "获取生命", "SetHp": "设置生命",
    "AddHp": "增加生命", "SubHp": "减少生命", "GetMp": "获取法力",
    "SetMp": "设置法力", "GetExp": "获取经验", "SetExp": "设置经验",
    "GetLevel": "获取等级", "SetLevel": "设置等级",
    "IsEnable": "是否启用", "IsVisible": "是否可见", "IsActive": "是否激活",
    "IsExist": "是否存在", "IsAlive": "是否存活", "IsDead": "是否死亡",
    "IsTamed": "是否已驯服", "IsOwner": "是否拥有者", "IsIn": "是否在内",
    "IsOn": "是否开启", "IsOff": "是否关闭", "CanUse": "能否使用",
    "CanMove": "能否移动", "CanAttack": "能否攻击", "CanSee": "能否看见",
    "HasBuff": "是否拥有状态", "HasPermission": "是否拥有权限",
    "HasTag": "是否拥有标签", "HasKey": "是否拥有键", "HasData": "是否拥有数据",
    "SendSystemMsg": "发送系统消息", "SendMsg": "发送消息",
    "SendChat": "发送聊天", "SendCommand": "发送指令",
    "CreateTimer": "创建计时器", "RemoveTimer": "移除计时器",
    "SetTimer": "设置计时器", "GetTimer": "获取计时器",
    "StartTimer": "启动计时器", "StopTimer": "停止计时器",
    "AddTriggerEvent": "添加触发器", "RemoveTriggerEvent": "移除触发器",
    "PlayerMoveOneBlockSize": "玩家移动一格", "PlayerSelectShortcut": "玩家选中快捷栏",
    "PlayerInvateFriend": "玩家邀请好友", "PlayerClickBlock": "玩家点击方块",
    "PlayerClickPlayer": "玩家点击玩家", "PlayerClickMob": "玩家点击生物",
    "PlayerClickProjectile": "玩家点击弹射物", "PlayerClickDropItem": "玩家点击掉落物",
    "PlayerClickEntity": "玩家点击实体", "PlayerInputKeyClick": "玩家按键点击",
    "PlayerInputKeyDown": "玩家按键按下", "PlayerInputKeyUp": "玩家按键松开",
    "PlayerInputKeyOnPress": "玩家按键长按", "PlayerNewInputContent": "玩家新输入内容",
    "PlayerGunAction": "玩家枪械动作", "PlayerMotionStateChange": "玩家动作状态改变",
    "PlayerMotionStateChangeEnd": "玩家动作状态结束", "PlayerAddItem": "玩家添加道具",
    "PlayerUseItem": "玩家使用道具", "PlayerChargeItemBegin": "玩家蓄力开始",
    "PlayerConsumeItem": "玩家消耗道具", "PlayerPickUpItem": "玩家拾取道具",
    "PlayerDiscardItem": "玩家丢弃道具", "PlayerChargeItemEnd": "玩家蓄力结束",
    "PlayerShortcutChange": "玩家快捷栏改变", "PlayerShortcutAddItem": "玩家快捷栏添加",
    "PlayerShortcutRemItem": "玩家快捷栏移除", "PlayerBackPackChange": "玩家背包改变",
    "PlayerBackPackAddItem": "玩家背包添加", "PlayerBackPackRemItem": "玩家背包移除",
    "PlayerEquipChange": "玩家装备改变", "PlayerEquipAddItem": "玩家装备添加",
    "PlayerEquipRemItem": "玩家装备移除", "PlayerEquipOn": "玩家穿上装备",
    "PlayerEquipOff": "玩家脱下装备", "PlayerOpenInnerView": "玩家打开内页",
    "PlayerCloseInnerView": "玩家关闭内页", "PlayerUseBullet": "玩家使用子弹",
    "GroupWeatherChanged": "地形组天气改变", "GameStart": "游戏开始",
    "GameHour": "游戏小时", "MinitimerChange": "迷你计时器改变",
    "CraftEnd": "合成结束", "TimelineStart": "剧情动画开始",
    "TimelineStop": "剧情动画结束", "FurnaceBegin": "熔炼开始",
    "FurnaceEnd": "熔炼结束", "PlayerRevive": "玩家复活",
    "BlockDigBegin": "挖掘开始", "BlockDigEnd": "挖掘结束",
    "BlockDigCancel": "挖掘取消", "BlockTrigger": "方块触发",
    "BlockChangeColor": "方块变色", "BlockContainerChange": "方块容器改变",
    "BlockContainerPutIn": "方块容器放入", "BlockContainerTakeOut": "方块容器取出",
    "UILostFocus": "界面失焦", "UISpineComplete": "界面骨骼完成",
    "UIShow": "界面显示", "UIHide": "界面隐藏", "UIButtonClick": "界面按钮点击",
    "UIButtonTouchBegin": "界面按钮按下", "UIButtonTouchEnd": "界面按钮松开",
    "UIButtonLongPress": "界面按钮长按", "UIGLoader3DTouchClick": "界面3D加载器点击",
    "UIGLoader3DTouchBegin": "界面3D加载器按下", "UIGLoader3DTouchEnd": "界面3D加载器松开",
    "UIGLoader3DLongPress": "界面3D加载器长按", "UIScrollPaneTouchBegin": "界面滚动按下",
    "UIScrollPaneTouchEnd": "界面滚动松开", "UIScrollPaneScrollEnd": "界面滚动结束",
    "ParticlePosOnCreate": "粒子位置创建", "ParticleObjectOnCreate": "粒子对象创建",
    "ParticlePlayerOnCreate": "粒子玩家创建", "ParticleMobOnCreate": "粒子生物创建",
    "ParticleProjectileOnCreate": "粒子弹射物创建", "ParticleItemOnCreate": "粒子道具创建",
    "ParticleEntityOnCreate": "粒子实体创建", "DeveloperBuyItem": "开发者购买道具",
    "MobCreate": "生物创建", "EntityCreate": "实体创建", "AreaObjCreate": "区域对象创建",
    "MissileCreate": "弹道创建", "ItemCreate": "道具创建", "ItemDisappear": "道具消失",
    "PlayerBeHurt": "玩家受伤", "PlayerDie": "玩家死亡", "MobBeHurt": "生物受伤",
    "MobDie": "生物死亡", "PlayerAttack": "玩家攻击", "PlayerAttackHit": "玩家攻击命中",
    "PlayerDefeatActor": "玩家击败角色", "PlayerDamageActor": "玩家伤害角色",
    "MobAttack": "生物攻击", "MobAttackHit": "生物攻击命中", "MobBeat": "生物击败",
    "MobDamage": "生物伤害", "PlayerAddBuff": "玩家添加状态", "PlayerRemoveBuff": "玩家移除状态",
    "MobAddBuff": "生物添加状态", "MobRemoveBuff": "生物移除状态",
    "PlayerChangeAttr": "玩家属性改变", "MobChangeAttr": "生物属性改变",
    "ActorPickupActor": "角色拾取角色", "PlayerModelChange": "玩家模型改变",
    "MobModelChange": "生物模型改变", "PlayerAttrStateChange": "玩家属性状态改变",
    "MobAttrStateChange": "生物属性状态改变", "PlayerMountActor": "玩家骑乘角色",
    "MobMountActor": "生物骑乘角色", "PlayerDismountActor": "玩家下骑角色",
    "MobDismountActor": "生物下骑角色", "ProjectileHitBlock": "弹射物击中方块",
    "ProjectileHitPlayer": "弹射物击中玩家", "ProjectileHitMob": "弹射物击中生物",
    "ProjectileHitProj": "弹射物击中弹射物", "ProjectileHitItem": "弹射物击中道具",
    "ProjectileHitEntity": "弹射物击中实体",
    "GameAnyPlayerEnterGame": "任意玩家进入游戏", "GameAnyPlayerLeaveGame": "任意玩家离开游戏",
    "GameAnyPlayerVictory": "任意玩家胜利", "GameAnyPlayerDefeat": "任意玩家失败",
    "PlayerCollideToPlayer": "玩家碰撞玩家", "PlayerCollideToMob": "玩家碰撞生物",
    "PlayerCollideToMissile": "玩家碰撞弹道", "PlayerCollideToDropItem": "玩家碰撞掉落物",
    "PlayerCollideToEntity": "玩家碰撞实体", "PlayerCollideToAreaObj": "玩家碰撞区域对象",
    "MobCollideToPlayer": "生物碰撞玩家", "MobCollideToMob": "生物碰撞生物",
    "MobCollideToMissile": "生物碰撞弹道", "MobCollideToDropItem": "生物碰撞掉落物",
    "MobCollideToEntity": "生物碰撞实体", "MobCollideToAreaObj": "生物碰撞区域对象",
    "MissileCollideToPlayer": "弹道碰撞玩家", "MissileCollideToMob": "弹道碰撞生物",
    "MissileCollideToMissile": "弹道碰撞弹道", "MissileCollideToDropItem": "弹道碰撞掉落物",
    "MissileCollideToEntity": "弹道碰撞实体", "MissileCollideToAreaObj": "弹道碰撞区域对象",
    "DropItemCollideToPlayer": "掉落物碰撞玩家", "DropItemCollideToMob": "掉落物碰撞生物",
    "DropItemCollideToMissile": "掉落物碰撞弹道", "DropItemCollideToDropItem": "掉落物碰撞掉落物",
    "DropItemCollideToEntity": "掉落物碰撞实体", "DropItemCollideToAreaObj": "掉落物碰撞区域对象",
    "EntityCollideToPlayer": "实体碰撞玩家", "EntityCollideToMob": "实体碰撞生物",
    "EntityCollideToMissile": "实体碰撞弹道", "EntityCollideToDropItem": "实体碰撞掉落物",
    "EntityCollideToEntity": "实体碰撞实体", "EntityCollideToAreaObj": "实体碰撞区域对象",
    "AreaObjCollideToPlayer": "区域对象碰撞玩家", "AreaObjCollideToMob": "区域对象碰撞生物",
    "AreaObjCollideToMissile": "区域对象碰撞弹道", "AreaObjCollideToDropItem": "区域对象碰撞掉落物",
    "AreaObjCollideToEntity": "区域对象碰撞实体", "AreaObjCollideToAreaObj": "区域对象碰撞区域对象",
    "PlayerAreaIn": "玩家进入区域", "PlayerAreaOut": "玩家离开区域",
    "MobAreaIn": "生物进入区域", "MobAreaOut": "生物离开区域",
    "MissileAreaIn": "弹道进入区域", "MissileAreaOut": "弹道离开区域",
    "DropItemAreaIn": "掉落物进入区域", "DropItemAreaOut": "掉落物离开区域",
    "EntityAreaIn": "实体进入区域", "EntityAreaOut": "实体离开区域",
    "AreaObjAreaIn": "区域对象进入区域", "AreaObjAreaOut": "区域对象离开区域",
    # 参数名 -> 中文
    "blockid": "方块ID", "worldId": "世界ID", "worldid": "世界ID",
    "playerId": "玩家ID", "playerid": "玩家ID", "mobId": "生物ID",
    "entityId": "实体ID", "itemId": "道具ID", "itemid": "道具ID",
    "areaId": "区域ID", "actorId": "角色ID", "uiId": "界面ID",
    "timerId": "计时器ID", "buffId": "状态ID", "skillId": "技能ID",
    "teamId": "队伍ID", "roleId": "职业ID", "mapId": "地图ID",
    "type": "类型", "name": "名称", "value": "值", "count": "数量",
    "num": "数字", "index": "索引", "key": "键", "text": "文本",
    "content": "内容", "msg": "消息", "message": "消息", "desc": "描述",
    "color": "颜色", "size": "尺寸", "length": "长度", "height": "高度",
    "width": "宽度", "radius": "半径", "angle": "角度", "speed": "速度",
    "pos": "位置", "x": "x坐标", "y": "y坐标", "z": "z坐标",
    "target": "目标", "source": "来源", "time": "时间", "duration": "时长",
    "delay": "延迟", "interval": "间隔", "times": "次数", "data": "数据",
    "param": "参数", "params": "参数", "list": "列表", "array": "数组",
    "table": "表格", "map": "键值表", "obj": "对象", "object": "对象",
    "entity": "实体", "player": "玩家", "mob": "生物", "actor": "角色",
    "item": "道具", "block": "方块", "world": "世界", "area": "区域",
    "dir": "方向", "direction": "方向", "face": "朝向", "mode": "模式",
    "flag": "标志", "state": "状态", "status": "状态", "enable": "启用",
    "visible": "可见", "active": "激活", "isOn": "是否开启", "isSolid": "是否固体",
    "isFull": "是否满", "canUse": "能否使用", "offset": "偏移",
    "id": "ID", "ids": "ID", "guid": "GUID",
    # 补充：复合词片段
    "Ability": "能力", "Able": "可", "Act": "行为", "Action": "动作",
    "Asset": "资源", "Band": "频段", "Be": "", "Beat": "击败",
    "Callback": "回调", "Changed": "已改变", "Charge": "蓄力", "Click": "点击",
    "Collide": "碰撞", "Consume": "消耗", "Content": "内容", "Cut": "切割",
    "Def": "定义", "Desc": "描述", "Destruct": "销毁", "Developer": "开发者",
    "Dis": "禁用", "Disappear": "消失", "Element": "元素", "Enough": "足够",
    "Event": "事件", "Ex": "外部", "For": "给", "Fov": "视野", "Gen": "生成",
    "Goods": "商品", "Graphics": "图文", "Hit": "命中", "Hour": "小时",
    "In": "进入", "Increase": "增加", "Increases": "增加", "Input": "输入",
    "Inst": "实例", "Instance": "实例", "Interface": "界面", "Invate": "邀请",
    "Inviter": "邀请者", "Ix": "索引", "List": "列表", "Loader": "加载器",
    "Loader3": "3D加载器", "Lost": "失去", "Main": "主", "Make": "制作",
    "Mid": "中间", "Mobile": "移动端", "Motion": "动作", "Movement": "移动",
    "Nick": "昵称", "Nickname": "昵称", "Off": "关闭", "On": "开启",
    "One": "一格", "Out": "离开", "Pack": "背包", "Pane": "面板",
    "Part": "部件", "Prefab": "预制体", "Press": "按下", "Proj": "弹射物",
    "Ray": "射线", "Relation": "相对", "Rem": "移除", "Res": "资源",
    "Results": "结果", "Rule": "规则", "See": "看见", "Smooth": "平滑",
    "Space": "空间", "Stand": "站立", "Store": "商店", "Sub": "子",
    "System": "系统", "Template": "模板", "Touch": "触摸", "Trigger": "触发",
    "Vanishing": "消失", "V2": "", "A": "", "C": "", "D": "", "G": "",
    "H": "", "I": "", "P": "", "U": "", "X": "", "Z": "",
    # 缩写（大写）不拆分，单独映射
    "HP": "生命", "MP": "法力", "ID": "ID", "UI": "界面", "AI": "AI",
    "GUID": "GUID", "UUID": "UUID", "3D": "3D", "2D": "二维", "2": "",
    "3": "", "V": "", "CD": "冷却", "XZ": "平面",
}

# 参数名 -> 中文（用于积木输入行标签）
PARAM_ZH = {
    "x": "X", "y": "Y", "z": "Z",
    "worldId": "世界", "worldid": "世界", "blockid": "方块", "blockId": "方块",
    "playerId": "玩家", "playerid": "玩家", "mobId": "生物", "mobid": "生物",
    "entityId": "实体", "entityid": "实体", "itemId": "道具", "itemid": "道具",
    "actorId": "角色", "actorid": "角色", "areaId": "区域", "areaid": "区域",
    "uiId": "界面", "uiid": "界面", "timerId": "计时器", "timerid": "计时器",
    "buffId": "状态", "buffid": "状态", "skillId": "技能", "skillid": "技能",
    "teamId": "队伍", "teamid": "队伍", "roleId": "职业", "roleid": "职业",
    "mapId": "地图", "mapid": "地图", "type": "类型", "name": "名称",
    "value": "值", "count": "数量", "num": "数字", "number": "数字",
    "index": "索引", "key": "键", "text": "文本", "content": "内容",
    "msg": "消息", "message": "消息", "desc": "描述", "color": "颜色",
    "size": "尺寸", "length": "长度", "height": "高度", "width": "宽度",
    "radius": "半径", "angle": "角度", "speed": "速度", "pos": "位置",
    "position": "位置", "target": "目标", "source": "来源", "time": "时间",
    "duration": "时长", "delay": "延迟", "interval": "间隔", "times": "次数",
    "data": "数据", "param": "参数", "list": "列表", "array": "数组",
    "table": "表格", "map": "键值表", "obj": "对象", "object": "对象",
    "entity": "实体", "player": "玩家", "mob": "生物", "actor": "角色",
    "item": "道具", "block": "方块", "world": "世界", "area": "区域",
    "dir": "方向", "direction": "方向", "face": "朝向", "mode": "模式",
    "state": "状态", "status": "状态", "enable": "启用", "visible": "可见",
    "active": "激活", "offset": "偏移", "id": "ID", "ids": "ID",
    "flag": "标志", "isOn": "开启", "isSolid": "固体", "isFull": "满",
    "canUse": "可用", "damage": "伤害", "hp": "生命", "mp": "法力",
    "exp": "经验", "level": "等级", "cost": "消耗", "price": "价格",
    "weight": "重量", "scale": "缩放", "rot": "旋转", "rotation": "旋转",
    "dirId": "方向", "facing": "朝向", "shortcut": "快捷栏", "slot": "格子",
    "title": "标题", "label": "标签", "url": "链接", "path": "路径",
    "file": "文件", "fileName": "文件名", "ext": "扩展名", "fontSize": "字号",
    "row": "行", "col": "列", "x1": "X1", "y1": "Y1", "x2": "X2", "y2": "Y2",
    "min": "最小", "max": "最大", "step": "步长", "minValue": "最小值",
    "maxValue": "最大值", "default": "默认", "current": "当前",
    "from": "从", "to": "到", "start": "开始", "end": "结束",
    "op": "运算符", "unit": "单位", "format": "格式", "style": "样式",
    "align": "对齐", "anchor": "锚点", "priority": "优先级", "weight": "权重",
}

# 事件参数名 -> 中文（用于下拉框显示；值为英文参数名）
EVENT_PARAM_ZH = {
    "x": "x", "y": "y", "z": "z",
    "blockid": "方块ID", "worldId": "世界ID", "worldid": "世界ID",
    "playerid": "玩家ID", "playerId": "玩家ID", "mobid": "生物ID",
    "mobId": "生物ID", "entityid": "实体ID", "entityId": "实体ID",
    "itemid": "道具ID", "itemId": "道具ID", "areaid": "区域ID",
    "areaId": "区域ID", "actorid": "角色ID", "actorId": "角色ID",
    "uiid": "界面ID", "uiId": "界面ID", "timerid": "计时器ID",
    "timerId": "计时器ID", "buffid": "状态ID", "buffId": "状态ID",
    "weathergroupid": "天气组ID", "weathergroup": "天气组",
    "type": "类型", "name": "名称", "value": "值", "count": "数量",
    "index": "索引", "key": "键", "text": "文本", "content": "内容",
    "msg": "消息", "color": "颜色", "size": "尺寸", "speed": "速度",
    "pos": "位置", "position": "位置", "target": "目标", "source": "来源",
    "time": "时间", "duration": "时长", "data": "数据", "dir": "方向",
    "direction": "方向", "face": "朝向", "mode": "模式", "state": "状态",
    "id": "ID", "offset": "偏移", "angle": "角度", "distance": "距离",
    "damage": "伤害", "num": "数字", "bool": "布尔", "flag": "标志",
    "entity": "实体", "player": "玩家", "mob": "生物", "actor": "角色",
    "item": "道具", "block": "方块", "world": "世界", "area": "区域",
    "param": "参数", "list": "列表", "array": "数组", "table": "表格",
    "obj": "对象", "object": "对象", "slot": "格子", "shortcut": "快捷栏",
    "isOn": "开启", "isSolid": "固体", "canUse": "可用", "enable": "启用",
    "visible": "可见", "active": "激活", "status": "状态", "level": "等级",
    "hp": "生命", "mp": "法力", "exp": "经验", "teamid": "队伍ID",
    "roleid": "职业ID", "skillid": "技能ID", "mapid": "地图ID",
    "cost": "消耗", "price": "价格", "weight": "重量", "scale": "缩放",
    "rot": "旋转", "rotation": "旋转", "width": "宽度", "height": "高度",
    "length": "长度", "radius": "半径", "delay": "延迟", "interval": "间隔",
    "times": "次数", "progress": "进度", "rank": "排名", "score": "分数",
    "title": "标题", "label": "标签", "path": "路径", "row": "行",
    "col": "列", "min": "最小", "max": "最大", "step": "步长",
}


def _is_cjk(s):
    return any('\u4e00' <= ch <= '\u9fff' for ch in s)


def split_words(name):
    """按驼峰边界把标识符切成词片段（缩写如 HP/ID 不拆分）。"""
    import re
    parts = re.findall(r'[A-Z]+(?=[A-Z][a-z]|\d|$)|[A-Z]?[a-z]+|\d+', name)
    parts = [p for p in parts if p]
    return parts


def translate_name(name):
    """把驼峰标识符翻译成中文（best-effort），失败保留英文。"""
    if not name:
        return name
    # 已经是中文则原样返回
    if _is_cjk(name):
        return name
    # 整词优先
    if name in WORD_ZH:
        return WORD_ZH[name]
    parts = split_words(name)
    out = []
    ok = True
    for p in parts:
        if _is_cjk(p):
            out.append(p)
        elif p in WORD_ZH:
            out.append(WORD_ZH[p])
        else:
            ok = False
            out.append(p)
    return "".join(out) if ok else name


def module_zh(key, fallback=None):
    return MODULE_ZH.get(key, fallback or (key.capitalize() if key else ""))


def event_zh(desc, fallback_name):
    """由事件中文 desc 生成简短中文名。"""
    d = (desc or "").strip()
    # 去掉前缀“当”和后缀“时”
    if d.startswith("当"):
        d = d[1:].strip()
    if d.endswith("时"):
        d = d[:-1].strip()
    # 去除多余空格（中文文档里 "当 玩家 进入游戏" 有空格）
    d = d.replace(" ", "")
    if d:
        return d
    return translate_name(fallback_name)


def param_zh(name):
    if not name:
        return name
    if _is_cjk(name):
        return name
    return PARAM_ZH.get(name, name)


def event_param_zh(name):
    if not name:
        return name
    if _is_cjk(name):
        return name
    return EVENT_PARAM_ZH.get(name, name)
