# Curto Settings
Support requests use the official GitHub CLI when the user has authorized it, and otherwise open a prefilled issue in the browser. The issue is public and the user explicitly confirms submission. Do not enter credentials or remote access codes into an Issue.

Desktop sharing opens KDE Krfb. Only accept expected invitations and keep unattended access off. This is a local-network or independently secured VPN solution, not an internet relay. No preconfigured admin password or hidden remote service is installed.

Ubuntu package updates use Discover; unattended-upgrades is configured for periodic signed Ubuntu security updates. Curto-specific versions are detected from public GitHub releases and announced at login. A DEB package is provided for manual installation with user authorization. An independently signed APT repository is needed for unattended Curto-specific upgrades; it is not configured in this release.

GitHub login is handled through a GUI browser device authentication flow using the system GitHub CLI (which uses the system credential store when available). No token is embedded in the application or repository.

Administrative requests use PolicyKit's local administrator authentication. A fixed root-owned helper permits only checking permission or refreshing APT package metadata; there is no general root shell and no global password. All user-facing functions are graphical.

The ticket chat fetches and posts GitHub issue comments using the authorized account. Repository write access unlocks the operator queue and client controls. Chat is public, not a private relay. KRFB hosts the session and KRDC connects on a reachable network; share credentials through a separate trusted channel. No remote elevation is granted automatically.
