FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends xvfb gtk-3-examples gtk-4-examples imagemagick xdotool adwaita-icon-theme fonts-dejavu-core dbus-x11 at-spi2-core libgtk-3-bin >/dev/null && rm -rf /var/lib/apt/lists/*
