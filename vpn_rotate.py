import asyncio
import os
import random
import sys
import aiohttp
import psutil

base_dir = os.path.dirname(os.path.abspath(__file__))
ovpn_files_dir = os.path.join(base_dir, "vpns")
routes_dir = os.path.join(base_dir, "routes.txt")
cred_file = os.path.join(base_dir, "cred", "proton_credentials.txt")
ovpn_files = [f for f in os.listdir(ovpn_files_dir) if f.endswith('.ovpn')]
routes = []
with open(routes_dir, 'r') as f:
    route = f.readline().strip()
    while route:
        routes.append(route)
        route = f.readline().strip()


async def print_current_ip():
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get('https://httpbin.org/ip') as response:
                data = await response.json()
                ip = data.get('origin')
                print(f"Current IP: {ip}")
    except Exception as e:
        print("Error fetching IP address:", e)


async def connect_vpn(ovpn_file):
    command = [
        "sudo", "openvpn",
        "--config", os.path.join(ovpn_files_dir, ovpn_file),
        "--auth-user-pass", cred_file,
        "--dev", "tun",
        "--route-nopull",  # Prevent pulling routes from the server
    ]
    #Add routes
    for route in routes:
        command.extend(["--route", route, "255.255.255.255"])
    
    print("Launching VPN process with command:", " ".join(command))

    # Create subprocess and await for completion
    process = await asyncio.create_subprocess_exec(*command)
    print(f"VPN process started with PID: {process.pid}")
    return process


async def disconnect_vpn(vpn_process):
    if vpn_process:
        print(f"Disconnecting VPN: {vpn_process.pid}")
        try:
            vpn_process.terminate()  # Gracefully terminate the VPN process
            await asyncio.wait_for(vpn_process.wait(), timeout=5)  # Await termination
            print("VPN disconnected successfully.")
        except asyncio.TimeoutError:
            print("Graceful termination failed. Forcing kill.")
            vpn_process.kill()  # Force kill if termination fails
        except Exception as e:
            print("Error disconnecting VPN:", e)
    kill_openvpn_processes()


def kill_openvpn_processes():
    """Kill any lingering OpenVPN processes"""
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            # Check if the process name contains 'openvpn' (case insensitive)
            if 'openvpn' in proc.info['name'].lower():
                try:
                    # Ensure process is still alive and can be terminated
                    if proc.is_running() and proc.status() not in ['zombie', 'terminated']:
                        print(f"Terminating OpenVPN process with PID: {proc.info['pid']}")
                        proc.terminate()  # Attempt to terminate
                        proc.wait(timeout=5)  # Wait for it to exit
                        print(f"Terminated OpenVPN process: {proc.info['pid']}")
                    else:
                        print(f"Skipping already terminated or zombie process: {proc.info['pid']}")
                except psutil.NoSuchProcess:
                    print(f"Process {proc.info['pid']} no longer exists.")
                except psutil.AccessDenied:
                    print(f"Access denied to terminate process {proc.info['pid']}. Trying to run the script with elevated privileges.")
                    # If permission denied, try using sudo
                    import subprocess
                    subprocess.run(['sudo', 'kill', str(proc.pid)], check=False)
                    print(f"Process {proc.info['pid']} terminated successfully.")
                except Exception as e:
                    print(f"Error terminating OpenVPN process {proc.info['pid']}: {e}")
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess) as e:
            print(f"Error handling process {proc.info['pid']}: {e}")


async def rotate_vpn(current_vpn_process=None):

    kill_openvpn_processes()
    new_ovpn_file = random.choice(ovpn_files)
    print(f"Connecting to {new_ovpn_file}")
    current_vpn_process = await connect_vpn(new_ovpn_file)
    

    if current_vpn_process:
        print("Connected Successfully\n")
        await asyncio.sleep(40)
        await print_current_ip()
        return current_vpn_process
    else:
        print("Connection Failed")
    return None
    

async def rotate_vpn_loop():
    current_vpn_process = await rotate_vpn(current_vpn_process=None)

    try:

        while True:

            current_vpn_process = await rotate_vpn(current_vpn_process=current_vpn_process)
    except KeyboardInterrupt:
        sys.exit()


# Run the async main function
if __name__ == "__main__":
    try:
        asyncio.run(rotate_vpn_loop())
    except KeyboardInterrupt:
        print("Program interrupted by user.")
