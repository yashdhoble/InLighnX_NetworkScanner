import scapy.all as scapy
import socket
import threading
import ipaddress
import tkinter as tk
from tkinter import ttk, messagebox
import time
import datetime

# --- CONFIGURATION ---
COMMON_PORTS = {
    21: "FTP", 22: "SSH", 80: "HTTP", 443: "HTTPS", 445: "SMB", 3389: "RDP"
}

# --- COLORS & FONTS ---
BG_COLOR = "#2b2b2b"       # Dark Charcoal
FG_COLOR = "#ffffff"       # White text
ACCENT_COLOR = "#00adb5"   # Cyan/Teal accent
SECONDARY_BG = "#393e46"   # Lighter gray for inputs
FONT_MAIN = ("Helvetica", 12)
FONT_HEADER = ("Helvetica", 11, "bold")

class ModernScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Netwrok Scanner @yashdhoble")
        self.root.geometry("1100x750")
        self.root.configure(bg=BG_COLOR)
        
        self.is_scanning = False
        self.start_time = 0
        
        self.setup_styles()

        # --- HEADER SECTION ---
        header_frame = tk.Frame(self.root, bg=BG_COLOR, pady=20)
        header_frame.pack(fill="x")
        
        title_label = tk.Label(header_frame, text="NETWORK SCANNER", font=("Helvetica", 24, "bold"), bg=BG_COLOR, fg=ACCENT_COLOR)
        title_label.pack()

        # --- INPUT SECTION ---
        input_frame = tk.Frame(self.root, bg=BG_COLOR, pady=10)
        input_frame.pack()
        
        tk.Label(input_frame, text="Target Network (CIDR):", font=FONT_MAIN, bg=BG_COLOR, fg=FG_COLOR).pack(side="left", padx=10)
        
        self.cidr_entry = tk.Entry(input_frame, font=("Consolas", 12), width=20, bg=SECONDARY_BG, fg="white", insertbackground="white", relief="flat")
        self.cidr_entry.pack(side="left", padx=10, ipady=5)
        self.cidr_entry.insert(0, "192.168.1.0/24") 
        
        self.scan_btn = tk.Button(input_frame, text="START SCAN", command=self.start_scan_thread, 
                                  bg=ACCENT_COLOR, fg="white", font=("Helvetica", 11, "bold"), 
                                  relief="flat", padx=20, pady=5, activebackground="#007a7a")
        self.scan_btn.pack(side="left", padx=20)

        # --- TIMER & PROGRESS SECTION ---
        progress_frame = tk.Frame(self.root, bg=BG_COLOR, pady=5)
        progress_frame.pack(fill="x", padx=20)

        self.timer_label = tk.Label(progress_frame, text="Time Elapsed: 00:00", font=("Consolas", 11), bg=BG_COLOR, fg=ACCENT_COLOR)
        self.timer_label.pack(anchor="e")

        self.progress = ttk.Progressbar(progress_frame, orient="horizontal", length=100, mode="determinate", style="Custom.Horizontal.TProgressbar")
        self.progress.pack(fill="x", pady=5)

        # --- RESULTS TABLE ---
        table_frame = tk.Frame(self.root, bg=BG_COLOR, padx=20, pady=10)
        table_frame.pack(fill="both", expand=True)

        columns = ("IP", "MAC", "Hostname", "OS Guess", "Open Ports")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Custom.Treeview")
        
        # Define Headings
        self.tree.heading("IP", text="IP Address")
        self.tree.heading("MAC", text="MAC Address")
        self.tree.heading("Hostname", text="Hostname")
        self.tree.heading("OS Guess", text="OS (TTL)")
        self.tree.heading("Open Ports", text="Open Ports")
        
        # Define Columns (Fixed Alignment)
        # anchor="center" keeps short data clean. anchor="w" (West) keeps long text readable.
        self.tree.column("IP", width=130, anchor="center")
        self.tree.column("MAC", width=160, anchor="center")
        self.tree.column("Hostname", width=220, anchor="w")   # Left align names
        self.tree.column("OS Guess", width=140, anchor="center")
        self.tree.column("Open Ports", width=250, anchor="w") # Left align ports

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- STATUS BAR ---
        self.status_bar = tk.Label(self.root, text="Ready", bd=1, relief="sunken", anchor="w", bg=SECONDARY_BG, fg="white", font=("Helvetica", 10))
        self.status_bar.pack(side="bottom", fill="x")

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Table Styles
        style.configure("Custom.Treeview", 
                        background=SECONDARY_BG, foreground="white", fieldbackground=BG_COLOR, 
                        borderwidth=0, rowheight=30, font=("Consolas", 10))
        
        style.configure("Custom.Treeview.Heading", 
                        background="#222831", foreground="white", relief="flat", font=FONT_HEADER)
        
        style.map("Custom.Treeview", background=[('selected', ACCENT_COLOR)], foreground=[('selected', 'white')])
        
        # Progress Bar Style
        style.configure("Custom.Horizontal.TProgressbar", troughcolor=SECONDARY_BG, background=ACCENT_COLOR, thickness=10)

    def update_timer(self):
        if self.is_scanning:
            elapsed = int(time.time() - self.start_time)
            # Format as MM:SS
            formatted_time = str(datetime.timedelta(seconds=elapsed))
            self.timer_label.config(text=f"Time Elapsed: {formatted_time}")
            self.root.after(1000, self.update_timer) # Run again after 1 second

    def start_scan_thread(self):
        cidr = self.cidr_entry.get()
        
        # Reset UI
        self.scan_btn.config(state="disabled", bg="#555")
        self.status_bar.config(text=f"Scanning Network: {cidr}...", fg=ACCENT_COLOR)
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        self.is_scanning = True
        self.start_time = time.time()
        self.update_timer() # Start timer loop
        
        threading.Thread(target=self.run_scan, args=(cidr,), daemon=True).start()

    def run_scan(self, cidr):
        try:
            network = ipaddress.ip_network(cidr, strict=False)
            hosts = list(network.hosts()) # Get all IPs first to count them
            total_hosts = len(hosts)
            
            # Configure Progress Bar
            self.progress['maximum'] = total_hosts
            self.progress['value'] = 0

            count = 0
            for i, ip in enumerate(hosts):
                ip_str = str(ip)
                
                # Update Progress Bar
                self.progress['value'] = i + 1
                
                # SCAPY SCAN (Using en0 for Mac)
                mac = self.get_mac(ip_str)
                
                if mac:
                    count += 1
                    hostname = self.get_hostname(ip_str)
                    os_guess = self.detect_os(ip_str)
                    ports = self.scan_ports(ip_str)
                    self.root.after(0, self.add_row, ip_str, mac, hostname, os_guess, ports)

            # Finish
            msg = f"Scan Complete. Found {count} devices."
            self.root.after(0, lambda: self.finish_scan(msg))
            
        except ValueError:
            self.root.after(0, lambda: messagebox.showerror("Error", "Invalid CIDR Format"))
            self.root.after(0, lambda: self.finish_scan("Error"))
        except Exception as e:
            print(f"Error: {e}")
            self.root.after(0, lambda: self.finish_scan("Error"))

    def finish_scan(self, message):
        self.is_scanning = False
        self.status_bar.config(text=message, fg="#4CAF50")
        self.scan_btn.config(state="normal", bg=ACCENT_COLOR)
        self.progress['value'] = 0 # Reset progress bar

    def add_row(self, ip, mac, hostname, os, ports):
        self.tree.insert("", "end", values=(ip, mac, hostname, os, ports))

    # --- NETWORK LOGIC ---
    def get_mac(self, ip):
        try:
            # Force interface en0 for Mac, small delay for reliability
            ans = scapy.srp(scapy.Ether(dst="ff:ff:ff:ff:ff:ff")/scapy.ARP(pdst=ip), 
                            timeout=1, verbose=False, iface="en0", inter=0.05)[0]
            return ans[0][1].hwsrc if ans else None
        except: return None

    def get_hostname(self, ip):
        try: return socket.gethostbyaddr(ip)[0]
        except: return "Unknown"

    def detect_os(self, ip):
        try:
            resp = scapy.sr1(scapy.IP(dst=ip)/scapy.ICMP(), timeout=1, verbose=False)
            if resp:
                if resp.ttl <= 64: return "Linux/Mac/iOS"
                elif resp.ttl <= 128: return "Windows"
            return "Unknown"
        except: return "N/A"

    def scan_ports(self, ip):
        open_ports = []
        for port, name in COMMON_PORTS.items():
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.2)
            if s.connect_ex((ip, port)) == 0: open_ports.append(str(port))
            s.close()
        return ", ".join(open_ports) if open_ports else ""

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernScannerApp(root)
    root.mainloop()