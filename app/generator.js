/*
 * Lua 代码生成器 for Mini World UGC 3.0
 * 依赖 Blockly.Lua（标准积木）与 MiniBlockData（自定义积木定义）
 */
(function (root) {
  'use strict';
  const BLOCKS = root.MiniBlockData.BLOCKS;
  const eventsByType = root.MiniBlockData.eventsByType;

  // ---------- helpers ----------
  function defOf(type) {
    return (BLOCKS[type] && BLOCKS[type].def) || {};
  }

  // escape Lua string
  function luaString(s) {
    s = String(s);
    // escape backslash, quote, newline
    s = s.replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/\n/g, '\\n');
    return '"' + s + '"';
  }

  // generate argument list for a function block: for each param, get input value code
  function argsFromInputs(block) {
    const d = defOf(block.type);
    const args = [];
    for (const p of (d.params || [])) {
      const input = block.getInput('A_' + p.name);
      if (input && input.connection && input.connection.targetBlock()) {
        const code = Blockly.Lua.valueToCode(block, 'A_' + p.name, Blockly.Lua.ORDER_NONE) || 'nil';
        args.push(code);
      } else {
        args.push('nil');
      }
    }
    return args.join(', ');
  }

  // ---------- module command blocks ----------
  function registerModuleBlocks(Blockly) {
    for (const type of Object.keys(BLOCKS)) {
      const d = BLOCKS[type].def;
      if (d.kind === 'cmd' || d.kind === 'expr') {
        if (d.isVar) {
          // 变量 API 积木：varId 从字段读取，playerId 自动填充
          Blockly.Lua.forBlock[type] = function (block) {
            const args = [];
            for (const p of (d.params || [])) {
              if (p.varRef) {
                // 变量ID：从字段（下拉选择）读取
                const vid = block.getFieldValue('V_' + p.name) || 'nil';
                args.push(vid === 'nil' || vid === '' ? 'nil' : luaString(vid));
              } else if (p.playerRef) {
                // playerId：根据变量作用域自动填充（全局 nil / 玩家 GetHostUin）
                // 读取第一个 varId 字段来确定作用域
                const firstVar = (d.params || []).find(function (pp) { return pp.varRef; });
                let scope = '全局';
                if (firstVar) {
                  const vid = block.getFieldValue('V_' + firstVar.name) || '';
                  const vinfo = (root.MiniVars && root.MiniVars.find) ? root.MiniVars.find(vid) : null;
                  if (vinfo) scope = vinfo.scope || '全局';
                }
                args.push(scope === '玩家' ? 'Player:GetHostUin()' : 'nil');
              } else {
                const input = block.getInput('A_' + p.name);
                if (input && input.connection && input.connection.targetBlock()) {
                  const code = Blockly.Lua.valueToCode(block, 'A_' + p.name, Blockly.Lua.ORDER_NONE) || 'nil';
                  args.push(code);
                } else {
                  args.push('nil');
                }
              }
            }
            const call = d.luaModule + ':' + d.func + '(' + args.join(', ') + ')';
            if (d.kind === 'expr') {
              return [call, Blockly.Lua.ORDER_NONE];
            }
            return call + '\n';
          };
          continue;
        }
        // generator function
        Blockly.Lua.forBlock[type] = function (block) {
          const call = d.module + ':' + d.func + '(' + argsFromInputs(block) + ')';
          if (d.kind === 'expr') {
            return [call, Blockly.Lua.ORDER_NONE];
          }
          return call + '\n';
        };
      } else if (d.kind === 'event') {
        Blockly.Lua.forBlock[type] = function () {
          return ''; // handled by workspace generator
        };
      } else if (d.kind === 'hat') {
        Blockly.Lua.forBlock[type] = function () {
          return ''; // handled by workspace generator
        };
      }
    }
  }

  // ---------- special blocks ----------
  function registerSpecial(Blockly) {
    // event param getter
    Blockly.Lua.forBlock['mini_event_param'] = function (block) {
      const name = block.getFieldValue('PARAM');
      return ['event.' + name, Blockly.Lua.ORDER_NONE];
    };
    // enum
    Blockly.Lua.forBlock['mini_enum'] = function (block) {
      const val = block.getFieldValue('ENUM');
      return [val, Blockly.Lua.ORDER_NONE];
    };
    // self
    Blockly.Lua.forBlock['mini_self'] = function () {
      return ['self', Blockly.Lua.ORDER_NONE];
    };
    // position {x,y,z}
    Blockly.Lua.forBlock['mini_pos'] = function (block) {
      const x = Blockly.Lua.valueToCode(block, 'A_x', Blockly.Lua.ORDER_NONE) || '0';
      const y = Blockly.Lua.valueToCode(block, 'A_y', Blockly.Lua.ORDER_NONE) || '0';
      const z = Blockly.Lua.valueToCode(block, 'A_z', Blockly.Lua.ORDER_NONE) || '0';
      return ['{x = ' + x + ', y = ' + y + ', z = ' + z + '}', Blockly.Lua.ORDER_NONE];
    };
    // print block (custom convenience)
    Blockly.Lua.forBlock['mini_print'] = function (block) {
      const v = Blockly.Lua.valueToCode(block, 'VALUE', Blockly.Lua.ORDER_NONE) || 'nil';
      return 'Chat:SendSystemMsg(tostring(' + v + '))\n';
    };
    // wait block
    Blockly.Lua.forBlock['mini_wait'] = function (block) {
      const t = Blockly.Lua.valueToCode(block, 'TIME', Blockly.Lua.ORDER_NONE) || '0';
      return 'local __miniWait = MiniBlockWait(' + t + ')\n';
    };
    // comment
    Blockly.Lua.forBlock['mini_comment'] = function (block) {
      const txt = block.getFieldValue('TEXT') || '';
      return '-- ' + txt + '\n';
    };
    // 变量ID取值（下拉选择已创建变量，自动填充）
    Blockly.Lua.forBlock['mini_var_id'] = function (block) {
      const vid = block.getFieldValue('VARID') || 'nil';
      return [vid === '' ? 'nil' : luaString(vid), Blockly.Lua.ORDER_NONE];
    };
    // 新建变量积木：生成注释（实际创建逻辑在 UI）
    Blockly.Lua.forBlock['mini_var_new'] = function (block) {
      const vid = block.getFieldValue('VARID') || '';
      return '-- [变量] ' + (vid || '未命名') + '\n';
    };
  }

  // ---------- workspace → Mini World Lua ----------
  function eventFuncName(eventType) {
    const ev = eventsByType[eventType];
    if (!ev || !ev.def) return 'Handler';
    const name = (ev.def.label || ev.def.name || '').replace('TriggerEvent.', '');
    // sanitize to valid identifier
    return name.replace(/[^A-Za-z0-9_]/g, '_') || 'Handler';
  }

  // 将 Blockly 生成的代码规范化为 4 空格缩进（保留相对嵌套缩进）
  function indentBody(body) {
    if (!body) return '';
    const lines = body.replace(/\n+$/, '').split('\n');
    // 计算公共最小缩进
    let minIndent = Infinity;
    for (const l of lines) {
      const m = l.match(/^ */);
      const indent = m ? m[0].length : 0;
      if (l.trim()) minIndent = Math.min(minIndent, indent);
    }
    if (minIndent === Infinity) minIndent = 0;
    const out = [];
    for (const l of lines) {
      out.push(l.slice(minIndent));
    }
    return out.join('\n');
  }

  function generate(Blockly, workspace) {
    Blockly.Lua.init(workspace);
    const topBlocks = workspace.getTopBlocks(true);
    const eventRegs = [];  // {eventType, funcName}
    const eventFuncs = []; // {eventType, funcName, body}
    let startBody = '';
    const customFuncs = [];

    for (const block of topBlocks) {
      const d = defOf(block.type);
      if (d.kind === 'event' && block.type !== 'mini_start') {
        const funcName = eventFuncName(block.type);
        // registration in OnStart
        eventRegs.push('self:AddTriggerEvent(' + d.label + ', self.' + funcName + ')');
        // function body
        const body = indentBody(Blockly.Lua.statementToCode(block, 'DO'));
        eventFuncs.push({ funcName: funcName, body: body });
      } else if (block.type === 'mini_start') {
        const doCode = Blockly.Lua.statementToCode(block, 'DO');
        // indentBody 去尾换行；这里补回以分隔后续 loose 块
        const indented = indentBody(doCode);
        if (indented.trim()) startBody += indented + '\n';
      } else if (d.kind === 'hat' && block.type === 'mini_def') {
        const fname = (block.getFieldValue('NAME') || 'Func').replace(/[^A-Za-z0-9_]/g, '_');
        const body = indentBody(Blockly.Lua.statementToCode(block, 'DO'));
        customFuncs.push({ fname: fname, body: body });
      } else {
        // loose statement -> OnStart
        // 跳过纯取值（输出）积木，它们不是语句
        if (block.outputConnection && !block.previousConnection) {
          continue;
        }
        const looseCode = Blockly.Lua.blockToCode(block);
        // 确保以换行结尾（独立块可能不带尾换行，导致拼接丢行）
        let s = (typeof looseCode === 'string') ? looseCode : (looseCode ? looseCode[0] : '');
        // indentBody 会去掉尾换行，这里手动补回以分隔独立语句
        if (s && s.trim()) startBody += indentBody(s) + '\n';
      }
    }

    // ---- assemble ----
    const out = [];
    out.push('-- 迷你世界积木编程 生成脚本 (Mini Block Lua)');
    out.push('local Script = {}');
    out.push('');

    // OnStart
    out.push('function Script:OnStart()');
    if (eventRegs.length) {
      for (const r of eventRegs) out.push('    ' + r);
      out.push('');
    }
    if (startBody.trim()) {
      const lines = startBody.replace(/\n+$/, '').split('\n');
      for (const l of lines) out.push('    ' + l);
    } else if (!eventRegs.length) {
      out.push('    -- 在这里添加你的积木');
    }
    out.push('end');
    out.push('');

    // event functions
    for (const ef of eventFuncs) {
      out.push('function Script:' + ef.funcName + '(event)');
      const body = ef.body.replace(/\n+$/, '');
      if (body.trim()) {
        for (const l of body.split('\n')) out.push('    ' + l);
      }
      out.push('end');
      out.push('');
    }

    // custom functions
    for (const cf of customFuncs) {
      out.push('function Script:' + cf.fname + '()');
      const body = cf.body.replace(/\n+$/, '');
      if (body.trim()) {
        for (const l of body.split('\n')) out.push('    ' + l);
      }
      out.push('end');
      out.push('');
    }

    out.push('return Script');
    const body = out.join('\n');
    // 通过 finish 注入生成器定义的辅助代码（如变量、数学函数等）
    let finalCode;
    try {
      finalCode = Blockly.Lua.finish(body);
    } catch (e) {
      finalCode = body;
    }
    // 去掉 Blockly 自动生成的头部注释（若存在）及前导空行
    finalCode = finalCode.replace(/^-- Generated by Blockly\.?\s*\n+/i, '');
    finalCode = finalCode.replace(/^\n+/, '');
    return finalCode;
  }

  root.MiniLua = {
    register: function (Blockly) {
      registerModuleBlocks(Blockly);
      registerSpecial(Blockly);
    },
    generate: generate,
    eventFuncName: eventFuncName
  };
})(typeof window !== 'undefined' ? window : globalThis);
