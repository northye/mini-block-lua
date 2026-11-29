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

              // 显式重新生成
              if (typeof MiniGenerate === 'function') MiniGenerate();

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

  // 截图模式：加载完成后捕获窗口为 PNG 并退出（开发用）
  if (process.env.MINI_CAPTURE) {
    let capturing = false;
    // 看门狗：40 秒后强制退出
    setTimeout(() => { try { app.quit(); } catch (_) {} }, 40000);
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
          // 可选：展开指定工具箱分类（便于截图验证二级分类）
          const expandCat = process.env.MINI_CAPTURE_CAT;
          if (expandCat) {
            try {
              await win.webContents.executeJavaScript(
                `(() => {
                  const tb = Blockly.getMainWorkspace().getToolbox();
                  const items = tb.getToolboxItems ? tb.getToolboxItems() : [];
                  for (const i of items) {
                    if ((i.getName ? i.getName() : i.content && i.content.name) === ${JSON.stringify(expandCat)} && i.setExpanded) {
                      i.setExpanded(true);
                    }
                  }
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
