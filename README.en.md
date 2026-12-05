[العربية](README.md) | **English**

<p align="center">
  <img src="docs/images/banner.en.png" alt="Shen — your PGP keys, kept safe" width="100%">
</p>

<p align="center">
  <a href="https://github.com/AdamG00D/Shen/actions/workflows/ci.yml"><img src="https://github.com/AdamG00D/Shen/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/AdamG00D/Shen/releases/latest"><img src="https://img.shields.io/github/v/release/AdamG00D/Shen?label=release" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-blue" alt="GPL-3.0"></a>
  <img src="https://img.shields.io/badge/Android-8%2B-3DDC84?logo=android&logoColor=white" alt="Android 8+">
  <img src="https://img.shields.io/badge/OpenPGP-RFC%209580-6E56CF" alt="OpenPGP">
</p>

# Shen — شِن

🌐 **Website:** [adamg00d.github.io/Shen](https://adamg00d.github.io/Shen/en/)

An **OpenPGP** key manager for Android in the spirit of Kleopatra: create your keys, add other people's keys, and
encrypt, decrypt, sign and verify text and files. **Fully offline** — the app has no INTERNET permission at all, so it
cannot send anything anywhere.

The name comes from the ancient Egyptian **shen ring** — a loop of rope tied at the bottom, the symbol of protection,
which stretched into the cartouche that protected a king's name.

## Features

- **Separate profiles** (personal, work...) — each with its own keys and contacts, and optionally its **own password**.
- **Contacts**: someone's public key lives in the profile you added it to (the default), or can be **shown in all
  profiles**.
- **Key verification**: scan a **QR code** from the other person's phone, compare fingerprints yourself, or **certify**
  their key with yours.
- **Encrypt / decrypt** text and files of any size, to one or more people or with a password. Decrypted files are only
  ever written where you choose.
- **Sign / verify**: cleartext signatures or detached `.sig` files, with a plain green / yellow / red result.
- **Key management**: Ed25519 (default), RSA-4096, the new v6 format or a **quantum-resistant key** (ML-KEM + X25519);
  change expiry or passphrase, add identities, revoke — a **revocation certificate** is created with every key.
- **Quantum-resistant**: hybrid ML-KEM-768 + X25519 encryption (RFC 9980) — a message stays secret unless both are
  broken. Shen tells you whether a message will really be quantum-resistant (it's only as strong as its weakest
  recipient).
- **Encrypted backups** (everything or one profile) in an open OpenPGP format you can decrypt without Shen.
- **Share → Shen** and **Open with** for `.asc` / `.pgp` / `.sig` files.
- **Arabic and English**, light and dark themes, accent colours.

## Security at a glance

- All data is encrypted with AES-256-GCM. The master key is protected by your master password (Argon2id) **and** an
  Android Keystore key (StrongBox when available) — copying the app's files off the phone is useless.
- Secret keys stay encrypted with their own passphrases inside the vault.
- Fingerprint unlock is optional and **cryptographically bound**: the fingerprint decrypts the vault key itself.
- Auto-lock, screenshots blocked, a clipboard that clears itself, Android backups disabled, and the master password is
  asked again for anything dangerous (exporting a secret key, deleting).
- Every password (master, profile, key) has an attempt limit: 4 free tries, then waits that grow up to 15 minutes.
- The OpenPGP engine is [PGPainless](https://pgpainless.org) on Bouncy Castle (audited by Cure53); tests check
  interoperability with GnuPG in both directions, and with Sequoia (`sq`) for quantum-resistant keys.

Details and known limitations: [SECURITY.md](SECURITY.md). Storage layout: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Download

From the [releases page](https://github.com/AdamG00D/Shen/releases/latest):

| File | For |
|---|---|
| `Shen-<ver>-arm64-v8a.apk` | **Most phones** — pick this if unsure |
| `Shen-<ver>-armeabi-v7a.apk` | Older or low-end phones |
| `Shen-<ver>-x86_64.apk` | Emulators and Chromebooks |
| `Shen-<ver>-universal.apk` | Any device (larger download) |

Android 8.0 or newer.

### Verify the download

Every release has `SHA256SUMS.txt` and its signature `SHA256SUMS.txt.asc`, made with the release key
([docs/shen-release-key.asc](docs/shen-release-key.asc)), fingerprint:

```
B2D4 53B8 5430 D721 C173   3C1F B0E8 ADA6 3BD7 84BC
```

```bash
gpg --import shen-release-key.asc
gpg --verify SHA256SUMS.txt.asc SHA256SUMS.txt
sha256sum -c SHA256SUMS.txt --ignore-missing
```

## Using your key in Kleopatra / GnuPG

Export the secret key from the key's page (**Export secret key**) and import the `.asc` file in Kleopatra or with
`gpg --import`. It keeps its passphrase.

> **Ubuntu 26.04 only:** its libgcrypt 1.12.0 can't use passphrase-protected secret keys imported from other
> programs ("Bad passphrase"). Run `gpg --passwd <your email>` once after importing (you can keep the same passphrase).
> Debian, Fedora, Arch and Ubuntu 24.04 are not affected (tested).

## Quantum-resistant keys on a computer

gpg and Kleopatra can't encrypt to or decrypt with these keys yet (GnuPG uses a different post-quantum format, not
RFC 9980), but they import the public key and verify your signatures as usual. On a computer use
[Sequoia](https://sequoia-pgp.org) (`sq` with RFC 9980 support, built with OpenSSL 3.5 or newer — tested with Fedora's sq
1.5.0: `sudo dnf install sequoia-sq`):

```bash
sq decrypt --recipient-file my-secret-key.asc message.asc          # asks for the key's passphrase
sq encrypt --for-file friends-key.asc --signer-file my-secret-key.asc file.txt
sq verify --signer-file friends-key.asc --signature-file file.txt.sig file.txt
```

When writing to someone on Kleopatra, encrypt with your ordinary key (Ed25519 / X25519).

## Building

```bash
flutter pub get
flutter analyze && flutter test
(cd android && ./gradlew :app:testDebugUnitTest)   # crypto core + GnuPG and sq interop (when installed)
flutter build apk --release                          # without the signing key it is signed with the debug key
```

Needs Flutter (stable), JDK 17+ and the Android SDK. Official releases are built with `scripts/build_release.sh`.

## Contributing

Welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md). Security issues **don't go in public issues** — see
[SECURITY.md](SECURITY.md). What's done, what's coming soon and what's not planned is in [ROADMAP.md](ROADMAP.md).

## License

[GPL-3.0-or-later](LICENSE). The IBM Plex Sans Arabic font is under the [SIL OFL 1.1](assets/fonts/OFL.txt).
