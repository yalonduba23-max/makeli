#!/bin/bash

# --- Check for Root ---
if [ "$EUID" -ne 0 ]; then 
  echo "Please run as root"
  exit
fi

echo "[*] INSTALLING DEPENDENCIES..."
apt update
apt install python3 python3-pip openssl systemd sed curl wget -y
pip3 install uvloop

# --- Directory Setup ---
mkdir -p /etc/ssh-ws
cp websocket.py /etc/ssh-ws/websocket.py

# --- SSL Setup ---
openssl req -x509 -newkey rsa:4096 -keyout /etc/ssh-ws/key.pem -out /etc/ssh-ws/cert.pem -sha256 -days 3650 -nodes -subj "/CN=makeli.com"

# --- HTML Banner Setup ---
cat <<EOF > /etc/ssh/makeli_banner
<p align="center">
<font color="#FF0000"><b>◈━━━━━━━━━━━━━━◈</b></font><br>
<font color="#00FF00"><b>🚀 MAKELI PREMIUM TUNNEL 🚀</b></font><br>
<font color="#FF0000"><b>◈━━━━━━━━━━━━━━◈</b></font><br>
<font color="#FFFFFF"><b>Status:</b> Online</font> | <font color="#00FF00"><b>Speed:</b> High</font><br>
<font color="#FF0000"><b>◈━━━━━━━━━━━━━━◈</b></font>
</p>
EOF
sed -i '/^Banner/d' /etc/ssh/sshd_config
echo "Banner /etc/ssh/makeli_banner" >> /etc/ssh/sshd_config
systemctl restart ssh

# --- Systemd Service ---
cat <<EOF > /etc/systemd/system/websocket.service
[Unit]
Description=Makeli WS-SSH
After=network.target

[Service]
Type=simple
WorkingDirectory=/etc/ssh-ws
ExecStart=/usr/bin/python3 /etc/ssh-ws/websocket.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable websocket
systemctl restart websocket

# --- Create the Menu Script ---
cat <<'EOF' > /usr/local/bin/ws-menu
#!/bin/bash
clear
echo -e "\e[1;32mMAKELI MANAGEMENT MENU\e[0m"
echo "1) Create SSH User"
echo "2) Restart WebSocket Service"
echo "3) View Service Logs"
echo "4) Exit"
read -p "Option: " opt

case $opt in
  1)
    read -p "Username: " user
    read -p "Password: " pass
    read -p "Days: " days
    exp=$(date -d "+$days days" +"%Y-%m-%d")
    useradd -s /sbin/nologin -e "$exp" "$user"
    echo "$user:$pass" | chpasswd
    echo "User $user created until $exp"
    ;;
  2) systemctl restart websocket && echo "Restarted." ;;
  3) journalctl -u websocket -f ;;
  *) exit ;;
esac
EOF
chmod +x /usr/local/bin/ws-menu

# --- Alias ---
echo "alias ws-menu='/usr/local/bin/ws-menu'" >> ~/.bashrc
source ~/.bashrc

echo "SETUP FINISHED! Type 'ws-menu' to manage users."
