<p align="center">
  <img src="logo.svg" alt="RoMini Storybox" width="280">
</p>

# RoMini

[![CI](https://img.shields.io/github/actions/workflow/status/mzworthington/RoMini/ci.yml?branch=main&style=for-the-badge&logo=github-actions&label=CI)](https://github.com/mzworthington/RoMini/actions/workflows/ci.yml)
[![Quality gate](https://img.shields.io/sonar/alert_status/mzworthington_RoMini?server=https%3A%2F%2Fsonarcloud.io&style=for-the-badge&logo=sonarqube)](https://sonarcloud.io/summary/new_code?id=mzworthington_RoMini)

Screen-free NFC audio player for a Raspberry Pi. Figures start Tracks; the parent maps Tags on the house LAN.

The built box is a 130 mm birch cube. A figure sits on the engraved lid. The speaker grille is the front. The red button and USB-C are on the side.

<p align="center">
  <img src="docs/images/romini/robot-on-box-front.jpeg" alt="Red figure on the birch cube. The speaker grille faces the camera." width="420">
</p>

<p align="center">
  <img src="docs/images/romini/lid-logo-and-grille.jpeg" alt="Engraved RoMini lid and the front speaker grille." width="720">
</p>

## Set up the Pi

Use a **Raspberry Pi 4** with Lite OS, house Wi-Fi and SSH. The player is a GitHub Release **wheel** (`bin/install-pi`). There is no repo on the box. HAT jumpers, buttons, overlay and library disk: [docs/hardware.md](docs/hardware.md) and [docs/guide.md](docs/guide.md) §3.

1. **Flash.** Raspberry Pi Imager → **Lite 64-bit**. Enable SSH (key), house Wi-Fi (country GB), hostname `romini` and user `pi`. Do not expand the card to fill the disk if you will add a `romini-data` partition later. Use a **≥3A** USB-C PSU (or the UPS HAT USB-C on battery).
2. **Boot and SSH.** Wait until the ACT LED settles. From a laptop on the same Wi-Fi:

   ```bash
   ssh pi@romini.local
   ```

   If `.local` fails, find the lease in the Google Wifi / router client list and SSH to that IPv4.
3. **Install the player** (one command, on the Pi):

   ```bash
   curl -fsSL https://raw.githubusercontent.com/mzworthington/RoMini/main/bin/install-pi | bash
   ```

   That `apt`s Python/mpv/Avahi, installs the latest `romini-*.whl` into `/var/lib/romini/install/venv`, turns on SPI and I2C, writes systemd + Avahi, and enables `romini-core` plus `romini-update.timer`.
4. **Open the dashboard.** On the house LAN: [http://romini.local](http://romini.local). Upload MP3s and map Tags there. Settings shows what the box has done. Tracks live in `/var/lib/romini/library`, not in the wheel.

## Update the player

The box installs the latest **GitHub Release** wheel into `/var/lib/romini/install/venv`. Automatic updates stay **off** unless `ROMINI_OTA_AUTO=true` in `/etc/romini/env`. The timer still runs 5 minutes after boot and at **03:15**, and exits without installing while that flag is off. Laptop commits are not on the box until that Release exists. Do not `git pull` — there is no repo on the Pi.

Force one update from Settings → **Check for Updates Now** (the page asks you to confirm), or SSH with nothing playing:

```bash
sudo /var/lib/romini/install/venv/bin/python -m romini.composition.update --now
sudo journalctl -u romini-update.service -n 50 --no-pager
/var/lib/romini/install/venv/bin/pip show romini
```

The updater **skips while** a Track is playing (mpv `pause == false`). Lift the figure first.

Optional PAT if GitHub rate-limits you: `GITHUB_TOKEN` and `GITHUB_REPO` in `/etc/romini/env` (`chmod 600`). To turn automatic updates back on, add `ROMINI_OTA_AUTO=true` to that file.

## Laptop (`sim`)

```bash
./bin/bootstrap
make test
./bin/sim
```

Dashboard on the laptop is `http://127.0.0.1:8080`. Same domain as the box; NFC/GPIO/player are fakes.

## Prove an upgrade (no SD flash)

`sim` does not exercise OTA. To catch a wheel that would brick the next update, spin up a local data tree with the **last older GitHub Release** installed, then upgrade to a wheel built from this tree:

```bash
./bin/ota-emulate
```

That uses a throwaway tree under `var/ota-emulate/` (`ROMINI_OTA_DATA`, not `ROMINI_DATA`), `pip install`s the baseline into `install/venv`, runs the same `apply_update` path the timer uses, and checks that the library marker survives and `romini-core` still imports. It will not wipe your laptop sim library. CI runs this on every PR before a Release can cut.

## Public site

The zone `romini.party` is owned by [edge-dns](https://github.com/mzworthington/edge-dns). This repo owns the product resources and the deploys. Preview and apply for the Pulumi stack live in the [edge-dns reusable workflow](https://github.com/mzworthington/edge-dns/blob/main/docs/reusable-cloudflare-ci.md).

| What | Where | Pipeline |
|------|--------|----------|
| D1 `romini-demo`, R2 `romini-demo`, Worker shell, `demo.romini.party` | `infra/cloudflare` (Pulumi stack `prod`) | `.github/workflows/pulumi-cloudflare.yml` previews on pull requests and applies on `main` after the `pulumi-prod` environment approves |
| Demo dashboard script and `migrations/0001_state.sql` | `deploy/demo` | `deploy-demo` in `.github/workflows/ci.yml` on `main`, after verify (`uv run pywrangler deploy`) |
| Landing page on `romini.party` and `www` | `deploy/party` | `.github/workflows/party.yml` when that directory changes on `main` |

The database `5948544a-74ae-4e4e-922c-908af99e4b9a` and bucket `romini-demo` already exist and are protected in the Pulumi stack. The Cloudflare account and zone ids are in `infra/cloudflare/hosting.yaml`. Repository secrets are `CLOUDFLARE_API_TOKEN` and `PULUMI_ACCESS_TOKEN`. `setup-cloudflare-hosting` (edge-dns `cmd` on `PATH`) copies them from Bitwarden.

`romini.party` and `www.romini.party` are one page: a circular picture of RoMini, **find out more** linking to [Building a story box for Romy](https://mzworthington.co.uk/open-source/building-a-story-box-for-romy), **demo dashboard** linking to `demo.romini.party`, and the same footer as the parent dashboard.

Those two public sites load cookieless [PostHog](https://posthog.com) pageviews through `https://a.mzworthington.co.uk`. Session replay is off. The project key is the `POSTHOG_TOKEN` GitHub Actions secret, baked at deploy. It is not in git. The house box at `romini.local` does not send these events. The notice is [/privacy](https://romini.party/privacy).

Catalog content is a separate seed:

```bash
python -m romini.adapters.cloudflare.seed path/to/catalog.yaml > seed.sql
cd deploy/demo && uv run pywrangler d1 execute romini-demo --remote --file=../../seed.sql
```

Story Studio characters and stories ship with the demo worker from `src/romini/composition/demo_content`. A backup download from the demo includes that studio and the catalog. Restore stays off on the public demo.

## Parent dashboard

On the box, Avahi is `http://<hostname>.local` (usually [http://romini.local](http://romini.local)).

<!-- <p align="center">
  <img src="docs/brand/dashboard.png" alt="RoMini parent dashboard" width="720">
</p> -->

![Live player](./docs/images/home.png)


Tab-by-tab screens: [docs/dashboard.md](docs/dashboard.md).

| Doc | Role |
|-----|------|
| [docs/guide.md](docs/guide.md) | Full laptop + Pi walkthrough |
| [docs/dashboard.md](docs/dashboard.md) | Parent UI screenshots |
| [docs/hardware.md](docs/hardware.md) | BOM, PN532 SPI, UPS, GPIO |
| [docs/fabrication.md](docs/fabrication.md) | 3 mm birch cube, laser-cut by [Cutting Edge CNC](https://cuttingedgecnc.co.uk/) |
| [docs/pi-setup.md](docs/pi-setup.md) | Headless flash checklist |
| [docs/PRD_001.md](docs/PRD_001.md) | Product requirements |
| [docs/spec.md](docs/spec.md) | Gherkin, glossary |
| [docs/architecture.md](docs/architecture.md) | Hexagon, OTA, overlay |
| [docs/ADRs/README.md](docs/ADRs/README.md) | Hard-to-reverse choices |
