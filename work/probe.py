import sys, time
sys.path.insert(0, 'tests')
from machine import BOOT_TIMEOUT, Checks, Machine, check_desktop, log_in, over_installed
pictures, settings = over_installed('probe')
m = Machine(**settings)
try:
    m.wait_for_agent(BOOT_TIMEOUT); m.put('themes/templates/noctalia/kavat-theme.toml', '/usr/share/kavat/themes/templates/noctalia'); log_in(m, 'kavat-123'); check_desktop(m, Checks(), 'tester')
    t0 = time.time()
    U = "runuser -u tester -- env HOME=/home/tester XDG_RUNTIME_DIR=/run/user/$(id -u tester) WAYLAND_DISPLAY=wayland-1 sh -c "
    print(m.run(U + "'noctalia msg plugins list'"))
    time.sleep(float(sys.argv[1]))
    print('press at', round(time.time() - t0, 1), m.screen.pixel(1500, 160))
    if len(sys.argv) > 2 and sys.argv[2] == 'msg':
        print(m.run(U + "'noctalia msg panel-toggle kavat/settings:panel; echo $?'"))
    elif len(sys.argv) > 2:
        m.screen.press('super', sys.argv[2]); time.sleep(3)
        print(m.run(U + "'hyprctl --instance 0 clients | grep class'"))
        m.screen.press('esc'); time.sleep(1)
        m.screen.press('super', 't')
    else:
        m.screen.press('super', 't')
    for i in range(14):
        time.sleep(1); print(round(time.time() - t0, 1), m.screen.pixel(1500, 160), flush=True)
    print(m.run(U + "'hyprctl --instance 0 layers | grep -c noctalia; pgrep -a noctalia'"))
    print(m.run("tail -n 30 /home/tester/.cache/noctalia/noctalia.log")[1])
    m.screen.picture('/tmp/probe.png')
finally:
    m.stop()
