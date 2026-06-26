# 🚀 Makeli WS-SSH Tunnel

A high-performance WebSocket Proxy for SSH tunneling, designed for HTTP Custom and similar apps. Supports both Port 80 (Plain) and Port 443 (SSL/TLS) with a beautiful luminous green branding and professional HTML banners.

## ✨ Features
* **Dual Port Support:** Runs on Port 80 and Port 443 simultaneously.
* **Makeli Handshake:** Custom "101 Switching Protocols" with Bold Red and Luminous Green branding.
* **HTML Banner:** Centered, colorful server message compatible with HTTP Custom.
* **Auto-Installer:** Sets up Python dependencies, SSL certificates, and Systemd services.
* **User Manager:** Includes the `ws-menu` command to create and manage SSH accounts.

## 🛠️ Quick Installation

Run this one-line command to install everything on your VPS:

```bash
wget https://raw.githubusercontent.com/yalonduba23-max/makeli/main/ws_setup.sh && chmod +x ws_setup.sh && ./ws_setup.sh
