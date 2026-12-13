const {app,BrowserWindow,Menu,shell,session}=require('electron');
const origin='https://sobotec-dtf-studio.sobotec-allround.workers.dev';
let win;
function createWindow(){
 win=new BrowserWindow({width:1440,height:960,minWidth:800,minHeight:600,backgroundColor:'#101114',title:'PrismaForge DTF',webPreferences:{nodeIntegration:false,contextIsolation:true,sandbox:true,webSecurity:true}});
 win.webContents.setWindowOpenHandler(({url})=>{if(url.startsWith('https://'))shell.openExternal(url);return {action:'deny'};});
 win.webContents.on('will-navigate',(e,url)=>{try{if(new URL(url).origin!==origin){e.preventDefault();if(url.startsWith('https://'))shell.openExternal(url);}}catch{e.preventDefault();}});
 win.loadURL(origin+'/').catch(()=>{});
 win.webContents.on('did-fail-load',(_,code,desc,url,mainFrame)=>{if(mainFrame&&code!==-3&&url.startsWith(origin))win.loadURL('data:text/html;charset=utf-8,'+encodeURIComponent('<html lang="de"><meta charset="utf-8"><body style="background:#181b22;color:white;font:16px system-ui;padding:40px"><h1>PrismaForge DTF</h1><p>Die Verbindung zur App konnte nicht hergestellt werden. Bitte prüfe deine Internetverbindung und wähle Ansicht → Neu laden.</p></body></html>'));});
 win.on('closed',()=>win=null);
}
app.whenReady().then(()=>{session.defaultSession.setPermissionRequestHandler((wc,p,cb)=>cb(false));Menu.setApplicationMenu(Menu.buildFromTemplate([{label:'PrismaForge DTF',submenu:[{role:'about'},{type:'separator'},{role:'hide'},{role:'quit'}]},{label:'Bearbeiten',submenu:[{role:'undo'},{role:'redo'},{type:'separator'},{role:'cut'},{role:'copy'},{role:'paste'},{role:'selectAll'}]},{label:'Ansicht',submenu:[{label:'Neu laden',accelerator:'CmdOrCtrl+R',click:()=>win?.loadURL(origin+'/')},{role:'togglefullscreen'},{role:'resetZoom'},{role:'zoomIn'},{role:'zoomOut'}]},{label:'Fenster',submenu:[{role:'minimize'},{role:'zoom'},{role:'front'}]}]));createWindow();app.on('activate',()=>{if(BrowserWindow.getAllWindows().length===0)createWindow();});});
