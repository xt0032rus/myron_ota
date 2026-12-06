# Installing Project Infinity-X on Myron

**Redmi K90 Pro Max / POCO F8 Ultra · Unofficial builds by xt0032rus**

[Русский](INSTALLATION.ru.md) · [Download the ROM](https://sourceforge.net/projects/poco-f8-ultra/files/Project_Infinity/) · [Changelog](CHANGELOG.md)

> **Required installation base: HyperOS 4.0 CN.** This guide covers a clean installation after flashing the full Chinese HyperOS 4.0 package. This procedure has not been confirmed for other regions or versions.
>
> **All user data will be erased.** Back up photos, files and other important data outside the phone before starting. You need an unlocked bootloader, ADB/Fastboot on your computer, and a recovery compatible with Myron and the selected build.

## Installation steps

1. **Prepare the full HyperOS 4.0 CN package.**
   Download the full HyperOS package for your device. An incremental OTA update is not suitable for this step. Separately, download the Project Infinity-X ZIP for Myron using the link above.

2. **Install HyperOS 4.0 CN.**
   Flash the full package using the method intended for its format. Keep the bootloader unlocked: do not select a flashing option that relocks it.

3. **Wait for the automatic reboot.**
   After a successful installation, do not press any buttons or interrupt the device while it starts.

4. **Allow HyperOS to boot completely.**
   Wait until the initial setup screen or home screen appears before proceeding with Project Infinity-X.

5. **Install a compatible recovery.**
   Reboot into Fastboot and install recovery using instructions specifically for Myron. Use the image recommended for this build; use TWRP only if its compatibility has been confirmed. Do not use images or commands intended for other devices.

6. **Install Project Infinity-X through ADB Sideload.**
   Boot into recovery and select **ADB Sideload / Apply update from ADB**. On your computer, run:

   ```sh
   adb sideload Project_Infinity-X-myron.zip
   ```

   Replace the example with the actual name of the downloaded ZIP. Wait for the successful installation message **on the recovery screen**. If installation fails, do not proceed to the next steps.

7. **Check the installed system slot.**
   The next boot must use the slot where Project Infinity-X was installed. If the installer already selected it automatically, no additional switch is needed. If recovery requires a manual switch, follow the installation result — do not guess between slot A and slot B.

8. **Format Data.**
   In recovery, select **Format Data**, not a cache wipe or a regular Wipe operation. Confirm the data deletion. Menu names may differ between recoveries.

9. **Boot into the system.**
   Select **Reboot to System** and wait for the first boot to finish.

## If the system does not boot

If an error appears, the device stays on the boot logo, or it returns to recovery:

- Save the exact error message and the recovery log, if available.
- Check that you used the full HyperOS 4.0 CN package, a Myron ROM ZIP and a compatible recovery, and that ZIP installation completed successfully.
- If another clean installation is needed, start again from step 1 and repeat the complete procedure.
- If the failure repeats, provide the build maintainer with the log, package versions and recovery version before trying again.

This procedure cannot guarantee protection against a software brick. Do not flash unrelated images or relock the bootloader to resolve an installation error.

---

This is a **clean installation** guide. It does not require reinstalling HyperOS and formatting data for every routine OTA update; follow the notes for the specific release when updating.
