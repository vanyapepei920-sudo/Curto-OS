# Curto APT archive — Ubuntu 24.04 amd64

This is an independent Curto repository, not the official Ubuntu or Debian archive. Initial publication requires the owner to initialize a signing key. Until then, download the verified DEB artifact from [Actions](https://github.com/vanyapepei920-sudo/Curto-OS/actions/workflows/apt.yml) and run `sudo apt install ./*.deb` from the directory containing the ten packages.

## One-time owner setup (no local terminal)

1. Create a short-lived [fine-grained token](https://github.com/settings/personal-access-tokens/new), restricted to Curto-OS alone, with repository Secrets read/write.
2. Save it as [repository Actions secret](https://github.com/vanyapepei920-sudo/Curto-OS/settings/secrets/actions/new) `CURTO_BOOTSTRAP_TOKEN`. Never post the token in issues, chat, logs, or commit it.
3. Open [Create Curto APT signing key](https://github.com/vanyapepei920-sudo/Curto-OS/actions/workflows/bootstrap-apt-key.yml), select main, run the workflow and type CREATE. The workflow initializes an RSA signing key and stores its protected private material in encrypted Actions secrets. It refuses to overwrite an existing key. It prints only the public key fingerprint. Revoke the bootstrap token after success.
4. The [APT publisher](https://github.com/vanyapepei920-sudo/Curto-OS/actions/workflows/apt.yml) runs automatically after successful setup; it can also be started manually. Check the publication summary and record the fingerprint. The public archive branch is apt-repository. Do not delete the permanent signing secrets; a key rotation requires an explicit migration. Keep a secure backup if generating your key externally instead.

## Connect a compatible system after first signed publication

```bash
url=https://raw.githubusercontent.com/vanyapepei920-sudo/Curto-OS/apt-repository
curl -fsSL "$url/curto-archive-keyring.gpg" -o /tmp/curto-archive-keyring.gpg
gpg --show-keys --with-fingerprint /tmp/curto-archive-keyring.gpg
```

Compare the fingerprint with the trusted workflow summary or a separately authenticated project announcement. Stop if it does not match. Then:

```bash
sudo install -Dm644 /tmp/curto-archive-keyring.gpg /usr/share/keyrings/curto-archive-keyring.gpg
printf 'deb [arch=amd64 signed-by=/usr/share/keyrings/curto-archive-keyring.gpg] %s stable main\n' "$url" | sudo tee /etc/apt/sources.list.d/curto.list
sudo apt update
sudo apt install curto-suite
# Or install an individual application:
sudo apt install curto-store
sudo apt install curto-vpn
sudo apt install curto-diagnostics
sudo apt install curto-cursor
sudo apt install curto-shell
```

Future packages can be updated via `sudo apt update && sudo apt upgrade`, PackageKit or the Curto updater. Each version must be immutable and incremented before publishing changed package content. The independent EXE interpreter is a limited experimental tool, not a general Windows compatibility layer.
