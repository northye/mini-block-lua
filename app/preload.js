const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('miniApp', {
  saveLua: (content) => ipcRenderer.send('save-lua', content),
  saveProject: (content) => ipcRenderer.send('save-project', content),
  openProject: () => ipcRenderer.send('open-project'),
  onSaved: (cb) => ipcRenderer.on('saved', (e, p) => cb(p)),
  onProjectOpened: (cb) => ipcRenderer.on('project-opened', (e, p) => cb(p)),
  onMenu: (cb) => ipcRenderer.on('menu', (e, action) => cb(action))
});
