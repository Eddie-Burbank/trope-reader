# TropeReader

A lightweight, native-feeling Linux desktop reader for [TV Tropes](https://tvtropes.org), built with **Python, GTK4, Libadwaita, and WebKitGTK**. Inspired by [Wike](https://github.com/hugolabe/Wike).

## Features

* **Native GNOME / Libadwaita UI:** Forced dark window chrome with a clean headerbar and auto-hiding tab bar.
* **Rabbit-Hole Tabs:** Middle-click or `Ctrl+Click` any link to open it in a background tab without losing your place.
* **Clutter & Ad Dodging:** Custom injected CSS strips sidebars/headers and pushes ad containers off-screen without tripping anti-adblock walls, while WebKit `WebsitePolicies` blocks background video autoplay.
* **Global Spoiler Toggle:** Reveal or hide every spoiler tag across all open tabs with a single headerbar button.
* **Built-in Search & Random Trope:** Jump straight into searches (`Ctrl+L`) or roll a random trope from the headerbar.

<img width="100%" alt="tvt1" src="https://github.com/user-attachments/assets/3495ff2a-f847-4e46-afb3-11bcd9960a35" />

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl + T` | Open a new tab |
| `Ctrl + W` | Close current tab |
| `Ctrl + L` | Focus search bar |
| `Ctrl + R` | Reload current page |
| `Alt + Left` / `Right` | Navigate Back / Forward |
| `Middle-Click` / `Ctrl + Click` | Open link in background tab |

## Dependencies

Install the GTK4, Libadwaita, and WebKitGTK system bindings:

**Debian / Ubuntu / Mint:**
```bash
sudo apt install python3-gi gir1.2-adw-1 gir1.2-webkit-6.0
```

**Fedora:**
```bash
sudo dnf install python3-gobject libadwaita webkitgtk6.0
```

**Arch Linux:**
```bash
sudo pacman -S python-gobject libadwaita webkitgtk-6.0
```

## Installation

Make the program executable, drop the `.py` extension, and move it into `/usr/local/bin`:

```bash
chmod +x tropereader.py
sudo mv tropereader.py /usr/local/bin/tropereader
```

You can then launch it from anywhere by running:

```bash
tropereader
```

## Running Without Installing

```bash
python3 tropereader.py
```

## Disclaimer

TropeReader is an unofficial, independent desktop wrapper and is not affiliated with or endorsed by TV Tropes.
