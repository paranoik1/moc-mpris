#!/usr/bin/env bash
set -ex

script=$(realpath 'moc-mpris.py')
service=$(realpath 'moc-mpris.service')

cp $script $HOME/.local/bin/
cp $service $HOME/.config/systemd/user/

systemctl --user enable --now moc-mpris
