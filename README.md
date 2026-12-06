# Myron unofficial OTA

OTA metadata for xt0032rus's Project Infinity-X builds for Redmi K90 Pro Max / POCO F8 Ultra (`myron`). This is an independent repository, not a fork or the official Infinity-X update channel.

ZIP files are hosted at [SourceForge](https://sourceforge.net/projects/poco-f8-ultra/files/Project_Infinity/). This repository contains only update lists, release notes and the metadata generator.

## Installation / Установка

**Clean installation on HyperOS 4.0 CN / Чистая установка на основе HyperOS 4.0 CN**

[English installation guide](INSTALLATION.md) · [Инструкция на русском](INSTALLATION.ru.md)

## Full changelog

[English](CHANGELOG.md) · [Русский](CHANGELOG.ru.md) · [Updater text](17/changelog/myron.txt)

These documents contain the full development history, including committed changes that have not yet shipped. They do not imply that every listed change is included in the ZIP currently advertised by a feed. The Updater text includes both languages.

## Select the build variant

The Myron tree defaults to GApps. For Vanilla, set `export WITH_GAPPS=false` **before** the usual lunch/build commands. For GApps, set `export WITH_GAPPS=true` (or use the default). The same variable selects the corresponding OTA overlay. The metadata generator detects the variant from the actual ZIP filename.

Для Vanilla выполни `export WITH_GAPPS=false` до обычных команд lunch/сборки; для GApps — `export WITH_GAPPS=true`. Обновлятор будет использовать JSON выбранного варианта.

## Release a build

1. Build and test a **full A/B** `GAPPS-UNOFFICIAL` or `VANILLA-UNOFFICIAL` ZIP for Myron, using the same signing keys as installed builds.
2. Upload the unchanged ZIP to the `Project_Infinity` folder on SourceForge.
3. Generate the matching channel from the **actual ZIP**, not its upload date or an older build's JSON:

   ```sh
   python3 tools/generate_ota.py /absolute/path/Project_Infinity-X-4.3-myron-06.12.2026-GAPPS-UNOFFICIAL.zip --check-remote
   ```

   The command reads the A/B metadata and payload properties, checks the device and full-package format, hashes the ZIP and writes `17/gapps/myron.json` or `17/vanilla/myron.json`. `--check-remote` compares its size and MD5 with SourceForge's file listing before updating the feed. A failed check leaves the feed untouched. The example filename is illustrative; use your real package.

4. Update `17/changelog/myron.txt` with the changes actually included in that release. Do not copy unbuilt changes into published release notes.
5. Review the diff, then commit and push this repository's `main` branch. Publish metadata **after** the ZIP is downloadable.

Updater endpoints:

- [GApps](https://raw.githubusercontent.com/xt0032rus/myron_ota/main/17/gapps/myron.json)
- [Vanilla](https://raw.githubusercontent.com/xt0032rus/myron_ota/main/17/vanilla/myron.json)
- [Release notes](https://raw.githubusercontent.com/xt0032rus/myron_ota/main/17/changelog/myron.txt)

The Myron device tree supplies the matching Updater overlay. The first ROM with this overlay must be installed manually; earlier ROMs still point at the official server. Updater displays only entries whose embedded build timestamp is newer than the installed build. A feed with an older release correctly offers no update.

Do not mix GApps and Vanilla channels, change signing keys between releases, or advertise an incremental package as a full update. The generator does not sign packages or replace the updater's package/payload verification. It never uploads ZIPs, commits, pushes or builds a ROM.

## Русский

Это отдельный OTA-канал неофициальных сборок xt0032rus для Myron. ZIP хранятся на SourceForge, JSON и чейнджлог — здесь. Сборка остаётся `UNOFFICIAL`.

Сначала собери и проверь полный A/B ZIP с прежними ключами подписи, загрузи его в папку `Project_Infinity`, затем выполни команду выше с настоящим ZIP и `--check-remote`. Генератор возьмёт дату из метаданных прошивки, вычислит MD5 и размер, проверит файл на SourceForge и обновит канал соответствующего варианта. После этого обнови чейнджлог, проверь diff и отправь коммит.

Первую сборку с новым overlay обновлятора нужно установить вручную. Более старые версии продолжают обращаться к официальному серверу. Если в JSON указана сборка старше установленной, предложение обновления не появится — это штатное поведение.

## Initial snapshot

The initial feeds describe the existing SourceForge releases: GApps 4.2 (28 November 2026) and Vanilla 4.2 (23 November 2026). Their device and build timestamps were read directly from the remote ZIP metadata with bounded HTTP range requests; size and MD5 came from SourceForge's RSS listing. These entries do not contain the later December source fixes. A newer 4.3 build will not offer either older package.
