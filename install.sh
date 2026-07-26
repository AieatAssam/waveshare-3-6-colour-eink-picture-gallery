#!/bin/bash
# Installs the eink-gallery systemd service and enables it on boot.
# Run from within the eink-gallery directory on the Pi.
set -euo pipefail

cd "$(dirname "$0")"

sudo cp systemd/eink-gallery.service /etc/systemd/system/eink-gallery.service
sudo systemctl daemon-reload
sudo systemctl enable eink-gallery.service
sudo systemctl restart eink-gallery.service
sleep 2
systemctl --no-pager status eink-gallery.service
