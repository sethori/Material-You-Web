(async () => {
    const host = self === top ? location.hostname : await chrome.runtime.sendMessage('hostname');
    DarkReader.setFetchMethod(url => fetch(url, {credentials: 'omit', referrerPolicy: 'no-referrer'}));
    let last;
    async function apply() {
        const {palette, enabled = true, excluded = [], mode = 'auto', accents = true} =
            await chrome.storage.local.get(null);
        const scheme = mode === 'auto' ? palette?.mode : mode;
        const p = palette?.[scheme];
        const key = JSON.stringify([enabled && !excluded.includes(host), scheme, p, accents]);
        if (last === key) return;
        last = key;
        if (DarkReader.isEnabled()) DarkReader.disable();
        if (!p || !enabled || excluded.includes(host)) return;
        if (document.querySelector('meta[name="darkreader"],meta[name="darkreader-lock"]')) return;

        const css = `
            :root { color-scheme: ${scheme} !important; }
            ::selection { background: ${p.accent} !important; color: ${p.onAccent} !important; }
            ${accents ? `
            :root { accent-color: ${p.accent} !important; }
            a:link:not([role="button"]) { color: ${p.link} !important; }
            a:visited:not([role="button"]) { color: ${p.visited} !important; }
            :focus-visible { outline-color: ${p.accent} !important; }
            button[type="submit"], input[type="submit"] {
                background-color: ${p.accent} !important;
                color: ${p.onAccent} !important;
            }
            button[type="submit"]:hover, input[type="submit"]:hover {
                background-color: color-mix(in srgb, ${p.accent}, ${p.bg} 12%) !important;
            }
            dialog, [role="dialog"], [role="menu"], [role="listbox"] {
                background-color: ${p.surface} !important; color: ${p.text} !important;
            }` : ''}
        `;
        DarkReader.enable({
            mode: Number(scheme === 'dark'),
            darkSchemeBackgroundColor: p.bg, darkSchemeTextColor: p.text,
            lightSchemeBackgroundColor: p.bg, lightSchemeTextColor: p.text,
            scrollbarColor: p.accent, selectionColor: p.accent,
            styleSystemControls: true
        }, {css});
    }
    chrome.storage.local.onChanged.addListener(apply);
    addEventListener('pageshow', e => { if (e.persisted) apply(); });
    apply();
})();
