// Notchly native GNOME reader (v2.8). Watches ~/.jeeves-state ("state|message").
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
export default class NotchlyExtension {
    enable() {
        this._file = Gio.File.new_for_path(GLib.build_filenamev([GLib.get_home_dir(), '.jeeves-state']));
        this._last = '';
        try { this._monitor = this._file.monitor_file(Gio.FileMonitorFlags.NONE, null);
              this._id = this._monitor.connect('changed', () => this._show()); } catch (e) {}
    }
    _show() { try {
        const [, bytes] = this._file.load_contents(null);
        const text = new TextDecoder().decode(bytes).trim();
        if (!text || text === this._last) return; this._last = text;
        const msg = text.includes('|') ? text.split('|').slice(1).join('|') : text;
        if (msg) Main.notify('Notchly', msg.slice(0, 180));
    } catch (e) {} }
    disable() { if (this._monitor && this._id) this._monitor.disconnect(this._id); this._monitor = null; }
}
