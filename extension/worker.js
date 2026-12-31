let port;
function connect() {
    if (port) return;
    port = chrome.runtime.connectNative('local.material_you_web');
    port.onMessage.addListener(palette => {
        chrome.storage.local.set({palette});
        chrome.storage.session.set({connected: true});
        chrome.alarms.clear('reconnect');
    });
    port.onDisconnect.addListener(() => {
        console.warn(chrome.runtime.lastError?.message || 'KDE helper disconnected');
        port = null;
        chrome.storage.session.set({connected: false});
        chrome.alarms.create('reconnect', {delayInMinutes: 1});
    });
}
chrome.alarms.onAlarm.addListener(a => {
    if (a.name === 'reconnect') connect();
});
chrome.runtime.onStartup.addListener(connect);
chrome.runtime.onInstalled.addListener(connect);
chrome.runtime.onMessage.addListener((msg, sender, reply) => {
    if (msg === 'hostname') reply(new URL(sender.tab.url || sender.url).hostname);
    if (msg === 'retry') { connect(); reply(true); }
});
connect();
