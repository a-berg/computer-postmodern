"""Optional WebKitGTK test of the local CSS proof on a GTK3 display."""

import gi
from check_browser import inspect_pixels
from check_candidate import HINT, ROOT

gi.require_version("WebKit2", "4.1")
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk, WebKit2


def main():
    context = WebKit2.WebContext.new_ephemeral()
    view = WebKit2.WebView.new_with_context(context)
    view.get_settings().set_hardware_acceleration_policy(
        WebKit2.HardwareAccelerationPolicy.NEVER
    )
    view.get_settings().set_allow_file_access_from_file_urls(True)
    window = Gtk.OffscreenWindow()
    window.set_default_size(1100, 864)
    window.add(view)
    path = HINT / "webkit.png"
    success = []

    def snapshot(view, result):
        try:
            image = view.get_snapshot_finish(result)
            image.write_to_png(str(path))
            success.append(True)
        finally:
            Gtk.main_quit()

    def capture():
        view.get_snapshot(
            WebKit2.SnapshotRegion.VISIBLE, WebKit2.SnapshotOptions.NONE, None, snapshot
        )
        return False

    def changed(view, event):
        if view.get_title() == "CPM fonts loaded":
            GLib.idle_add(capture)
        elif view.get_title() == "CPM font error":
            Gtk.main_quit()

    view.connect("notify::title", changed)
    window.show_all()
    view.load_uri((ROOT / "specimens/validation.html").as_uri())
    GLib.timeout_add_seconds(30, Gtk.main_quit)
    Gtk.main()
    window.destroy()
    assert success
    inspect_pixels(path)


if __name__ == "__main__":
    main()
