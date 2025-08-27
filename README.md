## Get Started

### On Linux
Ensure Python3.8 is installed in a virtual environment, then in the database directory run 

```bash
pip3.8 install -r "../requirements.txt"

```
If using ubuntu, ensure that openvpn is installed by using

```bash
sudo apt update

```
if prompted, then
```bash
sudo dpkg --configure -a
```
finally 
```bash
sudo apt install openvpn
```

For acquiring access VPN's, sign in to ProtonVPN, navigate to account and copy both
OpenVPN / IKEv2 username
OpenVPN / IKEv2 password

Then navigate to cred/proton_credentials.txt and place the username on the first line, and password on the second line.

For acquiring the .ovpn files themselves, go back to ProtonVPN, then
1. Navigate to the downloads page, scroll down and in the section 'Select Platform' select the Linux radio button
2. Underneath the 'Select config file and download' section, download VPN's from desired region
3. Once downloaded, place the .ovpn files a folder called 'vpns' insde the vpn directory. E.g it should be vpn/vpns/ovpnfile.ovpn



Once desired amount of vpn files are added, run 
```bash
sudo /path/to/venv/src/bin/python3.8 vpn_rotate.py
```

## no ask for sudo password

to not ask for sudo password, add the following to the end of the command
```bash
sudo visudo
```
then add the following to the end of the file
```bash
yourusername ALL=(ALL) NOPASSWD: /path/to/venv/src/bin/python3.8 vpn_rotate.py
yourusername ALL=(ALL) NOPASSWD: /bin/kill
```
