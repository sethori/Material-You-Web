// Maps page colors onto the KDE palette. Called by the Dark Reader patch in vendor.py.
const MaterialYouColors = (() => {
    const clamp = (x, min = 0, max = 1) => Math.min(max, Math.max(min, x));
    const parse = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16));
    const toHex = rgb => '#' + rgb.map(v => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, '0')).join('');
    const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);

    // OKLCH keeps perceived lightness steady while hue and chroma change.
    function toLch(rgb) {
        const [r, g, b] = rgb.map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
        const l = Math.cbrt(.4122214708*r + .5363325363*g + .0514459929*b);
        const m = Math.cbrt(.2119034982*r + .6806995451*g + .1073969566*b);
        const s = Math.cbrt(.0883024619*r + .2817188376*g + .6299787005*b);
        const A = 1.9779984951*l - 2.4285922050*m + .4505937099*s;
        const B = .0259040371*l + .7827717662*m - .8086757660*s;
        return {l: .2104542553*l + .7936177850*m - .0040720468*s,
                c: Math.hypot(A, B), h: (Math.atan2(B, A) * 180 / Math.PI + 360) % 360};
    }
    function linear({l, c, h}) {
        const a = c * Math.cos(h * Math.PI / 180), b = c * Math.sin(h * Math.PI / 180);
        const L = (l + .3963377774*a + .2158037573*b) ** 3;
        const M = (l - .1055613458*a - .0638541728*b) ** 3;
        const S = (l - .0894841775*a - 1.2914855480*b) ** 3;
        return [4.0767416621*L - 3.3077115913*M + .2309699292*S,
                -1.2684380046*L + 2.6097574011*M - .3413193965*S,
                -.0041960863*L - .7034186147*M + 1.7076147010*S];
    }
    function toRgb({l, c, h}) {
        let rgb = linear({l, c, h});
        for (let i = 0; i < 40 && rgb.some(v => v < -.001 || v > 1.001); i++) {
            c *= .92;  // Reduce chroma until sRGB can show the color.
            rgb = linear({l, c, h});
        }
        return rgb.map(v => 255 * ((v = clamp(v)) <= .0031308 ? 12.92*v : 1.055 * v ** (1/2.4) - .055));
    }
    // Piecewise interpolation between [position, value] stops.
    function ramp(stops, x, blend) {
        let i = 1;
        while (i < stops.length - 1 && x > stops[i][0]) i++;
        const [x0, a] = stops[i - 1], [x1, b] = stops[i];
        return blend(a, b, clamp((x - x0) / (x1 - x0)));
    }
    const number = (a, b, t) => a + (b - a) * t;

    function luminance(hex) {
        const [r, g, b] = parse(hex).map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
        return .2126*r + .7152*g + .0722*b;
    }
    function contrast(a, b) {
        const [x, y] = [luminance(a), luminance(b)];
        return (Math.max(x, y) + .05) / (Math.min(x, y) + .05);
    }

    function create(p, dark) {
        const c = Object.fromEntries(['bg', 'surface', 'high', 'highest', 'text', 'muted', 'outline']
            .map(role => [role, parse(p[role])]));
        const faint = mix(c.highest, c.outline, .5);  // KDE files have no outlineVariant.
        const primary = toLch(parse(p.accent));
        const bgL = toLch(c.bg).l, textL = toLch(c.text).l;

        // Stops run over the page color's sRGB lightness, 0 black to 1 white.
        const neutral = dark ? {
            background: [[0, c.bg], [.07, c.bg], [.12, c.surface], [.18, c.high], [.25, c.highest],
                         [.5, faint], [.8, c.highest], [.87, c.high], [.933, c.surface], [1, c.bg]],
            text: [[0, c.text], [.2, c.text], [.4, c.muted], [.6, c.muted], [.85, c.text], [1, c.text]],
            border: [[0, c.outline], [.1, faint], [.35, faint], [.5, c.outline], [.8, faint], [1, c.highest]]
        } : {
            background: [[0, c.text], [.35, c.muted], [.5, c.outline], [.75, faint], [.84, c.highest],
                         [.89, c.high], [.933, c.surface], [1, c.bg]],
            text: [[0, c.text], [.2, c.text], [.4, c.muted], [.5, c.outline], [.75, faint], [1, c.bg]],
            border: [[0, c.text], [.45, c.outline], [.8, faint], [.9, c.highest], [1, c.bg]]
        };
        // The same idea for colored parts, over OKLCH lightness.
        const tone = dark ? {
            background: [[0, bgL], [.3, .27], [.6, .43], [.75, .42], [.95, .27], [1, bgL]],
            text: [[0, textL], [.4, .78], [.65, .76], [.85, .85], [1, textL]],
            border: [[0, .45], [.5, .48], [.8, .42], [1, .35]]
        } : {
            background: [[0, textL], [.45, .44], [.68, .52], [.8, .74], [.9, .88], [1, bgL]],
            text: [[0, textL], [.45, .44], [.68, .52], [.8, .74], [.9, .88], [1, bgL]],
            border: [[0, textL], [.45, .44], [.68, .52], [.8, .74], [.9, .88], [1, bgL]]
        };

        function harmonize({l, c, h}) {
            const signal = h >= 10 && h <= 165;  // Red, amber and green carry meaning.
            const turn = (primary.h - h + 540) % 360 - 180;
            if (primary.c > .02) {
                h += signal ? Math.sign(turn) * Math.min(5, Math.abs(turn) / 2) : turn * .5;
            }
            const chroma = signal ? c * .75 : Math.min(c, number(c, primary.c, .65));
            return {l, c: chroma, h: (h + 360) % 360};
        }

        function rgb(type, source) {
            const lch = toLch(source);
            // Cool grays are common, so they get more room than faint red or green tints.
            const limit = lch.h > 180 && lch.h < 310 ? .045 : .015;
            if (lch.c < limit) {
                const lightness = (Math.max(...source) + Math.min(...source)) / 510;
                return ramp(neutral[type], lightness, mix);
            }
            const out = harmonize(lch);
            out.l = ramp(tone[type], lch.l, number);
            // Keep pale status tints visible once darkened.
            if (dark && type === 'background' && lch.l > .85) out.c = clamp(lch.c * 2, .03, .07);
            return toRgb(out);
        }

        const own = (hex, type = 'text') => toHex(rgb(type, parse(hex)));
        return {
            link: contrast(p.accent, p.bg) >= 4.5 ? p.accent : p.link,
            visited: own(p.visited),
            outline: toHex(faint),
            map(type, {r, g, b, a}) {
                a ??= 1;
                const out = rgb(type, [r, g, b]).map(v => Math.round(clamp(v, 0, 255)));
                return a === 1 ? toHex(out) : `rgba(${out.join(', ')}, ${a})`;
            }
        };
    }
    return {create, contrast};
})();
