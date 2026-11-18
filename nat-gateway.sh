#!/bin/sh
set -eu

iptables -P FORWARD DROP

iptables -A FORWARD \
  -s 10.73.20.0/24 -d 10.73.10.10 \
  -p tcp --dport 80 \
  -m conntrack --ctstate NEW,ESTABLISHED -j ACCEPT

iptables -A FORWARD \
  -s 10.73.10.10 -d 10.73.20.0/24 \
  -m conntrack --ctstate ESTABLISHED -j ACCEPT

iptables -t nat -A POSTROUTING \
  -s 10.73.20.0/24 -d 10.73.10.10 \
  -p tcp --dport 80 \
  -j SNAT --to-source 10.73.10.254

exec tail -f /dev/null
