# Curto — desktop shell (beta)

An original PyQt desktop shell for X11, independent of KDE Plasma's desktop interface. Openbox provides window management underneath it. Curto owns the desktop surface, dock/task bar, searchable icon-grid launcher, desktop shortcuts, time display, workspace selector, quick settings and session controls. Installed applications are launched through their native desktop files. Existing Curto applications work normally.

Choose **Curto** at installation or on the SDDM login screen. KDE Liquid, KDE Plasma, Xfce, GNOME and Cinnamon remain available as alternative sessions. On an existing system install `sudo apt install curto-shell`, sign out and choose Curto at login.

Beta scope: X11 only, primary-monitor desktop and dock, no integrated system tray, not a new compositor or window manager. Openbox handles Alt-Tab, movement, resizing and workspaces. Use NetworkManager settings for Wi-Fi and the included polkit agent for authenticated admin actions. Test on a virtual machine before replacing a production desktop.
