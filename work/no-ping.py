"""Takes the startup ping out of a checkout of Noctalia 5.4.1: run in its folder."""
import os


def edit(path, pairs):
    text = open(path).read()
    for old, new in pairs:
        assert text.count(old) == 1, (path, text.count(old), old[:60])
        text = text.replace(old, new)
    open(path, 'w').write(text)


def between(path, start, end):
    """The text from start up to and including end, which has to be there once."""
    text = open(path).read()
    at = text.index(start)
    assert text.count(start) == 1, (path, start)
    return text[at:text.index(end, at) + len(end)]


edit('meson.build', [("  'src/system/telemetry_service.cpp',\n", '')])
os.remove('src/system/telemetry_service.cpp')
os.remove('src/system/telemetry_service.h')
edit('src/app/application.h', [
    ('#include "system/telemetry_service.h"\n', ''),
    ('  TelemetryService m_telemetryService;\n', ''),
])
edit('src/app/application.cpp', [(
    '  runStartupPhase("telemetry enqueue", [this] {\n'
    '    m_telemetryService.maybeSend(m_configService, m_httpClient, m_wayland);\n'
    '  });\n', '')])
edit('src/config/config_types.h', [('  bool telemetryEnabled = false;\n', '')])
edit('src/config/schema/config_schema.cpp', [('        field(&ShellConfig::telemetryEnabled, "telemetry_enabled"),\n', '')])
edit('src/shell/setup_wizard/setup_wizard_panel.h', [('  Toggle* m_telemetryToggle = nullptr;\n', '')])
panel = 'src/shell/setup_wizard/setup_wizard_panel.cpp'
card = between(panel, '  content->addChild(ui::separator());\n\n  // Telemetry\n', '    content->addChild(std::move(card));\n  }\n\n')
edit(panel, [
    (card, ''),
    ('  if (m_telemetryToggle != nullptr) {\n'
     '    m_config->setOverride({"shell", "telemetry_enabled"}, m_telemetryToggle->checked());\n'
     '  }\n', ''),
])
registry = 'src/shell/settings/settings_registry.cpp'
entry = between(registry, '    entries.push_back(makeEntry(\n        SettingsSection::Security, "network", tr("settings.schema.shell.telemetry.label"),',
                '"analytics ping privacy"\n    ));\n')
edit(registry, [(entry, '')])
edit('example.toml', [('telemetry_enabled     = false        # send an anonymous startup ping\n', '')])
print('done')
