/* 迷你积木编程 - 渲染逻辑 */
(function () {
  'use strict';

  const data = window.MiniBlockData;
  const BLOCKS = data.BLOCKS;
  const TOOLBOX = data.TOOLBOX;
  const eventParams = data.eventParams;
  const enumData = data.enumData;
  const eventsByType = data.eventsByType;
  const varApi = data.varApi || { functions: [], subcats: [] };
  const varBlockTypes = data.varBlockTypes || [];

  // ========== 迷你世界变量管理 ==========
  // 变量列表: [{id, type(普通/数组/二维表/KV表), scope(全局/玩家)}]
  // 存储在 localStorage，供「新建变量」与 varId 下拉使用
  const VARS_KEY = 'miniBlockVars';
  let varList = [];
  try {
    varList = JSON.parse(localStorage.getItem(VARS_KEY) || '[]');
  } catch (_) { varList = []; }

  function saveVars() {
    localStorage.setItem(VARS_KEY, JSON.stringify(varList));
  }

  // 变量类型中文 -> 匹配的子分类名（Data / Data.Array / Data.Table / Data.Map）
  const VAR_TYPE_SUB = {
    '普通': 'Data',
    '数组': 'Data.Array',
    '二维表': 'Data.Table',
    'KV表': 'Data.Map'
  };

  // 获取某子分类可用的变量ID列表（用于下拉）
  function varsForSub(sub) {
    return varList.filter(function (v) { return VAR_TYPE_SUB[v.type] === sub; });
  }

  // 变量ID下拉选项（动态生成，含「新建变量」选项）
  function varDropdown(sub) {
    const list = varsForSub(sub).map(function (v) {
      return [(v.scope === '玩家' ? '玩家·' : '全局·') + v.id + ' (' + v.type + ')', v.id];
    });
    list.push(['＋ 新建变量...', '__NEW__']);
    return list;
  }

  // 工具：slug（同 gen_blocks.py，把非字母数字下划线转下划线）
  function slug(s) {
    return String(s).replace(/[^A-Za-z0-9_]/g, '_');
  }

  // ========== 「迷你变量」分类内容（积木框） ==========
  // 「新建变量」按钮 + 每个变量的分组积木（预填 varId，可直接拖出）
  // 返回 flyout items 数组（含 kind:button/label/separator/block）
  function buildMiniVarCategory() {
    const items = [];
    // 顶部「新建变量」按钮（在积木框里，不拖到画布）
    items.push({ kind: 'button', text: '＋ 新建变量', callbackKey: 'CREATE_MINI_VAR' });
    items.push({ kind: 'separator' });
    // 每个变量：分组标题 + 该类型的所有 API 积木（预填 varId）
    if (!varList.length) {
      items.push({ kind: 'label', text: '尚无变量，点上方「＋ 新建变量」创建' });
      return items;
    }
    varList.forEach(function (v, idx) {
      const sub = VAR_TYPE_SUB[v.type] || 'Data';
      // 分组标题
      items.push({ kind: 'label', text: '📦 ' + v.id + '（' + v.type + (v.scope === '玩家' ? '·玩家' : '·全局') + '）' });
      // 该类型的 API 积木（cmd + expr），预填 varRef 字段为当前变量
      varApi.functions.forEach(function (fn) {
        if (fn.varSub !== sub) return;
        const luaMod = fn.luaModule || sub;
        const fields = {};
        (fn.params || []).forEach(function (p) {
          if (p.varRef) fields['V_' + p.name] = v.id;
        });
        // cmd 版
        const cmdType = 'mini_var_' + slug(luaMod) + '_' + slug(fn.name);
        if (BLOCKS[cmdType]) items.push({ kind: 'block', type: cmdType, fields: fields });
        // expr 版（有返回值才生成）
        const exprType = 'mini_var_expr_' + slug(luaMod) + '_' + slug(fn.name);
        if (BLOCKS[exprType]) items.push({ kind: 'block', type: exprType, fields: fields });
      });
      if (idx < varList.length - 1) items.push({ kind: 'separator' });
    });
    return items;
  }

  // 新建局部变量（local a）：用变量模态框输入变量名
  let localVarDialog = false;   // true = 局部变量模式（只填名字）
  let localVarFieldCb = null;

  function openLocalVarDialog(field) {
    localVarDialog = true;
    localVarFieldCb = field || null;
    // 初始化元素
    if (!varModalEl) {
      varModalEl = document.getElementById('varModal');
      varIdInput = document.getElementById('varIdInput');
      varOkBtn = document.getElementById('varOk');
      varCancelBtn = document.getElementById('varCancel');
      varCloseBtn = document.getElementById('varClose');
    }
    // 隐藏类型/作用域（局部变量不需要）
    varModalEl.querySelector('.var-type-block').style.display = 'none';
    varModalEl.querySelector('.var-scope-block').style.display = 'none';
    varModalEl.querySelector('.var-title').textContent = '📦 新建局部变量 (local a)';
    varModalEl.querySelector('.var-sub').textContent = '输入变量名，生成 local 声明';
    varModalEl.querySelector('.var-hint').textContent = '提示：变量名只能用字母、数字、下划线（如 a、score、count）';
    varIdInput.value = '';
    varIdInput.placeholder = '例如：a';
    varModalEl.hidden = false;
    document.body.classList.add('modal-open');
    setTimeout(function () { varIdInput.focus(); }, 50);
  }

  // 新建变量弹窗（默认类型由子分类推断；field 为触发下拉的字段，用于回填）
  let varDialogCb = null;   // 创建成功后回调（回填下拉字段）
  let varModalEl = null, varIdInput = null, varOkBtn = null, varCancelBtn = null, varCloseBtn = null;

  function openNewVarDialog(sub, field) {
    const defaultType = Object.keys(VAR_TYPE_SUB).find(function (k) { return VAR_TYPE_SUB[k] === sub; }) || '普通';
    // 初始化元素（懒加载）
    if (!varModalEl) {
      varModalEl = document.getElementById('varModal');
      varIdInput = document.getElementById('varIdInput');
      varOkBtn = document.getElementById('varOk');
      varCancelBtn = document.getElementById('varCancel');
      varCloseBtn = document.getElementById('varClose');
    }
    localVarDialog = false;
    localVarFieldCb = null;
    varDialogCb = field || null;
    varIdInput.value = '';
    varIdInput.placeholder = '例如：score';
    // 恢复显示类型/作用域
    varModalEl.querySelector('.var-type-block').style.display = '';
    varModalEl.querySelector('.var-scope-block').style.display = '';
    varModalEl.querySelector('.var-title').textContent = '📦 新建迷你世界变量';
    varModalEl.querySelector('.var-sub').textContent = '先填写变量 ID，调用时自动填入';
    varModalEl.querySelector('.var-hint').textContent = '提示：变量类型须与使用的接口匹配（普通用 Data，数组用 Data.Array，二维表用 Data.Table，KV表用 Data.Map）';
    // 默认选中类型（若子分类指定）
    const typeRadio = varModalEl.querySelector('input[name="vartype"][value="' + defaultType + '"]');
    if (typeRadio) typeRadio.checked = true;
    varModalEl.hidden = false;
    document.body.classList.add('modal-open');
    setTimeout(function () { varIdInput.focus(); }, 50);
  }

  function closeVarDialog() {
    if (varModalEl) {
      varModalEl.hidden = true;
      document.body.classList.remove('modal-open');
    }
    varDialogCb = null;
  }

  function confirmVarDialog() {
    const vid = (varIdInput.value || '').trim();
    if (!vid) {
      varIdInput.focus();
      varIdInput.style.borderColor = '#ef4444';
      setTimeout(function () { varIdInput.style.borderColor = ''; }, 1200);
      return;
    }
    if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(vid)) {
      alert('变量名只能使用字母、数字、下划线，且以字母或下划线开头');
      varIdInput.focus();
      return;
    }
    if (localVarDialog) {
      // 局部变量模式：创建 Blockly 变量
      let varId = null;
      try {
        const ws = Blockly.getMainWorkspace();
        const map = ws.getVariableMap();
        let v = map.getVariable(vid);
        if (!v) v = map.createVariable(vid);
        varId = v.getId();
      } catch (e) {
        alert('创建变量失败：' + e.message);
        return;
      }
      if (localVarFieldCb && localVarFieldCb.setValue && varId) {
        try { localVarFieldCb.setValue(varId); } catch (_) {}
      }
      localVarDialog = false;
      localVarFieldCb = null;
      closeVarDialog();
      generateCode();
      return;
    }
    if (varList.some(function (v) { return v.id === vid; })) {
      alert('变量 ID "' + vid + '" 已存在，请换一个');
      varIdInput.focus();
      return;
    }
    const typeSel = varModalEl.querySelector('input[name="vartype"]:checked');
    const scopeSel = varModalEl.querySelector('input[name="varscope"]:checked');
    const t = typeSel ? typeSel.value : '普通';
    const sc = scopeSel ? scopeSel.value : '全局';
    varList.push({ id: vid, type: t, scope: sc });
    saveVars();
    // 回填下拉字段
    if (varDialogCb && varDialogCb.setValue) {
      try { varDialogCb.setValue(vid); } catch (_) {}
    }
    closeVarDialog();
    // 刷新「迷你变量」积木框（新变量出现在分组里）
    refreshMiniVarFlyout();
    // 触发代码生成
    generateCode();
  }

  // 刷新「迷你变量」分类的积木框（新变量后更新积木框）
  // 不用 workspace.updateToolbox()（稳定挂起），也不用 refreshToolboxSelection()
  // （重显 flyout 时会触发递归导致挂起）。改为：
  //   1) 更新 Category 的 contents（updateFlyoutContents）
  //   2) 若当前正显示「迷你变量」，直接 fly.show(contents) 重显
  // 用 __mvRefreshing 防递归。
  let __mvRefreshing = false;
  function refreshMiniVarFlyout() {
    if (__mvRefreshing) return;
    __mvRefreshing = true;
    try {
      const tb = workspace && workspace.getToolbox ? workspace.getToolbox() : null;
      if (!tb) return;
      const items = tb.getToolboxItems ? tb.getToolboxItems() : [];
      let mvItem = null;
      for (const item of items) {
        if (item.getName && item.getName() === '迷你变量') { mvItem = item; break; }
      }
      if (!mvItem) return;
      const contents = buildMiniVarCategory();
      if (typeof mvItem.updateFlyoutContents === 'function') {
        // 重建 Category 的 flyoutItems_（解析按钮/标签/分隔线/积木）
        mvItem.updateFlyoutContents(contents);
      } else if (mvItem.toolboxItemDef_) {
        // 兜底：直接改定义
        mvItem.toolboxItemDef_.contents = contents;
      }
      // 若当前正显示「迷你变量」分类，直接重显 flyout
      const fly = workspace.getFlyout ? workspace.getFlyout() : null;
      const sel = tb.getSelectedItem ? tb.getSelectedItem() : null;
      if (fly && sel && sel.getName && sel.getName() === '迷你变量') {
        fly.show(contents);
      }
    } catch (e) {
      console.error('[refreshMiniVarFlyout] ERR ' + (e && e.message));
    } finally {
      __mvRefreshing = false;
    }
  }

  // 绑定变量模态框事件（在 DOM 就绪后）
  function bindVarModal() {
    const vm = document.getElementById('varModal');
    if (!vm) return;
    const ok = document.getElementById('varOk');
    const cancel = document.getElementById('varCancel');
    const close = document.getElementById('varClose');
    const input = document.getElementById('varIdInput');
    if (ok) ok.addEventListener('click', confirmVarDialog);
    if (cancel) cancel.addEventListener('click', closeVarDialog);
    if (close) close.addEventListener('click', closeVarDialog);
    if (input) input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') confirmVarDialog();
      if (e.key === 'Escape') closeVarDialog();
    });
    vm.addEventListener('mousedown', function (e) {
      if (e.target === vm) closeVarDialog();
    });
  }

  // ---------- 注册自定义积木定义 ----------
  function registerBlocks() {
    // 从数据生成的自定义积木
    for (const type of Object.keys(BLOCKS)) {
      if (Blockly.Blocks[type]) continue;
      const d = BLOCKS[type].def;
      Blockly.Blocks[type] = {
        init: function () {
          this.setColour(d.colour != null ? d.colour : 210);
          const label = d.zh || (d.label || type).replace('TriggerEvent.', '');
          if (d.kind === 'event') {
            this.setPreviousStatement(false);
            this.setNextStatement(true);
            // hat shape
            this.appendDummyInput().appendField(new Blockly.FieldLabel('⚡ ' + label));
            this.appendStatementInput('DO').setCheck(null);
            this.setTooltip(d.desc || '');
            this.setDeletable(true);
          } else if (d.kind === 'hat') {
            this.setPreviousStatement(false);
            this.setNextStatement(true);
            this.appendDummyInput().appendField(new Blockly.FieldLabel('⬛ ' + (d.zh || d.label || '函数')));
            if (type === 'mini_def') {
              this.appendDummyInput().appendField('名称')
                .appendField(new Blockly.FieldTextInput('MyFunc', function (v) {
                  return /^[A-Za-z_][A-Za-z0-9_]*$/.test(v) ? null : '只能使用字母数字和下划线';
                }), 'NAME');
              this.appendStatementInput('DO').setCheck(null);
            }
            this.setTooltip(d.desc || '');
          } else if (d.kind === 'cmd') {
            this.setPreviousStatement(true);
            this.setNextStatement(true);
            this.appendDummyInput().appendField(new Blockly.FieldLabel('▶ ' + label));
            for (const p of (d.params || [])) {
              if (p.varRef) {
                // 变量ID：下拉选择已创建变量（动态，含新建变量选项）
                const dd = new Blockly.FieldDropdown(function () {
                  return varDropdown(d.varSub);
                });
                dd.setValue = (function (orig) {
                  return function (val) {
                    if (val === '__NEW__') {
                      // 触发新建变量弹窗
                      openNewVarDialog(d.varSub, this);
                      return;
                    }
                    return orig.call(this, val);
                  };
                })(dd.setValue);
                this.appendDummyInput()
                  .appendField(new Blockly.FieldLabel((p.zh || p.name) + ': '))
                  .appendField(dd, 'V_' + p.name);
              } else {
                const inp = this.appendValueInput('A_' + p.name);
                inp.setCheck(null);
                inp.appendField(new Blockly.FieldLabel((p.zh || p.name) + ': '));
              }
            }
            this.setTooltip(d.desc || '');
          } else if (d.kind === 'expr' || d.kind === 'value') {
            this.setOutput(true, null);
            this.appendDummyInput().appendField(new Blockly.FieldLabel('◯ ' + label));
            for (const p of (d.params || [])) {
              if (p.varRef) {
                const dd = new Blockly.FieldDropdown(function () {
                  return varDropdown(d.varSub);
                });
                dd.setValue = (function (orig) {
                  return function (val) {
                    if (val === '__NEW__') {
                      openNewVarDialog(d.varSub, this);
                      return;
                    }
                    return orig.call(this, val);
                  };
                })(dd.setValue);
                this.appendDummyInput()
                  .appendField(new Blockly.FieldLabel((p.zh || p.name) + ': '))
                  .appendField(dd, 'V_' + p.name);
              } else {
                const inp = this.appendValueInput('A_' + p.name);
                inp.setCheck(null);
                inp.appendField(new Blockly.FieldLabel((p.zh || p.name) + ': '));
              }
            }
            this.setTooltip(d.desc || '');
          }
        }
      };
    }

    // ---------- 特殊积木 ----------
    // 事件参数取值
    Blockly.Blocks['mini_event_param'] = {
      init: function () {
        this.setOutput(true, null);
        this.appendDummyInput()
          .appendField('事件参数')
          .appendField(new Blockly.FieldDropdown(eventParams), 'PARAM');
        this.setColour(290);
        this.setTooltip('读取当前事件参数，例如 event.x');
      }
    };
    // 枚举取值（扁平选项，值为完整枚举名；显示中文描述）
    Blockly.Blocks['mini_enum'] = {
      init: function () {
        this.setOutput(true, null);
        const options = [];
        for (const ename of Object.keys(enumData)) {
          for (const v of enumData[ename]) {
            options.push([ename + ' · ' + (v.desc || v.value), v.value]);
          }
        }
        this.appendDummyInput()
          .appendField('枚举')
          .appendField(new Blockly.FieldDropdown(options), 'ENUM');
        this.setColour(30);
        this.setTooltip('选择枚举常量，例如 FaceDir.PosX');
      }
    };
    // 位置 {x,y,z}
    Blockly.Blocks['mini_pos'] = {
      init: function () {
        this.setOutput(true, null);
        this.appendValueInput('A_x').setCheck('Number').appendField('x:');
        this.appendValueInput('A_y').setCheck('Number').appendField('y:');
        this.appendValueInput('A_z').setCheck('Number').appendField('z:');
        this.setColour(30);
        this.setTooltip('位置坐标表 {x=, y=, z=}');
      }
    };
    // self
    Blockly.Blocks['mini_self'] = {
      init: function () {
        this.setOutput(true, null);
        this.appendDummyInput().appendField('self (组件)');
        this.setColour(160);
        this.setTooltip('当前组件对象');
      }
    };
    // 打印
    Blockly.Blocks['mini_print'] = {
      init: function () {
        this.setPreviousStatement(true);
        this.setNextStatement(true);
        this.appendValueInput('VALUE').setCheck(null).appendField('输出:');
        this.setColour(210);
        this.setTooltip('在控制台打印');
      }
    };
    // 等待
    Blockly.Blocks['mini_wait'] = {
      init: function () {
        this.setPreviousStatement(true);
        this.setNextStatement(true);
        this.appendValueInput('TIME').setCheck('Number').appendField('等待(秒):');
        this.setColour(210);
        this.setTooltip('等待指定时间（使用计时器）');
      }
    };
    // 注释
    Blockly.Blocks['mini_comment'] = {
      init: function () {
        this.setPreviousStatement(true);
        this.setNextStatement(true);
        this.appendDummyInput().appendField('//').appendField(new Blockly.FieldTextInput('注释'), 'TEXT');
        this.setColour(290);
        this.setTooltip('添加注释');
      }
    };
    // 调用自定义函数
    Blockly.Blocks['mini_call'] = {
      init: function () {
        this.setPreviousStatement(true);
        this.setNextStatement(true);
        this.appendDummyInput().appendField('调用函数')
          .appendField(new Blockly.FieldTextInput('MyFunc', function (v) {
            return /^[A-Za-z_][A-Za-z0-9_]*$/.test(v) ? v : null;   // 有效返回值，无效返回 null（拒绝）
          }), 'NAME');
        this.setColour(260);
        this.setTooltip('调用一个已定义的函数 self:MyFunc()');
      }
    };
    // 新建局部变量（local a）：文本输入变量名，生成顶部 local 声明
    Blockly.Blocks['mini_local_var'] = {
      init: function () {
        this.setPreviousStatement(true);
        this.setNextStatement(true);
        this.appendDummyInput()
          .appendField('新建变量')
          .appendField(new Blockly.FieldTextInput('a', function (v) {
            // 校验器：有效返回值，无效返回 null（拒绝）；提交时自动创建 Blockly 变量
            if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(v)) return null;
            try {
              const blk = this.getSourceBlock();
              const ws = blk && blk.workspace;
              const map = ws && ws.getVariableMap ? ws.getVariableMap() : null;
              if (map && !map.getVariable(v)) map.createVariable(v);
            } catch (_) {}
            return v;
          }), 'NAME');
        this.setColour(330);
        this.setTooltip('新建一个局部变量（生成 local a），在文本框输入变量名');
      }
    };
    // 新建变量（点击弹窗）
    Blockly.Blocks['mini_var_new'] = {
      init: function () {
        this.setPreviousStatement(true);
        this.setNextStatement(true);
        // 变量选择下拉：选择已有变量或新建
        const dd = new Blockly.FieldDropdown(function () {
          const list = varList.map(function (v) {
            return [(v.scope === '玩家' ? '玩家·' : '全局·') + v.id + ' (' + v.type + ')', v.id];
          });
          list.push(['＋ 新建变量...', '__NEW__']);
          if (!varList.length) list.unshift(['（未创建变量，点＋新建）', '__NEW__']);
          return list;
        });
        dd.setValue = (function (orig) {
          return function (val) {
            if (val === '__NEW__') {
              openNewVarDialog(null, this);
              return;
            }
            this.setFieldValue(val, 'VARID');
            return orig.call(this, val);
          };
        })(dd.setValue);
        this.appendDummyInput().appendField('📦 新建变量')
          .appendField(dd, 'VARID');
        this.setColour(330);
        this.setTooltip('新建迷你世界变量（普通/数组/二维表/KV表），先填写变量ID');
      }
    };
    // 变量ID取值（下拉选择已创建变量）
    Blockly.Blocks['mini_var_id'] = {
      init: function () {
        this.setOutput(true, null);
        const dd = new Blockly.FieldDropdown(function () {
          // 所有变量（不限类型）
          const list = varList.map(function (v) {
            return [(v.scope === '玩家' ? '玩家·' : '全局·') + v.id + ' (' + v.type + ')', v.id];
          });
          list.push(['＋ 新建变量...', '__NEW__']);
          return list;
        });
        dd.setValue = (function (orig) {
          return function (val) {
            if (val === '__NEW__') {
              openNewVarDialog(null, this);
              return;
            }
            return orig.call(this, val);
          };
        })(dd.setValue);
        this.appendDummyInput().appendField('变量ID').appendField(dd, 'VARID');
        this.setColour(330);
        this.setTooltip('选择已创建的变量ID');
      }
    };
  }

  // ---------- 注册 Lua 生成器 ----------
  function registerGenerators() {
    window.MiniLua.register(Blockly);
    // 自定义函数调用
    Blockly.Lua.forBlock['mini_call'] = function (block) {
      const name = block.getFieldValue('NAME') || 'MyFunc';
      return 'self:' + name + '()\n';
    };
    // 注释
    Blockly.Lua.forBlock['mini_comment'] = function (block) {
      const txt = block.getFieldValue('TEXT') || '';
      return '-- ' + txt + '\n';
    };
  }

  // ---------- 工具箱 ----------
  function buildToolbox() {
    // 在函数库模块前插入 常用 分类
    const common = {
      kind: 'category', name: '常用', colour: '230', contents: [
        { kind: 'block', type: 'mini_print' },
        { kind: 'block', type: 'mini_wait' },
        { kind: 'block', type: 'mini_comment' },
        { kind: 'block', type: 'math_number' },
        { kind: 'block', type: 'text' }
      ]
    };
    const toolbox = [common].concat(TOOLBOX);
    // 填充「迷你变量」分类内容（新建变量按钮 + 变量分组积木）
    for (const cat of toolbox) {
      if (cat.name === '迷你变量') cat.contents = buildMiniVarCategory();
    }
    return {
      kind: 'categoryToolbox',
      contents: toolbox
    };
  }

  // ---------- 生成代码 ----------
  function generateCode() {
    try {
      const code = window.MiniLua.generate(Blockly, workspace);
      codeArea.value = code;
      status.textContent = '✓ 已生成';
      status.className = 'status ok';
    } catch (e) {
      codeArea.value = '-- 生成出错: ' + e.message + '\n-- ' + (e.stack || '').split('\n').slice(0, 4).join('\n-- ');
      status.textContent = '✗ 生成出错';
      status.className = 'status err';
    }
  }

  // ---------- 初始化 ----------
  let workspace;
  const codeArea = document.getElementById('codeArea');
  const status = document.getElementById('status');

  registerBlocks();
  registerGenerators();
  bindVarModal();

  const toolbox = buildToolbox();

  workspace = Blockly.inject('blocklyDiv', {
    toolbox: toolbox,
    renderer: 'zelos',
    grid: { spacing: 24, length: 3, colour: '#ccc', snap: true },
    zoom: { controls: true, wheel: true, startScale: 0.8, maxScale: 2, minScale: 0.4 },
    move: { scrollbars: true, drag: true, wheel: false },
    trashcan: true,
    sounds: false
  });

  // 注册「新建变量」按钮回调（积木框「＋ 新建变量」点击时弹窗）
  try {
    if (workspace && workspace.registerButtonCallback) {
      workspace.registerButtonCallback('CREATE_MINI_VAR', function () {
        openNewVarDialog(null, null);
      });
    }
  } catch (e) {
    console.error('register CREATE_MINI_VAR failed:', e && e.message);
  }

  // 默认放置一个启动积木
  workspace.addChangeListener(function (e) {
    if (e.isUiEvent) return;
    generateCode();
  });

  // 事件
  const btnNew = document.getElementById('btn-new');
  const btnOpen = document.getElementById('btn-open');
  const btnSave = document.getElementById('btn-save');
  const btnExport = document.getElementById('btn-export');
  const btnCopy = document.getElementById('btn-copy');

  btnNew.onclick = function () {
    if (confirm('确定清空当前所有积木？')) {
      workspace.clear();
      generateCode();
    }
  };
  btnOpen.onclick = function () {
    if (window.miniApp) window.miniApp.openProject();
  };
  btnSave.onclick = function () {
    if (window.miniApp) {
      const state = Blockly.serialization.workspaces.save(workspace);
      window.miniApp.saveProject(JSON.stringify(state, null, 2));
    }
  };
  btnExport.onclick = function () {
    if (window.miniApp) window.miniApp.saveLua(codeArea.value);
  };
  btnCopy.onclick = function () {
    navigator.clipboard.writeText(codeArea.value).then(function () {
      status.textContent = '✓ 已复制';
      status.className = 'status ok';
    });
  };

  // 从主进程接收
  if (window.miniApp) {
    window.miniApp.onProjectOpened(function (res) {
      try {
        const state = JSON.parse(res.data);
        Blockly.serialization.workspaces.load(state, workspace);
        generateCode();
        status.textContent = '✓ 已导入 ' + res.path;
        status.className = 'status ok';
      } catch (e) {
        status.textContent = '✗ 导入失败';
        status.className = 'status err';
      }
    });
    window.miniApp.onMenu(function (action) {
      if (action === 'export') btnExport.click();
      else if (action === 'import') btnOpen.click();
      else if (action === 'wiki') {
        const w = window.open('https://dev-wiki.mini1.cn/ugc-wiki/', '_blank');
      }
    });
  }

  // 初始生成
  generateCode();

  // 自动布局
  window.addEventListener('resize', function () {
    if (window.Blockly && workspace) Blockly.svgResize(workspace);
  });

  // 暴露生成函数（供测试/外部调用）
  window.MiniGenerate = generateCode;

  // 暴露变量管理（供测试/外部调用）
  window.MiniVars = {
    list: function () { return varList; },
    find: function (id) { return varList.find(function (v) { return v.id === id; }) || null; },
    add: function (id, type, scope) {
      varList.push({ id: id, type: type, scope: scope });
      saveVars();
      refreshMiniVarFlyout();
    },
    reload: function () {
      try { varList = JSON.parse(localStorage.getItem(VARS_KEY) || '[]'); } catch (_) { varList = []; }
      refreshMiniVarFlyout();
      generateCode();
    },
    openDialog: function (sub, field) { openNewVarDialog(sub, field); },
    openLocalVar: function (field) { openLocalVarDialog(field); },
    confirmDialog: function () { confirmVarDialog(); }
  };

  // ========== 迷你世界 ID 库 查询面板 ==========
  const ID_LIB = window.MiniIDLibrary || { categories: [] };
  const idModal = document.getElementById('idModal');
  const idClose = document.getElementById('idClose');
  const idBtn = document.getElementById('btn-id');
  const idCat = document.getElementById('idCat');
  const idSearch = document.getElementById('idSearch');
  const idTotal = document.getElementById('idTotal');
  const idStats = document.getElementById('idStats');
  const idList = document.getElementById('idList');

  // 限制最多渲染的结果条数（避免一次渲染 2 万条卡死）
  const ID_MAX_RESULTS = 300;
  let idSearchTimer = null;

  function copyText(txt) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(txt).then(function () { return true; })
        .catch(function () { return fallbackCopy(txt); });
    }
    return Promise.resolve(fallbackCopy(txt));
  }
  function fallbackCopy(txt) {
    try {
      const ta = document.createElement('textarea');
      ta.value = txt;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (_) { return false; }
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  // 填充分类下拉
  function fillIdCategories() {
    idCat.innerHTML = '';
    for (const c of ID_LIB.categories) {
      const opt = document.createElement('option');
      opt.value = c.name;
      opt.textContent = c.name + '（' + Object.keys(c.ids).length + '）';
      idCat.appendChild(opt);
    }
    if (ID_LIB.categories.length) {
      idCat.value = ID_LIB.categories[0].name;
    }
    const total = ID_LIB.categories.reduce(function (s, c) { return s + Object.keys(c.ids).length; }, 0);
    idTotal.textContent = '共 ' + total.toLocaleString() + ' 个 ID';
  }

  // 当前选中的分类数据
  function currentCatIds() {
    const name = idCat.value;
    const c = ID_LIB.categories.find(function (x) { return x.name === name; });
    return c ? c.ids : {};
  }

  // 渲染结果列表
  function renderIdList(query, copymode) {
    const ids = currentCatIds();
    const q = (query || '').trim().toLowerCase();
    const rows = [];
    if (!q) {
      // 无关键词：显示前 ID_MAX_RESULTS 条
      let i = 0;
      for (const id in ids) {
        if (i++ >= ID_MAX_RESULTS) break;
        rows.push({ id: id, name: ids[id] });
      }
      idStats.textContent = '显示前 ' + rows.length + ' 条（输入关键词搜索，共 ' + Object.keys(ids).length + ' 条）';
    } else {
      // 名称子串 或 ID 前缀 匹配
      let count = 0;
      for (const id in ids) {
        const name = ids[id];
        const nameHit = name && name.toLowerCase().indexOf(q) !== -1;
        const idHit = id.indexOf(q) === 0 || id.toLowerCase().indexOf(q) !== -1;
        if (nameHit || idHit) {
          rows.push({ id: id, name: name });
          if (++count >= ID_MAX_RESULTS) break;
        }
      }
      const total = rows.length;
      idStats.textContent = total >= ID_MAX_RESULTS
        ? '找到 ' + total + ' 条（已显示前 ' + ID_MAX_RESULTS + ' 条，请细化关键词）'
        : '找到 ' + total + ' 条';
    }

    idList.innerHTML = '';
    if (!rows.length) {
      const empty = document.createElement('div');
      empty.className = 'id-empty';
      empty.textContent = '未找到匹配的 ID';
      idList.appendChild(empty);
      return;
    }

    const frag = document.createDocumentFragment();
    for (const r of rows) {
      const row = document.createElement('div');
      row.className = 'id-row';
      row.title = '点击复制 ' + (copymode === 'id' ? 'ID：' + r.id : '名称(ID)：' + r.name + '(' + r.id + ')');
      const idSpan = document.createElement('span');
      idSpan.className = 'id-num';
      idSpan.textContent = r.id;
      const nameSpan = document.createElement('span');
      nameSpan.className = 'id-name';
      nameSpan.textContent = r.name || '（未命名）';
      const copyHint = document.createElement('span');
      copyHint.className = 'id-copyhint';
      copyHint.textContent = copymode === 'id' ? '复制ID' : '复制名称';
      row.appendChild(idSpan);
      row.appendChild(nameSpan);
      row.appendChild(copyHint);
      row.addEventListener('click', function () {
        const payload = copymode === 'id' ? r.id : (r.name + '(' + r.id + ')');
        copyText(payload).then(function (ok) {
          const old = row.title;
          row.classList.add('copied');
          copyHint.textContent = '已复制✓';
          setTimeout(function () {
            row.classList.remove('copied');
            copyHint.textContent = copymode === 'id' ? '复制ID' : '复制名称';
            row.title = old;
          }, 900);
        });
      });
      frag.appendChild(row);
    }
    idList.appendChild(frag);
  }

  // 防抖搜索
  function scheduleSearch() {
    clearTimeout(idSearchTimer);
    idSearchTimer = setTimeout(function () {
      const mode = (document.querySelector('input[name="idcopymode"]:checked') || {}).value || 'id';
      renderIdList(idSearch.value, mode);
    }, 150);
  }

  function openIdModal() {
    fillIdCategories();
    idSearch.value = '';
    renderIdList('', 'id');
    idModal.hidden = false;
    document.body.classList.add('modal-open');
    idSearch.focus();
  }
  function closeIdModal() {
    idModal.hidden = true;
    document.body.classList.remove('modal-open');
  }

  if (idBtn) {
    idBtn.addEventListener('click', openIdModal);
    idClose.addEventListener('click', closeIdModal);
    // 点击遮罩关闭
    idModal.addEventListener('mousedown', function (e) {
      if (e.target === idModal) closeIdModal();
    });
    // Esc 关闭
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !idModal.hidden) closeIdModal();
    });
    // 分类切换
    idCat.addEventListener('change', function () {
      const mode = (document.querySelector('input[name="idcopymode"]:checked') || {}).value || 'id';
      renderIdList(idSearch.value, mode);
    });
    // 搜索
    idSearch.addEventListener('input', scheduleSearch);
    // 复制模式切换
    document.querySelectorAll('input[name="idcopymode"]').forEach(function (r) {
      r.addEventListener('change', function () {
        const mode = (document.querySelector('input[name="idcopymode"]:checked') || {}).value || 'id';
        renderIdList(idSearch.value, mode);
      });
    });
  }

  // 示例：默认生成一个简单示例脚本（首次打开）
  function loadExample() {
    const example = {
      blocks: {
        languageVersion: 0,
        blocks: [
          {
            type: 'mini_start',
            x: 40, y: 40,
            inputs: {
              DO: {
                block: {
                  type: 'mini_comment',
                  fields: { TEXT: '示例：当玩家点击草块(100)时，替换为钛合金(452)' },
                  next: {
                    block: {
                      type: 'mini_print',
                      inputs: { VALUE: { block: { type: 'text', fields: { TEXT: '脚本已启动！' } } } }
                    }
                  }
                }
              }
            }
          },
          {
            type: 'mini_event_PlayerClickBlock',
            x: 40, y: 300,
            inputs: {
              DO: {
                block: {
                  type: 'mini_cmd_Block_ReplaceBlock',
                  inputs: {
                    A_blockid: { block: { type: 'math_number', fields: { NUM: 452 } } },
                    A_x: { block: { type: 'mini_event_param', fields: { PARAM: 'x' } } },
                    A_y: { block: { type: 'mini_event_param', fields: { PARAM: 'y' } } },
                    A_z: { block: { type: 'mini_event_param', fields: { PARAM: 'z' } } }
                  }
                }
              }
            }
          }
        ]
      }
    };
    try {
      Blockly.serialization.workspaces.load(example, workspace);
      generateCode();
    } catch (e) {
      console.warn('示例加载失败', e);
    }
  }
  loadExample();
})();
