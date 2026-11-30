"""The login page talks to kavat-greeter, the system's own program, instead of LightDM."""
import re

p = 'greeter/page/greeter.js'
s = open(p).read()


def once(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new)


head = s[:s.index('(() => {')]
once(head, '''// The login screen of Willwitcher-OS Kavat Edition: what happens on it.
//
// kavat-greeter gives the page a `greeter` object: who can log in, which sessions there
// are, and the steps of logging in. Asking for a person starts a conversation: greetd asks
// for the password with `prompt`, the page answers with respond(), and `complete` says how
// it went.

''')
once('            image.src = "web-greeter://app" + person.image;', '            image.src = "file://" + person.image;')
once('    // Starts the conversation with LightDM for a person, and shows them.', '    // Starts the conversation with greetd for a person, and shows them.')
once('''        const own = state.sessions.find((session) => session.key === person.session);
        if (own) pick_session(own);

        lightdm.cancel_authentication();
        lightdm.authenticate(person.username);''', '''        greeter.authenticate(person.username);''')
once('''    function show_layout(layout) {
        state.layout = layout;
        $("keyboard").textContent = `${state.texts.keyboard} · ${layout.name.replace(/\\s+/g, " ").toUpperCase()}`;
    }
''', '''    function show_layout(layout) {
        $("keyboard").textContent = `${state.texts.keyboard} · ${layout.toUpperCase()}`;
    }
''')
once('            lightdm.respond(password);', '            greeter.respond(password);')
once('        const language = (lightdm.language && lightdm.language.code) || navigator.language || "en";',
     '        const language = greeter.language || navigator.language || "en";')
once('''        state.sessions = lightdm.sessions || [];
        state.session = state.sessions.find((session) => session.key === lightdm.default_session) || state.sessions[0];''',
     '''        state.sessions = greeter.sessions || [];
        state.session = state.sessions.find((session) => session.key === greeter.default_session) || state.sessions[0];''')
start = s.index('        // the keyboards to offer are the ones the greeter\'s settings name')
end = s.index('        $("form").onsubmit = (event) => {')
once(s[start:end], '''        // the keyboard: each press goes to the next layout, and the greeter says which it is
        const layouts = greeter.layouts || [];
        if (layouts.length) show_layout(layouts[0]);
        $("keyboard").hidden = layouts.length < 2;
        $("keyboard").onclick = () => greeter.next_layout(show_layout);

        for (const [id, act] of [
            ["suspend", () => greeter.suspend()],
            ["restart", () => greeter.restart()],
            ["shutdown", () => greeter.shutdown()],
        ]) {
            $(id).textContent = state.texts[id];
            $(id).hidden = false;
            $(id).onclick = act;
        }

        greeter.prompt.connect(() => {
            state.asked = true;
            $("form").classList.remove("busy");
            if (state.typed !== null) {
                state.typed = null;
                answer();
            }
        });
        greeter.message.connect((text) => say(text));
        greeter.complete.connect((right) => {
            if (right) {
                document.body.classList.add("leaving");
                setTimeout(() => greeter.start_session(state.session ? state.session.key : ""), 250);
                return;
            }
            say(state.texts.wrong, true);
            $("form").classList.remove("wrong");
            void $("form").offsetWidth;   // so that the shake plays again
            $("form").classList.add("wrong");
            choose(state.person);
        });

''')
once('''        state.people = lightdm.users || [];
        const last = state.people.find((person) => person.username === lightdm.select_user_hint);
        if (state.people.length) choose(last || state.people[0]);''',
     '''        state.people = greeter.users || [];
        if (state.people.length) choose(state.people[0]);''')
start = s.index('    // Opened in a browser instead of the greeter')
once(s[start:], '''    // Opened in a browser instead of the greeter, the page stands in for it with one made-up
    // person, whose password is "kavat": enough to see the screen and try it.
    function stand_in() {
        const signal = () => {
            const heard = [];
            return { connect: (callback) => heard.push(callback), emit: (...values) => heard.forEach((callback) => callback(...values)) };
        };
        let layout = 0;
        window.greeter = {
            language: navigator.language, default_session: "kavat", layouts: ["us", "es"],
            sessions: [{ key: "kavat", name: "Willwitcher-OS Kavat Edition" }, { key: "hyprland", name: "Hyprland" }],
            users: [{ username: "willwitcher", display_name: "willwitcher", image: "" }],
            prompt: signal(), message: signal(), complete: signal(),
            authenticate() { setTimeout(() => greeter.prompt.emit("Password:"), 100); },
            respond(password) { setTimeout(() => greeter.complete.emit(password === "kavat"), 400); },
            next_layout(tell) { layout = (layout + 1) % 2; tell(greeter.layouts[layout]); },
            start_session() {}, suspend() {}, restart() {}, shutdown() {},
        };
        if (new URLSearchParams(location.search).has("awake")) document.body.classList.add("awake");
        start();
    }

    const start = () => (document.body.classList.contains("beside") ? ready_beside() : ready());
    addEventListener("DOMContentLoaded", () => {
        if (!window.qt || !window.QWebChannel) return stand_in();
        new QWebChannel(qt.webChannelTransport, (channel) => {
            window.greeter = channel.objects.greeter;
            start();
        });
    });
})();
''')
assert 'lightdm' not in s and 'greeter_config' not in s, re.findall(r'.*lightdm.*', s)[:3]
s = s.replace('            battery: "Battery",', '') if False else s
open(p, 'w').write(s)

for page in ('greeter/page/index.html', 'greeter/page/beside.html'):
    t = open(page).read()
    assert t.count('web-greeter://app/var/lib/kavat') == 1 and t.count('<script src="greeter.js"></script>') == 1
    t = t.replace('web-greeter://app/var/lib/kavat', 'file:///var/lib/kavat')
    t = t.replace('<script src="greeter.js"></script>', '<script src="qrc:///qtwebchannel/qwebchannel.js"></script>\n  <script src="greeter.js"></script>')
    open(page, 'w').write(t)

p = 'themes/boot/greeter/tokens.css'
t = open(p).read()
assert t.count('web-greeter://app/var/lib') == 1
open(p, 'w').write(t.replace('web-greeter://app/var/lib', 'file:///var/lib'))
print('done')
