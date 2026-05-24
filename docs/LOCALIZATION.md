# Localization

The app supports Russian and English UI.

## Current Behavior

- Language is stored in `~/.s4mo/settings.json`.
- Available values: `ru`, `en`.
- Static UI labels, buttons, placeholders and table headers are translated through `s4mo/i18n.py`.
- After changing the language in Settings, restart the app for a complete refresh.

## Adding Text

When adding a new visible UI string:

1. Write the Russian text in the UI code.
2. Add its English translation to `EN` in `s4mo/i18n.py`.
3. Keep text short enough for compact windows.

Example:

```python
EN = {
    "Настройки": "Settings",
}
```

## Notes

Dynamic scan results and some safety messages may still use Russian source text until they are mapped.
For public releases, prefer short phrases and avoid long button labels.
