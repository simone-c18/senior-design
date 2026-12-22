# Cat-A-Log: Hardware Setup

Hardware for the Cat-A-Log smart cat monitoring system (UCF Senior Design, Group A24).
This guide lets anyone rebuild the hardware from scratch and get the same result.

## Parts list

| Part | Notes |
|---|---|
| Raspberry Pi 5 (8GB) | |
| Raspberry Pi AI HAT+ (26 TOPS, Hailo-8) | Includes stacking header, standoffs, screws, PCIe ribbon cable |
| Arducam 12MP IMX708 Camera Module 3 (75°, autofocus) | Includes 15-22 pin Pi 5 camera cable |
| microSD card (32GB) | |
| 27W USB-C power supply (5.1V 5A) | |
| GeeekPi Armor Lite V5 cooler | |
| GL.iNet GL-SFT1200 (Opal) travel router | Private network for the Pi; connected by Ethernet |
| Camera case + mount | |
| Electronic cat toy | 360° auto flying feather bird wand (USB-C rechargeable) |
| Relay module (3.3V compatible) | Wired across the toy's button |
| Breadboard, jumper wires, LED, 330Ω resistor, button | Privacy LED and pause switch |

## 1. Flash the SD card

<!-- Imager settings used (hostname, OS version). -->
- Card: 32GB microSD, reused from an earlier project. Fully wiped first with `sudo diskutil secureErase 0 /dev/diskN`.
- Raspberry Pi Imager v2.0.12
- Device: Raspberry Pi 5
- OS: Raspberry Pi OS (64-bit), Debian Trixie, released 2026-10-06
- SSH key: ed25519, made with `ssh-keygen -t ed25519 -C "catalog-pi"`. Public key pasted into Imager's Remote access step.

## 2. First boot and updates

<!-- Commands ran -->
- Logged in: `ssh <username>@catalog.local` (asks for the SSH key passphrase)
- Pi host key fingerprint (ED25519): SHA256:20gWEXpsrJGafK9aMV93TTzLElngpEoyMNhVGMbQC8o
- System: 64-bit (aarch64), Debian Trixie, kernel 6.18.60 after updates
- Updates: sudo apt update && sudo apt full-upgrade -y
- Lessons learned:
  - "Permission denied (publickey)" with no passphrase prompt: check the username matches Imager exactly.
  - Three different secrets: SSH key passphrase (Mac), Pi password (sudo), Mac password. Save each in the password manager when you create it.
  - Re-flashing the card gives the Pi a new fingerprint: run ssh-keygen -R catalog.local on the Mac first.

## 3. Security setup

<!-- SSH keys only, firewall rules, automatic updates. -->
- Firewall (ufw): default deny incoming, allow outgoing
  - 22/tcp allowed only from the travel router's network (192.168.8.0/24), the home LAN used during setup (192.168.1.0/24) and fe80::/10 (IPv6 link-local)
  - Commands: [config/firewall-setup.sh](config/firewall-setup.sh)
  - Port 8000 (dashboard) to be added once the backend runs
  - Tested: new SSH login still works with firewall on
- SSH hardening: /etc/ssh/sshd_config.d/00-catalog-hardening.conf (copy in [config/00-catalog-hardening.conf](config/00-catalog-hardening.conf))
  - PasswordAuthentication no (key only)
  - KbdInteractiveAuthentication no
  - PermitRootLogin no (default was "without-password")
  - Checked with: sudo sshd -t, then sudo systemctl reload ssh
  - Verified: sudo sshd -T shows all three set to "no"
  - Adding a new person: password login can be turned on briefly so they can add their own SSH key, then must be turned off again
- Automatic security updates: unattended-upgrades (Debian security fixes install daily)
  - Raspberry Pi kernel/firmware updates stay manual (sudo apt full-upgrade) so the AI HAT+ driver doesn't break mid-project
- Disabled rpcbind (port 111, NFS, not needed): sudo systemctl disable --now rpcbind.service rpcbind.socket
- Listening ports (sudo ss -tulpn): only 22 (sshd) and 5353 (avahi, for catalog.local)
- Travel router: GL.iNet Opal at 192.168.8.1. Default admin and Wi-Fi passwords changed. The Pi plugs into a LAN port and has no Wi-Fi network saved.
  - Tested: login works over the router, and still works after a restart


## 4. Assembly

<!-- Order assembled in, with photos from docs/assembly/. -->
1. Cooler: GeeekPi Armor Lite V5. Fan Cable plugged into the Fan connector next to the USB ports.
2. Spacers: 4 spacers in the corner holes and attached with the long screws
3. Stacking header: pressed fully onto the 40 GPIO pins
4. Camera cable: narrow end into CAM/DISP 0 metal contacts facing away from the clip and runs up through the notch in the AI HAT+
5. PCIe ribbon cable: Pi end inserted with contacts facing the USB port and other end into the AI HAT+
6. AI HAT+: rests on the spacers with a small gap above the coolers fan and secured with the 4 short screws.
7. Pre-test camera: Used a previously configured sd card to test camera and make sure AI HAT is detected.
Photos:


## 5. Camera test

<!-- Commands and results. -->
- rpicam-hello --list-cameras → 0 : imx708 [4608x2592 10-bit RGGB] (standard 75°, not _wide)
- Modes: 1536x864 @120fps, 2304x1296 @56fps, 4608x2592 @14fps
- Plan: use 1536x864 for YOLO detection
- Test photo: rpicam-still -n --autofocus-on-capture -o ~/test.jpg
- Copied to Mac: `scp <username>@catalog.local:~/test.jpg ~/Downloads/`
- Result: sharp autofocus, correct colors, good exposure. Photo deleted from Pi after checking.

## 6. AI HAT+ setup and YOLO test

<!-- hailo-all install, device check, YOLO demo, temperature results. -->
- Installed: sudo apt install -y dkms, then sudo apt install -y hailo-all (package 5.1.1), then sudo reboot
- hailortcli fw-control identify → Board Name: Hailo-8, Device Architecture: HAILO8
- HailoRT 4.23.0, firmware 4.23.0, driver 4.23.0 (all match)
- dmesg: "NNC Firmware loaded successfully", device at /dev/hailo0
- Compile models for target: hailo8
- YOLO demo: `rpicam-vid -t 30000 -n --width 1536 --height 864 --post-process-file /usr/share/rpi-camera-assets/hailo_yolov8_inference.json -o ~/yolo-test.mp4`
  - Ran on the Hailo-8 at about 30 fps (891 frames in 30 s)
  - Video must be at least 640x640. The default 640x480 fails with "Low res image larger than video"
  - The general YOLOv8 model drew a box around a real cat but labeled it "dog" (~50%) when seen from behind and backlit. A custom model is needed
- Heat test: 15 minutes of continuous YOLO, 42.2°C at the start, 55.4°C peak, no throttling. Readings: [tests/heat-test-2026-12-18.csv](tests/heat-test-2026-12-18.csv)

## 7. GPIO, privacy LED and pause switch

Not built yet.

<!-- Wiring (pin numbers) and test results. -->

## 8. Toy control

Not built yet. Plan: a relay on a GPIO pin, wired across the toy's button.

<!-- How the toy's button works, how the relay is wired, how to call it from code. -->

## 9. Test results

| Test | Expected | Actual | Pass? |
|---|---|---|---|
| Camera connected for 30 min | Stays connected | | |
| YOLO detects a cat on the HAT | Cat detected | Runs at ~30 fps and boxes the cat, but the general model labeled it "dog" (~50%) (2026-11-27) | Hardware pass; needs custom model |
| Temperature under load (15 min) | Under 80°C, throttled=0x0 | Peak 55.4°C, throttled=0x0 on all 30 readings (2026-12-18) | Pass |
| Toy triggers from code | 10 of 10 | | |
| Toy blocked when rules say no | 0 activations | | |
| Works with internet unplugged | Everything still works | | |
| Port scan (nmap) | Only 22 and 8000 open | | |
