# Curto command line
Commands are installed as part of the Curto package. Standard Linux commands are unchanged.

| Command | Function |
|---|---|
| curto help | List commands |
| curto status [--json] | Local system information |
| curto doctor [--json] | Local diagnostics |
| curto update | Show cached APT updates |
| curto update --apply | Refresh signed APT sources and apply upgrades with normal admin authentication |
| curto search blender | Search package cache |
| curto install blender | Install a package (interactive confirmation) |
| curto remove blender | Remove a package (interactive confirmation) |
| curto profile list | List hardware-supported power profiles |
| curto profile performance | Request performance profile |
| curto game --hud -- executable | Launch a selected game with GameMode and MangoHud |
| curto net | NetworkManager device status |
| curto space | Disk usage |
| curto battery | Battery status |
| curto cache --clean | Clear downloaded APT archives only |
| curto store / support / settings / tools | Start a Curto graphical application |

Aliases: curto-info, curto-update, curto-doctor, curto-game. Bash completion is installed. No diagnostics are uploaded automatically; no admin password is stored.

Additional commands: `curto devices` lists PCI/USB, `curto services` reports failed services, `curto logs` prints recent local warning logs, `curto files` opens the file manager, `curto audio` opens the sound mixer, `curto exe [FILE.exe]` starts the experimental EXE interpreter. See [Curto EXE](../compat/README.md) for limitations.
