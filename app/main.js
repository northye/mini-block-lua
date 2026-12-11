const { app, BrowserWindow, Menu, dialog, ipcMain } = require('electron');
const path = require('path');
const fs = require('fs');

let win = null;

function createWindow() {
  win = new BrowserWindow({
    width: 1440,
    height: 900,
    minWidth: 1000,
    minHeight: 640,
    title: '迷你积木编程 - Mini Block Lua',
    backgroundColor: '#f4f6f9',
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      preload: path.join(__dirname, 'preload.js')
    }
  });
  win.setMenuBarVisibility(true);
  win.loadFile('index.html');

  // 捕获渲染进程日志（调试用）
  const logPath = path.join(__dirname, 'renderer.log');
  win.webContents.on('console-message', (e, level, message, line, sourceId) => {
    try { fs.appendFileSync(logPath, `[console] ${message}\n`); } catch (_) {}
  });

  // 测试模式：加载完成后读取生成的代码并退出
  if (process.env.MINI_TEST) {
    win.webContents.on('did-finish-load', async () => {
      try {
        await new Promise(r => setTimeout(r, 2000));
        const result = await win.webContents.executeJavaScript(
          `(() => {
            const out = {};
            try {
              const ws = Blockly.getMainWorkspace();
              ws.clear();
              const b = (type, x, y) => { const blk = ws.newBlock(type); blk.initSvg(); blk.render(); blk.moveBy(x||0, y||0); return blk; };

              // OnStart: comment + if(x>10) then Chat:SendSystemMsg
              const start = b('mini_start', 0, 0);
              const cmt = b('mini_comment'); cmt.setFieldValue('当玩家进入游戏时欢迎', 'TEXT');
              const chatb = b('mini_cmd_Chat_SendSystemMsg');
              const msg = b('text'); msg.setFieldValue('欢迎来到迷你世界！', 'TEXT');
              chatb.getInput('A_content').connection.connect(msg.outputConnection);
              start.getInput('DO').connection.connect(cmt.previousConnection);
              cmt.nextConnection.connect(chatb.previousConnection);

              // Timer + Enum (loose)
              const enumB = b('mini_enum'); enumB.setFieldValue('ObjType.Mob', 'ENUM');
              const tcreate = b('mini_cmd_Timer_CreateTimer');
              const tname = b('text'); tname.setFieldValue('我的计时器', 'TEXT');
              tcreate.getInput('A_name').connection.connect(tname.outputConnection);
              chatb.nextConnection.connect(tcreate.previousConnection);

              // PlayerClickBlock: if blockid==100 then ReplaceBlock
              const ev = b('mini_event_PlayerClickBlock', 0, 200);
              const ifb = b('controls_if');
              const cmp = b('logic_compare'); cmp.setFieldValue('EQ', 'OP');
              const p1 = b('mini_event_param'); p1.setFieldValue('blockid', 'PARAM');
              const num100 = b('math_number'); num100.setFieldValue(100, 'NUM');
              cmp.getInput('A').connection.connect(p1.outputConnection);
              cmp.getInput('B').connection.connect(num100.outputConnection);
              ifb.getInput('IF0').connection.connect(cmp.outputConnection);
              const rep = b('mini_cmd_Block_ReplaceBlock');
              const num452 = b('math_number'); num452.setFieldValue(452, 'NUM');
              rep.getInput('A_blockid').connection.connect(num452.outputConnection);
              const px = b('mini_event_param'); px.setFieldValue('x', 'PARAM');
              const py = b('mini_event_param'); py.setFieldValue('y', 'PARAM');
              const pz = b('mini_event_param'); pz.setFieldValue('z', 'PARAM');
              rep.getInput('A_x').connection.connect(px.outputConnection);
              rep.getInput('A_y').connection.connect(py.outputConnection);
              rep.getInput('A_z').connection.connect(pz.outputConnection);
              ifb.getInput('DO0').connection.connect(rep.previousConnection);
              ev.getInput('DO').connection.connect(ifb.previousConnection);

              // GameAnyPlayerEnterGame event with a while loop + variable + enum
              const ev2 = b('mini_event_GameAnyPlayerEnterGame', 0, 420);
              const loop = b('controls_repeat_ext');
              const times = b('math_number'); times.setFieldValue(3, 'NUM');
              loop.getInput('TIMES').connection.connect(times.outputConnection);
              const setv = b('variables_set');
              const vfield = ws.getVariableMap().createVariable('计数');
              setv.setFieldValue(vfield.getId(), 'VAR');
              const add = b('math_arithmetic'); add.setFieldValue('ADD', 'OP');
              const one = b('math_number'); one.setFieldValue(1, 'NUM');
              const getv = b('variables_get'); getv.setFieldValue(vfield.getId(), 'VAR');
              add.getInput('A').connection.connect(getv.outputConnection);
              add.getInput('B').connection.connect(one.outputConnection);
              setv.getInput('VALUE').connection.connect(add.outputConnection);
              loop.getInput('DO').connection.connect(setv.previousConnection);
              ev2.getInput('DO').connection.connect(loop.previousConnection);

              // 局部变量 a（英文）：首次赋值应生成 local a = ...
              const seta = b('variables_set', 0, 560);
              const vfa = ws.getVariableMap().createVariable('a');
              seta.setFieldValue(vfa.getId(), 'VAR');
              const numa = b('math_number'); numa.setFieldValue(10, 'NUM');
              seta.getInput('VALUE').connection.connect(numa.outputConnection);
              // 再次赋值 a（应为 a = ...，不再 local）
              const seta2 = b('variables_set', 0, 600);
              seta2.setFieldValue(vfa.getId(), 'VAR');
              const numa2 = b('math_number'); numa2.setFieldValue(20, 'NUM');
              seta2.getInput('VALUE').connection.connect(numa2.outputConnection);

              // mini_local_var 积木：声明局部变量 b（顶部统一 local 声明）
              const lv = b('mini_local_var', 0, 640);
              lv.setFieldValue('b', 'NAME');
              // 调试：验证字段值和变量映射
              out.debugLV = {
                fieldVal: lv.getFieldValue('NAME'),
                mapVars: ws.getVariableMap().getAllVariables().map(function (v) { return v.name; })
              };

              // ---- 变量 API 测试（迷你世界变量：新建+调用自动填ID） ----
              if (${process.env.MINI_TEST_VAR ? 'true' : 'false'}) {
                // 模拟已创建的变量（写 localStorage 供下拉使用）
                localStorage.setItem('miniBlockVars', JSON.stringify([
                  {id:'score', type:'普通', scope:'全局'},
                  {id:'arr', type:'数组', scope:'全局'},
                  {id:'tbl', type:'二维表', scope:'玩家'}
                ]));
                // 重新加载变量列表（renderer 已初始化，直接调用暴露的刷新）
                if (window.MiniVars && window.MiniVars.reload) window.MiniVars.reload();

                // 变量写入积木 Data:SetValue(score, nil, 100)
                const vset = b('mini_var_Data_SetValue', 0, 660);
                // varId 下拉字段设置
                vset.setFieldValue('score', 'V_varId');
                const v100 = b('math_number'); v100.setFieldValue(100, 'NUM');
                vset.getInput('A_value').connection.connect(v100.outputConnection);

                // 变量读取积木 Data:GetValue(score, nil) 作为表达式
                const vget = b('mini_var_expr_Data_GetValue', 0, 700);

                // 数组写入 Data.Array:SetValue(arr, nil, 44, 1)
                const aset = b('mini_var_Data_Array_SetValue', 0, 740);
                aset.setFieldValue('arr', 'V_varId');
                const a44 = b('math_number'); a44.setFieldValue(44, 'NUM');
                aset.getInput('A_value').connection.connect(a44.outputConnection);
                const a1 = b('math_number'); a1.setFieldValue(1, 'NUM');
                aset.getInput('A_index').connection.connect(a1.outputConnection);

                // 二维表读取 Data.Table:GetValue(tbl, nil, 2, 2)
                const tget = b('mini_var_expr_Data_Table_GetValue', 0, 780);
                tget.setFieldValue('tbl', 'V_varId');
                const t2 = b('math_number'); t2.setFieldValue(2, 'NUM');
                tget.getInput('A_row').connection.connect(t2.outputConnection);
                tget.getInput('A_col').connection.connect(t2.outputConnection);

                // 变量ID取值积木
                const vid = b('mini_var_id', 0, 820);
                vid.setFieldValue('score', 'VARID');

                // 玩家变量写入（tbl 是「玩家」作用域，playerId 应自动生成 Player:GetHostUin()）
                const pset = b('mini_var_Data_Table_SetValue', 0, 880);
                pset.setFieldValue('tbl', 'V_varId');
                const row2 = b('math_number'); row2.setFieldValue(1, 'NUM');
                pset.getInput('A_row').connection.connect(row2.outputConnection);
                pset.getInput('A_col').connection.connect(row2.outputConnection);
                const pv = b('math_number'); pv.setFieldValue(99, 'NUM');
                pset.getInput('A_value').connection.connect(pv.outputConnection);

                out.varBlocks = { set: vset.getFieldValue('V_varId'), get: vget.getFieldValue('V_varId'),
                                  aset: aset.getFieldValue('V_varId'), tget: tget.getFieldValue('V_varId'),
                                  pset: pset.getFieldValue('V_varId') };
                // 调试：变量积木是否独立 top block
                out.varTop = ws.getTopBlocks(true).map(function (b) { return b.type; }).filter(function (t) { return t.indexOf('var') !== -1; });
              }

                // 显式重新生成
              if (typeof MiniGenerate === 'function') MiniGenerate();

              // 打开变量模态框（验证 Electron 下可显示）
              if (window.MiniVars && window.MiniVars.openDialog) window.MiniVars.openDialog('Data', null);
              out.varModalOpen = !(document.getElementById('varModal') || {}).hidden;
              out.varModalVisible = (document.getElementById('varModal') || { offsetParent: null }).offsetParent !== null;

              out.Blockly = true;
              out.MiniBlockData = true;
              out.MiniLua = true;
              const area = document.getElementById('codeArea');
              out.code = area ? area.value : '';
              out.blocks = ws.getAllBlocks(false).length;
            } catch (e) { out.error = e.message + '\\n' + (e.stack||''); }
            return out;
          })()`
        );
        fs.writeFileSync(path.join(__dirname, 'test-output.json'), JSON.stringify(result, null, 2), 'utf-8');
        console.log('MINI_TEST_RESULT', JSON.stringify(result).slice(0, 4000));
      } catch (e) {
        console.log('MINI_TEST_ERROR', e.message);
      }
      app.quit();
    });
  }

  // 迷你变量分类 flyout 测试：新建按钮 + 变量分组
  if (process.env.MINI_TEST_MINIVAR) {
    let done = false;
    setTimeout(() => { try { if (!done) app.quit(); } catch (_) {} }, 90000);
    const timer = setInterval(async () => {
      if (done) return;
      try {
        const ready = await win.webContents.executeJavaScript(
          '!!(window.MiniVars && Blockly.getMainWorkspace())'
        );
        if (!ready) return;
        done = true;
        clearInterval(timer);
        win.show();   // Blockly 延迟渲染依赖 requestAnimationFrame，隐藏窗口不触发
        await new Promise(r => setTimeout(r, 800));
        const result = await win.webContents.executeJavaScript(
          `(async () => {
            const out = {};
            try {
              const ws = Blockly.getMainWorkspace();
              // 预置变量（先清空 localStorage 避免跨运行累积）
              localStorage.removeItem('miniBlockVars');
              window.MiniVars.reload();
              window.MiniVars.add('score', '普通', '全局');
              window.MiniVars.add('arr', '数组', '玩家');
              window.MiniVars.reload();
              // 选中「迷你变量」分类
              const tb = ws.getToolbox();
              const items = tb.getToolboxItems();
              const mvIdx = items.findIndex(function (i) { return i.getName && i.getName() === '迷你变量'; });
              out.catFound = mvIdx >= 0;
              if (mvIdx >= 0) tb.selectItemByPosition(mvIdx);
              try { Blockly.renderManagement.finishQueuedRenders(); } catch (_) {}
              await new Promise(r => setTimeout(r, 500));
              // 读取 flyout 内容
              const fly = ws.getFlyout();
              const contents = fly ? fly.getContents() : [];
              out.contentTypes = contents.map(function (c) {
                if (c.type === 'button') return 'button:' + (c.button.text || '?');
                if (c.type === 'block') return 'block:' + c.block.type;
                return c.type;
              });
              out.buttons = contents.filter(function (c) { return c.type === 'button'; }).map(function (c) { return c.button.text || '?'; });
              out.blockTypes = contents.filter(function (c) { return c.type === 'block'; }).map(function (c) { return c.block.type; });
              // 检查预填的 varId
              const setBlocks = contents.filter(function (c) { return c.type === 'block' && c.block.type === 'mini_var_Data_SetValue'; });
              out.prefill = setBlocks.map(function (c) { return c.block.getFieldValue('V_varId'); });
            } catch (e) { out.error = e.message + '\\n' + (e.stack || ''); }
            return out;
          })()`
        );
        fs.writeFileSync(path.join(__dirname, 'test-output.json'), JSON.stringify(result, null, 2), 'utf-8');
        console.log('MINI_TEST_MINIVAR_RESULT', JSON.stringify(result).slice(0, 5000));
      } catch (e) {
        fs.writeFileSync(path.join(__dirname, 'test-output.json'), JSON.stringify({ error: e.message + '\\n' + (e.stack || '') }, null, 2), 'utf-8');
        console.log('MINI_TEST_MINIVAR_ERROR', e.message);
      }
      app.quit();
    }, 500);
  }

  // 截图模式：加载完成后捕获窗口为 PNG 并退出（开发用）
  if (process.env.MINI_CAPTURE) {
    let capturing = false;
    // 看门狗：40 秒后强制退出
    setTimeout(() => { try { app.quit(); } catch (_) {} }, 100000);
    const timer = setInterval(async () => {
      if (capturing) return;
      try {
        const ready = await win.webContents.executeJavaScript(
          '!!(window.MiniGenerate && document.getElementById("codeArea") && document.getElementById("codeArea").value.length > 0)'
        );
        if (ready) {
          capturing = true;
          clearInterval(timer);
          win.show();
          // 可选：展开指定工具箱分类（便于截图验证）
          const expandCat = process.env.MINI_CAPTURE_CAT;
          if (expandCat) {
            try {
              await win.webContents.executeJavaScript(
                `(() => {
                  const ws = Blockly.getMainWorkspace();
                  const tb = ws.getToolbox();
                  const items = tb.getToolboxItems ? tb.getToolboxItems() : [];
                  const idx = items.findIndex(function (i) { return i.getName && i.getName() === ${JSON.stringify(expandCat)}; });
                  if (idx >= 0 && tb.selectItemByPosition) tb.selectItemByPosition(idx);
                  return idx >= 0;
                })()`
              );
              await new Promise(r => setTimeout(r, 1200));
            } catch (_) {}
          }
          // 可选：打开 ID 库面板并填入搜索词（验证 ID 面板）
          const idSearchTerm = process.env.MINI_CAPTURE_ID;
          if (idSearchTerm) {
            try {
              await win.webContents.executeJavaScript(
                `(() => {
                  const btn = document.getElementById('btn-id');
                  if (btn) btn.click();
                  const s = document.getElementById('idSearch');
                  if (s) { s.value = ${JSON.stringify(idSearchTerm)}; s.dispatchEvent(new Event('input', {bubbles:true})); }
                  return true;
                })()`
              );
              // 轮询直到搜索生效（统计出现“找到”）
              for (let i = 0; i < 20; i++) {
                const done = await win.webContents.executeJavaScript(
                  `(() => { const st = document.getElementById('idStats'); return st ? st.textContent.indexOf('找到') !== -1 : false; })()`
                );
                if (done) break;
                await new Promise(r => setTimeout(r, 200));
              }
              await new Promise(r => setTimeout(r, 300));
            } catch (_) {}
          }
          // 可选：预置变量并放置变量积木到画布（验证变量功能）
          if (process.env.MINI_CAPTURE_VAR) {
            try {
              await win.webContents.executeJavaScript(
                `(() => {
                  if (window.MiniVars) {
                    window.MiniVars.add('score', '普通', '全局');
                    window.MiniVars.add('arr', '数组', '全局');
                    window.MiniVars.add('tbl', '二维表', '玩家');
                    window.MiniVars.reload();
                  }
                  const ws = Blockly.getMainWorkspace();
                  // 变量写入积木
                  const set = ws.newBlock('mini_var_Data_SetValue'); set.initSvg(); set.render(); set.moveBy(120, 120);
                  // 数组读取积木
                  const aget = ws.newBlock('mini_var_expr_Data_Array_GetValue'); aget.initSvg(); aget.render(); aget.moveBy(120, 240);
                  const vid = ws.newBlock('mini_var_id'); vid.initSvg(); vid.render(); vid.moveBy(120, 360);
                  if (typeof MiniGenerate === 'function') MiniGenerate();
                  return true;
                })()`
              );
              await new Promise(r => setTimeout(r, 500));
            } catch (_) {}
          }
          // 可选：打开「新建变量」模态框（验证 Electron 下自定义对话框可用）
          if (process.env.MINI_CAPTURE_VARDIALOG) {
            try {
              await win.webContents.executeJavaScript(
                `(() => {
                  if (window.MiniVars && window.MiniVars.openDialog) window.MiniVars.openDialog('Data.Array', null);
                  return true;
                })()`
              );
              await new Promise(r => setTimeout(r, 600));
            } catch (_) {}
          }
          // 可选：放置局部变量积木（local a）验证
          if (process.env.MINI_CAPTURE_LOCALVAR) {
            try {
              await win.webContents.executeJavaScript(
                `(() => {
                  const ws = Blockly.getMainWorkspace();
                  const mk = (t,x,y) => { const b = ws.newBlock(t); b.initSvg(); b.render(); b.moveBy(x,y); return b; };
                  // 新建变量积木（local a）
                  const lv = mk('mini_local_var', 120, 100); lv.setFieldValue('score', 'NAME');
                  // 变量赋值 a = 10
                  const seta = mk('variables_set', 120, 200);
                  const va = ws.getVariableMap().createVariable('score');
                  seta.setFieldValue(va.getId(), 'VAR');
                  const num10 = mk('math_number'); num10.setFieldValue(10, 'NUM');
                  seta.getInput('VALUE').connection.connect(num10.outputConnection);
                  // 变量读取 a
                  const geta = mk('variables_get', 120, 300);
                  geta.setFieldValue(va.getId(), 'VAR');
                  if (typeof MiniGenerate === 'function') MiniGenerate();
                  return true;
                })()`
              );
              await new Promise(r => setTimeout(r, 600));
            } catch (_) {}
          }
          // 最后一步：选中「迷你变量」分类（截图时 flyout 已展开显示变量分组）
          if (process.env.MINI_CAPTURE_SELECTCAT) {
            try {
              const selCat = process.env.MINI_CAPTURE_SELECTCAT;
              await win.webContents.executeJavaScript(
                `(() => {
                  const tb = Blockly.getMainWorkspace().getToolbox();
                  const items = tb.getToolboxItems ? tb.getToolboxItems() : [];
                  const idx = items.findIndex(function (i) { return i.getName && i.getName() === ${JSON.stringify(selCat)}; });
                  if (idx >= 0 && tb.selectItemByPosition) tb.selectItemByPosition(idx);
                  return idx >= 0;
                })()`
              );
              await new Promise(r => setTimeout(r, 1200));
            } catch (_) {}
          }
          const image = await win.webContents.capturePage();
          fs.writeFileSync(path.join(__dirname, 'ui-preview.png'), image.toPNG());
          app.quit();
        }
      } catch (_) {}
    }, 800);
  }
}

function buildMenu() {
  const template = [
    {
      label: '文件',
      submenu: [
        {
          label: '导出 Lua 脚本...', accelerator: 'CmdOrCtrl+S', click: () => win.webContents.send('menu', 'export')
        },
        {
          label: '导入工程...', accelerator: 'CmdOrCtrl+O', click: () => win.webContents.send('menu', 'import')
        },
        { type: 'separator' },
        { label: '退出', role: 'quit' }
      ]
    },
    {
      label: '编辑',
      submenu: [
        { label: '撤销', role: 'undo' },
        { label: '重做', role: 'redo' },
        { type: 'separator' },
        { label: '删除', role: 'delete' }
      ]
    },
    {
      label: '帮助',
      submenu: [
        { label: '迷你世界 UGC3.0 Wiki', click: () => win.webContents.send('menu', 'wiki') },
        { label: '关于', click: () => dialog.showMessageBox(win, { type: 'info', title: '关于', message: '迷你积木编程 v1.0', detail: '积木式 Lua 代码生成器，兼容迷你世界 UGC3.0 脚本 API。\n数据来源：迷你世界UGC3.0脚本Wiki' }) }
      ]
    }
  ];
  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

ipcMain.on('save-lua', async (event, content) => {
  const { canceled, filePath } = await dialog.showSaveDialog(win, {
    title: '导出 Lua 脚本',
    defaultPath: 'Script.lua',
    filters: [{ name: 'Lua 脚本', extensions: ['lua'] }]
  });
  if (!canceled && filePath) {
    fs.writeFileSync(filePath, content, 'utf-8');
    event.reply('saved', filePath);
  }
});

ipcMain.on('open-project', async (event) => {
  const { canceled, filePaths } = await dialog.showOpenDialog(win, {
    title: '打开积木工程',
    filters: [{ name: '积木工程', extensions: ['json', 'blockly'] }]
  });
  if (!canceled && filePaths[0]) {
    const data = fs.readFileSync(filePaths[0], 'utf-8');
    event.reply('project-opened', { path: filePaths[0], data: data });
  }
});

ipcMain.on('save-project', async (event, content) => {
  const { canceled, filePath } = await dialog.showSaveDialog(win, {
    title: '保存积木工程',
    defaultPath: 'project.json',
    filters: [{ name: '积木工程', extensions: ['json'] }]
  });
  if (!canceled && filePath) {
    fs.writeFileSync(filePath, content, 'utf-8');
    event.reply('saved', filePath);
  }
});

app.whenReady().then(() => {
  createWindow();
  buildMenu();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
