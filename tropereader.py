#!/usr/bin/env python3

import urllib.parse
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('WebKit', '6.0')
from gi.repository import Gtk, Adw, WebKit, Gdk

HOME_URL = "https://tvtropes.org"
RANDOM_URL = "https://tvtropes.org/pmwiki/randomitem.php"

CSS = """
/* 1. Clutter you can safely remove */
#main-header-bar, #main-sidebar { display: none !important; }
body, #main-article { background: #121212 !important; color: #e0e0e0 !important; }

/* 2. Shove ads off-screen instead of hiding them (keeps height > 0) */
[id*="sticky"], [class*="sticky-ad"], [class*="ad-unit"],
.ad-wrapper, .video-ad,
iframe[src*="googlesyndication"], iframe[id*="google_ads"],
div[style*="position: fixed"][style*="bottom: 0"] {
    position: fixed !important;
    left: -9999px !important;
    top: -9999px !important;
    opacity: 0 !important;
    pointer-events: none !important;
}

/* 3. Fallback: kill the anti-adblock modal and unlock scrolling */
.fc-ab-root, [class*="adblock"], [id*="adblock"] {
    display: none !important;
}
html, body {
    overflow: auto !important;
}

/* 4. Native spoiler toggle support */
body.show-all-spoilers .spoiler,
body.show-all-spoilers .spoiler a {
    color: #e0e0e0 !important;
    background-color: #2a2a2a !important;
}
"""


class TropeReader(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.example.TropeReader")
        self.style = WebKit.UserStyleSheet(
            CSS,
            WebKit.UserContentInjectedFrames.ALL_FRAMES,
            WebKit.UserStyleLevel.USER,
            None,
            None,
        )

    def current_web(self):
        page = self.tab_view.get_selected_page()
        return page.get_child() if page else None

    def apply_spoilers_to_view(self, web):
        state = "add" if self.spoiler_btn.get_active() else "remove"
        js = f"document.body.classList.{state}('show-all-spoilers');"
        web.evaluate_javascript(js, -1, None, None, None, None, None)

    def new_tab(self, url=HOME_URL, switch=True):
        ucm = WebKit.UserContentManager()
        ucm.add_style_sheet(self.style)

        policies = WebKit.WebsitePolicies(autoplay=WebKit.AutoplayPolicy.DENY)
        web = WebKit.WebView(user_content_manager=ucm, website_policies=policies)
        web.set_vexpand(True)

        page = self.tab_view.append(web)
        page.set_title("Loading...")

        # Sync tab title & window title
        def on_title(view, _):
            raw = view.get_title() or "TVTropes"
            clean = raw.replace(" - TV Tropes", "")
            page.set_title(clean)
            if self.tab_view.get_selected_page() == page:
                self.win.set_title(clean)

        # Sync tab spinner
        def on_loading(view, _):
            page.set_loading(view.is_loading())

        # Sync progress bar for the active tab
        def on_progress(view, _):
            if self.tab_view.get_selected_page() == page:
                val = view.get_estimated_load_progress()
                self.progress.set_fraction(val)
                self.progress.set_visible(0.0 < val < 1.0)

        # Re-apply spoiler toggle when page finishes loading
        def on_load_changed(view, event):
            if event == WebKit.LoadEvent.FINISHED and self.spoiler_btn.get_active():
                self.apply_spoilers_to_view(view)

        # Open middle-click, Ctrl+click, and target="_blank" links in background tabs
        def on_decide_policy(view, decision, decision_type):
            if decision_type == WebKit.PolicyDecisionType.NEW_WINDOW_ACTION:
                uri = decision.get_navigation_action().get_request().get_uri()
                if uri:
                    self.new_tab(uri, switch=False)
                decision.ignore()
                return True

            if decision_type == WebKit.PolicyDecisionType.NAVIGATION_ACTION:
                nav = decision.get_navigation_action()
                if nav.get_navigation_type() == WebKit.NavigationType.LINK_CLICKED:
                    middle_click = nav.get_mouse_button() == 2
                    ctrl_click = bool(nav.get_modifiers() & Gdk.ModifierType.CONTROL_MASK)
                    if middle_click or ctrl_click:
                        uri = nav.get_request().get_uri()
                        if uri:
                            self.new_tab(uri, switch=False)
                        decision.ignore()
                        return True
            return False

        web.connect("notify::title", on_title)
        web.connect("notify::is-loading", on_loading)
        web.connect("notify::estimated-load-progress", on_progress)
        web.connect("load-changed", on_load_changed)
        web.connect("decide-policy", on_decide_policy)

        web.load_uri(url)
        if switch:
            self.tab_view.set_selected_page(page)
        return page

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)

        self.win = Adw.ApplicationWindow(
            application=self, title="TropeReader", default_width=1050, default_height=820
        )
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)

        # --- HeaderBar ---
        header = Adw.HeaderBar()

        nav_box = Gtk.Box(css_classes=["linked"])
        back_btn = Gtk.Button(icon_name="go-previous-symbolic", tooltip_text="Back (Alt+Left)")
        fwd_btn = Gtk.Button(icon_name="go-next-symbolic", tooltip_text="Forward (Alt+Right)")
        nav_box.append(back_btn)
        nav_box.append(fwd_btn)

        home_btn = Gtk.Button(icon_name="go-home-symbolic", tooltip_text="Home")
        new_tab_btn = Gtk.Button(icon_name="tab-new-symbolic", tooltip_text="New Tab (Ctrl+T)")

        header.pack_start(nav_box)
        header.pack_start(home_btn)
        header.pack_start(new_tab_btn)

        self.search = Gtk.SearchEntry(placeholder_text="Search TVTropes... (Ctrl+L)", width_chars=32)
        header.set_title_widget(self.search)

        self.spoiler_btn = Gtk.ToggleButton(
            icon_name="view-reveal-symbolic", tooltip_text="Reveal All Spoilers"
        )
        rand_btn = Gtk.Button(label="Random", tooltip_text="Random Trope")
        header.pack_end(rand_btn)
        header.pack_end(self.spoiler_btn)

        box.append(header)

        # --- TabBar + Progress + TabView ---
        self.tab_view = Adw.TabView()
        self.tab_view.set_vexpand(True)

        tab_bar = Adw.TabBar(view=self.tab_view, autohide=True)
        box.append(tab_bar)

        self.progress = Gtk.ProgressBar(visible=False)
        box.append(self.progress)
        box.append(self.tab_view)

        # --- Signals ---
        back_btn.connect("clicked", lambda _: (w := self.current_web()) and w.go_back())
        fwd_btn.connect("clicked", lambda _: (w := self.current_web()) and w.go_forward())
        home_btn.connect("clicked", lambda _: (w := self.current_web()) and w.load_uri(HOME_URL))
        rand_btn.connect("clicked", lambda _: (w := self.current_web()) and w.load_uri(RANDOM_URL))
        new_tab_btn.connect("clicked", lambda _: self.new_tab(HOME_URL, switch=True))

        def on_search(entry):
            query = entry.get_text().strip()
            web = self.current_web()
            if query and web:
                url = f"https://tvtropes.org/pmwiki/search_result.php?q={urllib.parse.quote_plus(query)}"
                web.load_uri(url)
                web.grab_focus()

        self.search.connect("activate", on_search)

        def on_spoilers_toggled(_):
            for i in range(self.tab_view.get_n_pages()):
                web = self.tab_view.get_nth_page(i).get_child()
                self.apply_spoilers_to_view(web)

        self.spoiler_btn.connect("toggled", on_spoilers_toggled)

        def on_tab_switched(view, _):
            page = view.get_selected_page()
            if not page:
                return
            self.win.set_title(page.get_title() or "TropeReader")
            val = page.get_child().get_estimated_load_progress()
            self.progress.set_fraction(val)
            self.progress.set_visible(0.0 < val < 1.0)

        self.tab_view.connect("notify::selected-page", on_tab_switched)

        # Exit cleanly when the last tab is closed
        def on_page_detached(view, *_):
            if view.get_n_pages() == 0:
                self.win.close()

        self.tab_view.connect("page-detached", on_page_detached)

        # --- Keyboard Shortcuts ---
        key_ctrl = Gtk.EventControllerKey()

        def on_key(_, keyval, __, state):
            ctrl = bool(state & Gdk.ModifierType.CONTROL_MASK)
            alt = bool(state & Gdk.ModifierType.ALT_MASK)
            web = self.current_web()

            if ctrl and keyval == Gdk.KEY_t:
                self.new_tab(HOME_URL, switch=True)
                return True
            if ctrl and keyval == Gdk.KEY_w:
                page = self.tab_view.get_selected_page()
                if page:
                    self.tab_view.close_page(page)
                return True
            if ctrl and keyval == Gdk.KEY_l:
                self.search.grab_focus()
                self.search.select_region(0, -1)
                return True
            if ctrl and keyval == Gdk.KEY_r and web:
                web.reload()
                return True
            if alt and keyval == Gdk.KEY_Left and web:
                web.go_back()
                return True
            if alt and keyval == Gdk.KEY_Right and web:
                web.go_forward()
                return True
            return False

        key_ctrl.connect("key-pressed", on_key)
        self.win.add_controller(key_ctrl)

        self.win.set_content(box)
        self.new_tab(HOME_URL, switch=True)
        self.win.present()


TropeReader().run()
