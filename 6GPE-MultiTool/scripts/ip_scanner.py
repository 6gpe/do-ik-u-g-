import requests
from colorama import Fore, init
init(autoreset=True)

def run():
    ip_address = input(f"{Fore.RED}[*] {Fore.GREEN}Enter Target IP Address: {Fore.RESET}")
    print()
    try:
        response = requests.get(f"https://ipinfo.io/{ip_address}/json")
        data = response.json()
        
        for key, value in data.items():
            print(f"{Fore.RED}[+] {Fore.GREEN}{key.capitalize():<12}: {Fore.RED}{value}")
            
    except Exception as e:
        print(f"{Fore.RED}[!] {Fore.YELLOW}Error Fetching IP Information: {e}")

if __name__ == "__main__":
    run()