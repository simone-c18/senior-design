#!/bin/sh
# Firewall setup for the Cat-A-Log Pi. Run on the Pi with: sudo sh firewall-setup.sh
# Keep your current SSH window open and test a new login before closing it.
set -e

apt install -y ufw
ufw default deny incoming
ufw default allow outgoing

# SSH from the travel router's network
ufw allow from 192.168.8.0/24 to any port 22 proto tcp comment 'SSH from travel router'
# SSH over IPv6 from the same local network
ufw allow from fe80::/10 to any port 22 proto tcp comment 'SSH from home LAN IPv6'
# The home network used during the first setup (192.168.1.0/24) was also allowed.
# It is left out here because the Pi now runs on the travel router.

# Dashboard: turn on once the backend runs on the Pi
# ufw allow from 192.168.8.0/24 to any port 8000 proto tcp comment 'Dashboard'

ufw --force enable
ufw status verbose
