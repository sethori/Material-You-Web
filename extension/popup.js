const byId = id => document.getElementById(id);
let host;
async function update() {
    const {palette, enabled = true, excluded = [], accents = true, mode = 'auto'} =
        await chrome.storage.local.get(null);
    const {connected} = await chrome.storage.session.get('connected');
    const scheme = mode === 'auto' ? palette?.mode : mode;
    const p = palette?.[scheme];
    byId('status').textContent = connected && p
        ? 'KDE connected · ' + (scheme === 'dark' ? 'Dark' : 'Light')
        : connected ? 'Palette unavailable' : p ? 'Offline · Saved colors' : 'Waiting for KDE';
    byId('retry').hidden = !!connected;
    byId('enabled').checked = enabled;
    byId('accents').checked = accents;
    byId('hostname').textContent = host || 'Open a regular web page';
    byId('site').disabled = !host || !enabled;
    byId('site').checked = !!host && enabled && !excluded.includes(host);
    for (const button of document.querySelectorAll('[data-mode]')) {
        button.setAttribute('aria-pressed', String(button.dataset.mode === mode));
        button.disabled = button.dataset.mode !== 'auto' && !palette?.[button.dataset.mode];
    }
    if (!p) return;
    for (const [key, color] of Object.entries(p)) {
        document.documentElement.style.setProperty('--' + key, color);
    }
    byId('swatches').replaceChildren(...['bg','surface','highest','onAccent','accent','muted','text'].filter(key => p[key]).map(key => {
        const swatch = document.createElement('span');
        swatch.title = key + ' ' + p[key];
        swatch.style.background = p[key];
        return swatch;
    }));
}
async function init() {
    const [tab] = await chrome.tabs.query({active:true, currentWindow:true});
    if (/^https?:/.test(tab?.url)) host = new URL(tab.url).hostname;
    for (const key of ['enabled','accents']) {
        byId(key).onchange = e => chrome.storage.local.set({[key]: e.target.checked});
    }
    byId('site').onchange = async e => {
        const include = e.target.checked;
        const {excluded = []} = await chrome.storage.local.get('excluded');
        const sites = new Set(excluded);
        if (include) sites.delete(host);
        else sites.add(host);
        await chrome.storage.local.set({excluded: [...sites]});
    };
    for (const button of document.querySelectorAll('[data-mode]')) {
        button.onclick = () => chrome.storage.local.set({mode: button.dataset.mode});
    }
    byId('retry').onclick = () => chrome.runtime.sendMessage('retry');
    chrome.storage.onChanged.addListener(update);
    update();
}
init();
