import socket
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
import threading

class PortScannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Port Scanner")
        self.root.geometry("500x600")

        self.is_scanning = False 

        tk.Label(root, text="Target IP / Domain", font=('Arial', 10, 'bold')).pack(pady=5)
        self.target_entry = tk.Entry(root, width=40)
        self.target_entry.pack()

        tk.Label(root, text="Port Range (Start to End)").pack(pady=5)
        port_frame = tk.Frame(root)
        port_frame.pack()
        
        self.start_port_entry = tk.Entry(port_frame, width=10)
        self.start_port_entry.pack(side=tk.LEFT)
        
        tk.Label(port_frame, text="  to  ").pack(side=tk.LEFT)
        
        self.end_port_entry = tk.Entry(port_frame, width=10)
        self.end_port_entry.pack(side=tk.LEFT)

        self.status_label = tk.Label(root, text="Status: Waiting for Input", fg="gray")
        self.status_label.pack(pady=10)

        self.progress = ttk.Progressbar(root, orient=tk.HORIZONTAL, length=350, mode='determinate')
        self.progress.pack(pady=5)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=15)
        
        self.start_btn = tk.Button(btn_frame, text="Start Scan", command=self.run_scan_thread, 
                                   bg="#2ecc71", fg="white", width=12, font=('Arial', 10, 'bold'))
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        self.stop_btn = tk.Button(btn_frame, text="Stop Scan", command=self.stop_scan, 
                                  bg="#ffcccb", fg="black", width=12, state=tk.DISABLED, font=('Arial', 10))
        self.stop_btn.pack(side=tk.LEFT, padx=10)

        self.output = scrolledtext.ScrolledText(root, width=55, height=15)
        self.output.pack(pady=10, padx=10)

    def stop_scan(self):
        self.is_scanning = False
        self.status_label.config(text="Status: Stopping...", fg="orange")

    def scan_port(self, target, port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1.0)
            result = sock.connect_ex((target, port))
            sock.close()
            return "OPEN" if result == 0 else "CLOSED"
        except:
            return "ERROR"

    def start_scan(self):
        target = self.target_entry.get().strip()
        
        if not target:
            messagebox.showwarning("Input Error", "Please enter a Target IP or Domain")
            return

        try:
            start_p = int(self.start_port_entry.get())
            end_p = int(self.end_port_entry.get())
            if start_p > end_p:
                raise ValueError
            total_ports = end_p - start_p + 1
        except ValueError:
            messagebox.showerror("Input Error", "Enter valid port numbers (Start must be less than End)")
            return

        self.is_scanning = True
        self.output.delete(1.0, tk.END)
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_label.config(text=f"Scanning {target}...", fg="red")
        
        self.progress['maximum'] = total_ports
        self.progress['value'] = 0

        open("scan_results.txt", "w").close()

        for i, port in enumerate(range(start_p, end_p + 1)):
            if not self.is_scanning:
                self.output.insert(tk.END, "\n[!] Scan stopped by user.\n")
                break
            
            status = self.scan_port(target, port)

            if status == "OPEN":
                message = f"[+] Port {port}: {status}\n"
                self.output.insert(tk.END, message, "open")
                self.output.tag_config("open", foreground="green")
            else:
                message = f"[-] Port {port}: {status}\n"
                self.output.insert(tk.END, message)

            with open("scan_results.txt", "a") as file:
                file.write(message)
            
            self.progress['value'] = i + 1
            self.output.update_idletasks()

        self.is_scanning = False
        self.status_label.config(text="Status: Idle", fg="gray")
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

    def run_scan_thread(self):
        scan_thread = threading.Thread(target=self.start_scan, daemon=True)
        scan_thread.start()

if __name__ == "__main__":
    root = tk.Tk()
    app = PortScannerGUI(root)
    root.mainloop()
