Network Scanner

A multi-threaded network discovery and security analysis tool built with Python. This application maps local networks, identifies active devices, resolves hostnames, and performs passive OS detection and port scanning.

Features:
    1. Active Device Discovery: Uses ARP (Address Resolution Protocol) broadcasting to identify all active devices on a subnet.
    2.Modern GUI: A responsive, dark-themed interface built with Tkinter and TTK styling.
    3. Multi-Threaded Architecture: Scans run in background threads, ensuring the UI never freezes or becomes unresponsive.
    4. OS Detection: Analyzes TTL (Time-To-Live) values from ICMP packets to estimate the target Operating System (Windows vs. Unix/Linux).
    5. Port Scanning: Checks for common open ports (FTP, SSH, HTTP, HTTPS, SMB, RDP) to identify running services.
    6. Real-Time Feedback: Includes a live progress bar and elapsed time counter.
    7. Formatted Reporting: Results are displayed in a clean, center-aligned data table.


Prerequisites:
To run this project, you need Python 3.x and the Scapy library.
    1. Install Python Dependencies
        "pip install scapy"
    Note: The GUI uses tkinter, which is included with standard Python installations on Windows and macOS. If you are on Linux, you may need to install python3-tk.📦 
    
Installation & Usage 
    
    Step 1: Clone the Repositorygit clone [https://github.com/yashdhoble/InLighnX_NetworkScanner.git]
        "cd network-scanner"
    
    Step 2: Run the Application 
    Important: This tool requires raw socket access to send ARP and ICMP packets. 
            You must run the script with Administrator (Root) privileges.
    
    On macOS / Linux:
        "sudo python3 network_scanner.py"
    
    On Windows:Run your Command Prompt or PowerShell as Administrator, then:
        "python network_scanner.py

How It WorksInput: 
    The user enters a target network range in CIDR format (e.g., 192.168.1.0/24).
    ARP Request: The scanner broadcasts "Who has this IP?" packets to the network.
    Response: Active devices reply with their MAC address.
    Analysis:
        Hostname: Performs a Reverse DNS lookup.
        OS Guess: Sends a ping and checks the TTL (64 = Linux/Mac, 128 = Windows).
        Ports: Attempts TCP connections to ports 21, 22, 80, 443, 445, 3389.
        Visualization: Data is populated into the GUI table in real-time.
        
🔧 TroubleshootingIssue: 
    "Permission Denied" or "Operation not permitted"Solution: 
        You are not running as root. 
            Use sudo python3 ... to execute the script.
    
    Issue: "0 Devices Found" on Public Wi-Fi
        Cause: Many public networks (cafes, airports) use AP Isolation, which blocks devices from seeing each other.
        Test: Try scanning your specific Router/Gateway IP (e.g., 192.168.1.1/32). If the router appears, the tool is working correctly.
    
    Issue: Interface Errors on macOS
        Solution: The code is optimized for macOS and forces the en0 (Wi-Fi) interface. If you are using Ethernet, you may need to change iface="en0" to iface="en1" in the get_mac function. 
        
Disclaimer!:
    This tool is developed for educational purposes and network administration only.
    Do not use this tool on networks you do not own or do not have explicit permission to scan.
    The developer is not responsible for any misuse of this software.
    
👤 Author: Yash Dhoble Intern at InlighnX Tech Project: Python Network Scanner