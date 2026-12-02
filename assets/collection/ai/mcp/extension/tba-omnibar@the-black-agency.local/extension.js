/* GNOME Shell 43 legacy module. The broker is independently opt-in. */
const { Gio, GLib, Meta, Shell, St } = imports.gi;
const Main = imports.ui.main;
const ModalDialog = imports.ui.modalDialog;
const ExtensionUtils = imports.misc.extensionUtils;
const VERSION = '2025-06-18';

function connect(client, address, cancel) {
    return new Promise((resolve, reject) => {
        client.connect_async(address, cancel, (self, result) => {
            try {
                resolve(self.connect_finish(result));
            } catch (error) {
                reject(error);
            }
        });
    });
}

function send(connection, message, cancel) {
    const bytes = new TextEncoder().encode(JSON.stringify({jsonrpc: '2.0', ...message}) + '\n');
    return new Promise((resolve, reject) => {
        connection.get_output_stream().write_all_async(bytes, GLib.PRIORITY_DEFAULT, cancel,
            (stream, result) => {
                try {
                    stream.write_all_finish(result);
                    resolve();
                } catch (error) {
                    reject(error);
                }
            });
    });
}

async function receive(connection, id, cancel) {
    let message = '';
    const decoder = new TextDecoder();
    while (message.length < 4096) {
        const bytes = await new Promise((resolve, reject) => {
            connection.get_input_stream().read_bytes_async(512, GLib.PRIORITY_DEFAULT, cancel,
                (stream, result) => {
                    try {
                        resolve(stream.read_bytes_finish(result));
                    } catch (error) {
                        reject(error);
                    }
                });
        });
        if (bytes.get_size() === 0)
            throw new Error('Broker disconnected');
        message += decoder.decode(bytes.get_data());
        if (message.endsWith('\n') && message.length <= 4096) {
            const response = JSON.parse(message);
            if (response.id !== id || response.jsonrpc !== '2.0' || !response.result)
                throw new Error('Invalid broker reply');
            return response.result;
        }
    }
    throw new Error('Broker reply exceeded 4096 bytes');
}

class Extension {
    enable() {
        this.settings = ExtensionUtils.getSettings();
        Main.wm.addKeybinding('shortcut', this.settings, Meta.KeyBindingFlags.NONE,
            Shell.ActionMode.NORMAL, () => this.open());
        this.indicator = new St.Button({
            label: 'TBA',
            style_class: 'panel-button',
            accessible_name: 'TBA Omnibar',
        });
        Main.panel._rightBox.insert_child_at_index(this.indicator, 0);
        this.indicator.connect('clicked', () => this.open());
    }

    disable() {
        Main.wm.removeKeybinding('shortcut');
        this.indicator.destroy();
        this.indicator = null;
        this.settings = null;
        this.close();
    }

    close() {
        if (this.task)
            this.task.cancel.cancel();
        this.task = null;
        if (this.dialog)
            this.dialog.destroy();
        this.dialog = null;
    }

    open() {
        if (this.dialog)
            return;
        const dialog = new ModalDialog.ModalDialog({destroyOnClose: true});
        this.dialog = dialog;
        const status = new St.Label({text: 'Kies een lokale, alleen-lezen taak.'});
        dialog.contentLayout.add_child(status);
        dialog.setButtons([
            {label: 'UTC-tijd', action: () => this.request('tba.clock', status)},
            {label: 'Bestandshash', action: () => this.request('tba.file_sha256', status)},
            {label: 'Sluiten', key: imports.gi.Clutter.KEY_Escape, action: () => this.close()},
        ]);
        if (!dialog.open())
            this.close();
    }

    async request(tool, status) {
        if (this.task)
            return;
        const cancel = new Gio.Cancellable();
        const task = {cancel, timer: 0, timedOut: false};
        this.task = task;
        status.text = 'Bezig…';
        task.timer = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 6000, () => {
            task.timer = 0;
            task.timedOut = true;
            cancel.cancel();
            return GLib.SOURCE_REMOVE;
        });
        let connection;
        let connected = false;
        try {
            const file = GLib.build_filenamev([GLib.get_user_runtime_dir(), 'tba-mcp', 'broker.sock']);
            connection = await connect(new Gio.SocketClient(), Gio.UnixSocketAddress.new(file), cancel);
            connected = true;
            await send(connection, {id: 1, method: 'initialize', params: {
                protocolVersion: VERSION, capabilities: {}, clientInfo: {name: 'tba-omnibar', version: '0.1.0'},
            }}, cancel);
            const hello = await receive(connection, 1, cancel);
            if (hello.protocolVersion !== VERSION || !hello.capabilities.tools)
                throw new Error('Unsupported broker protocol');
            await send(connection, {method: 'notifications/initialized'}, cancel);
            await send(connection, {id: 2, method: 'tools/call', params: {name: tool, arguments: {}}}, cancel);
            const reply = await receive(connection, 2, cancel);
            if (this.task === task)
                status.text = (reply.isError ? 'Geweigerd of mislukt · ' : 'Voltooid · ') +
                    String(reply.content[0].text).slice(0, 160);
        } catch (error) {
            if (this.task === task)
                status.text = task.timedOut ? 'Tijdslimiet overschreden' : connected ? 'Taak mislukt' : 'Broker offline';
        } finally {
            if (task.timer)
                GLib.source_remove(task.timer);
            if (connection)
                connection.close_async(GLib.PRIORITY_DEFAULT, null, (self, result) => {
                    try {
                        self.close_finish(result);
                    } catch (_) {}
                });
            if (this.task === task)
                this.task = null;
        }
    }
}

function init() {
    return new Extension();
}
