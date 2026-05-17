# Plugin SDK

Plugins subclass `aegis.plugins.base.AegisPlugin` and can implement:

- `on_scan_start(target, context)`
- `on_scan_complete(result, context)`

Keep plugins passive and defensive. Plugins should not attempt authentication, exploitation, brute force, or scope expansion.
