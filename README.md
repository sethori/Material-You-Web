# Material You Web

A local Manifest V3 extension for Helium on Linux. It applies KDE colors to web pages using the Dark Reader dynamic engine.

![Extension popup](preview.png)

## Install

You need the Helium browser, KDE Plasma and Python 3 at `/usr/bin/python3`. Material You color schemes (`MaterialYouDark.colors` and `MaterialYouLight.colors` in `~/.local/share/color-schemes`) are optional. Without them, only your current KDE mode is available.

1. Download `Material-You-Web.zip` from the [latest release](https://github.com/sethori/Material-You-Web/releases/latest) and unzip it somewhere permanent. Helium runs the extension from this folder, so keep it in place.
2. In that folder, run `python3 install.py`. This registers the Python helper that reads your KDE colors in Helium's NativeMessagingHosts directory.
3. Open `chrome://extensions` in Helium. Switch off Dark Reader if you have it, and enable Developer mode.
4. Choose **Load unpacked** and select the **extension** folder beside this README.
5. Refresh open web pages. Pin Material You Web from the extensions menu for easy access. The popup should say **KDE connected**.

## Update

Unzip the new release over the same folder, reload the extension on the extensions page, and refresh web pages. If you move the folder, run `python3 install.py` again from its new location and load the extension from there.

## Use

**Follow KDE** uses the current KDE palette. **Light** and **Dark** lock the mode, using the generated Material You scheme for the other mode. Grays, borders and text use your KDE surface colors, links and main buttons use your accent, and other site colors are softened toward it. Reds, ambers and greens stay recognizable. Turn off **KDE accents** for sites with custom controls or use **Theme this site** to exclude the current hostname. The top switch pauses all theming.

## How it works

The native helper checks file modification times every two seconds and reads colors from kdeglobals and MaterialYouDark.colors or MaterialYouLight.colors. It publishes only validated hex colors and the current mode. It receives no URLs or page contents. Helium runs it while the extension is connected. It needs Python 3 and no extra packages. Your existing KDE change hook is untouched.

The extension runs on HTTP and HTTPS pages and stores the palette, switches and excluded hostnames in local extension storage. Dark Reader can fetch page resources such as stylesheets and images for analysis, subject to browser restrictions. There is no analytics service. Protected browser pages, some external stylesheets and some custom web components may keep their original colors. This build does not include the store extension's site-specific fixes or automatic updates.

## Maintenance

If the popup says offline, run `python3 install.py` and click **Retry**. After editing the code, reload the extension on the extensions page and refresh web pages. To uninstall, remove the extension in Helium, run `python3 install.py --remove`, and re-enable Dark Reader if desired.

The vendored Dark Reader library is version 4.9.135 under the [MIT license](extension/vendor/LICENSE). Running `python3 vendor.py` downloads the pinned npm archive, verifies its checksum and rebuilds the JS files. The patch isolates its messaging shim and moves its stylesheet proxy into a static main-world content script.

Run `python3 smoke_test.py` with websocket-client installed in a virtual environment to verify popup switches and live theme changes in a temporary Helium profile. The test expects your local KDE Material You files and a dark starting scheme in the generated dark file. Set HELIUM to override the executable path.

## License

[MIT](LICENSE). The bundled Dark Reader library has its own [MIT license](extension/vendor/LICENSE).
