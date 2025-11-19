"""
Simple GUI for OS Scheduler
Clean desktop application using Tkinter
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from process_class import Process
from scheduler_class import scheduler
import sys
from io import StringIO


class OSSchedulerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("OS Scheduler - CPU Scheduling Simulator")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        # Scheduler instance
        self.scheduler = None
        self.processes = []
        
        # Improved color scheme
        self.bg_color = "#ffffff"  # White background
        self.header_color = "#1a365d"  # Deep blue
        self.frame_bg = "#f7fafc"  # Light gray-blue
        self.label_color = "#2d3748"  # Dark gray for text
        
        self.root.configure(bg=self.bg_color)
        
        # Configure style for better visibility
        self.setup_styles()
        
        # Build GUI
        self.create_header()
        self.create_input_section()
        self.create_process_list()
        self.create_results_section()
        self.create_control_buttons()
        
    def setup_styles(self):
        """Configure ttk styles for better appearance"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure Treeview
        style.configure("Treeview",
                       background="white",
                       foreground="black",
                       fieldbackground="white",
                       font=('Arial', 10))
        style.configure("Treeview.Heading",
                       background="#e2e8f0",
                       foreground="black",
                       font=('Arial', 10, 'bold'))
        
        # Configure Combobox
        style.configure("TCombobox",
                       fieldbackground="white",
                       background="white",
                       foreground="black")
        
    def create_header(self):
        """Create header section"""
        header_frame = tk.Frame(self.root, bg=self.header_color, height=60)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        
        title = tk.Label(
            header_frame,
            text="CPU SCHEDULING SIMULATOR",
            font=("Arial", 18, "bold"),
            bg=self.header_color,
            fg="white"
        )
        title.pack(pady=15)
    
    def create_input_section(self):
        """Create input section for adding processes"""
        input_frame = tk.LabelFrame(
            self.root,
            text="Add Process",
            font=("Arial", 11, "bold"),
            bg=self.frame_bg,
            fg=self.label_color,
            padx=10,
            pady=10
        )
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Create input fields in grid
        fields = [
            ("PID:", "pid"),
            ("Name:", "name"),
            ("Burst Time:", "burst"),
            ("Arrival Time:", "arrival"),
            ("Priority:", "priority")
        ]
        
        self.entries = {}
        
        for i, (label_text, key) in enumerate(fields):
            label = tk.Label(
                input_frame, 
                text=label_text, 
                bg=self.frame_bg,
                fg=self.label_color,
                font=("Arial", 10, "bold")
            )
            label.grid(row=0, column=i*2, padx=5, sticky=tk.W)
            
            entry = tk.Entry(
                input_frame, 
                width=10, 
                font=("Arial", 10),
                bg="white",
                fg="black",
                relief=tk.SOLID,
                borderwidth=1
            )
            entry.grid(row=0, column=i*2+1, padx=5)
            self.entries[key] = entry
        
        # Add Process button
        add_btn = tk.Button(
            input_frame,
            text="Add Process",
            command=self.add_process,
            bg="#10b981",
            fg="white",
            font=("Arial", 10, "bold"),
            cursor="hand2",
            relief=tk.RAISED,
            borderwidth=2
        )
        add_btn.grid(row=0, column=len(fields)*2, padx=10)
        
        # Algorithm selection frame
        algo_frame = tk.Frame(input_frame, bg=self.frame_bg)
        algo_frame.grid(row=1, column=0, columnspan=len(fields)*2+1, pady=10)
        
        tk.Label(
            algo_frame, 
            text="Algorithm:", 
            bg=self.frame_bg,
            fg=self.label_color,
            font=("Arial", 10, "bold")
        ).pack(side=tk.LEFT, padx=5)
        
        self.algorithm_var = tk.StringVar(value="FCFS")
        algorithms = ["FCFS", "SJF", "Priority", "RoundRobin"]
        
        algo_menu = ttk.Combobox(
            algo_frame,
            textvariable=self.algorithm_var,
            values=algorithms,
            state="readonly",
            width=15,
            font=("Arial", 10)
        )
        algo_menu.pack(side=tk.LEFT, padx=5)
        
        # Time Quantum for Round Robin
        tk.Label(
            algo_frame, 
            text="Time Quantum:", 
            bg=self.frame_bg,
            fg=self.label_color,
            font=("Arial", 10, "bold")
        ).pack(side=tk.LEFT, padx=15)
        
        self.quantum_entry = tk.Entry(
            algo_frame, 
            width=8, 
            font=("Arial", 10),
            bg="white",
            fg="black",
            relief=tk.SOLID,
            borderwidth=1
        )
        self.quantum_entry.insert(0, "4")
        self.quantum_entry.pack(side=tk.LEFT)
        
        tk.Label(
            algo_frame, 
            text="(for RR only)", 
            bg=self.frame_bg,
            fg="#64748b",
            font=("Arial", 8, "italic")
        ).pack(side=tk.LEFT, padx=5)
    
    def create_process_list(self):
        """Create process list display"""
        list_frame = tk.LabelFrame(
            self.root,
            text="Process List",
            font=("Arial", 11, "bold"),
            bg=self.frame_bg,
            fg=self.label_color,
            padx=10,
            pady=10
        )
        list_frame.pack(fill=tk.BOTH, padx=10, pady=5, expand=False)
        
        # Create Treeview
        columns = ("PID", "Name", "Burst", "Arrival", "Priority", "State")
        self.process_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=6)
        
        # Define headings
        for col in columns:
            self.process_tree.heading(col, text=col)
            self.process_tree.column(col, width=100, anchor=tk.CENTER)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=scrollbar.set)
        
        self.process_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_results_section(self):
        """Create results display section"""
        results_frame = tk.LabelFrame(
            self.root,
            text="Results",
            font=("Arial", 11, "bold"),
            bg=self.frame_bg,
            fg=self.label_color,
            padx=10,
            pady=10
        )
        results_frame.pack(fill=tk.BOTH, padx=10, pady=5, expand=True)
        
        # Text area for results
        self.results_text = scrolledtext.ScrolledText(
            results_frame,
            height=15,
            font=("Courier", 10),
            bg="white",
            fg="black",
            wrap=tk.WORD,
            relief=tk.SOLID,
            borderwidth=1
        )
        self.results_text.pack(fill=tk.BOTH, expand=True)
    
    def create_control_buttons(self):
        """Create control buttons"""
        button_frame = tk.Frame(self.root, bg=self.bg_color, pady=10)
        button_frame.pack(fill=tk.X, padx=10)
        
        buttons = [
            ("Run Scheduler", self.run_scheduler, "#3b82f6"),
            ("Compare All", self.compare_algorithms, "#8b5cf6"),
            ("Load Example", self.load_example, "#f59e0b"),
            ("Clear All", self.clear_all, "#ef4444")
        ]
        
        for text, command, color in buttons:
            btn = tk.Button(
                button_frame,
                text=text,
                command=command,
                bg=color,
                fg="black",
                font=("Arial", 11, "bold"),
                width=15,
                cursor="hand2",
                relief=tk.RAISED,
                bd=2,
                activebackground=self._darken_color(color),
                activeforeground="black"
            )
            btn.pack(side=tk.LEFT, padx=10, expand=True)
    
    def _darken_color(self, hex_color):
        """Darken a hex color for hover effect"""
        # Simple darkening by reducing RGB values
        rgb = tuple(int(hex_color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        darker = tuple(int(c * 0.8) for c in rgb)
        return f"#{darker[0]:02x}{darker[1]:02x}{darker[2]:02x}"
    
    def add_process(self):
        """Add process to list"""
        try:
            pid = int(self.entries['pid'].get())
            name = self.entries['name'].get()
            burst = int(self.entries['burst'].get())
            arrival = int(self.entries['arrival'].get())
            priority = int(self.entries['priority'].get())
            
            # Validate
            if not name:
                raise ValueError("Name cannot be empty")
            
            # Create process
            process = Process(pid, name, burst, arrival, priority)
            self.processes.append(process)
            
            # Add to tree
            self.process_tree.insert(
                "",
                tk.END,
                values=(pid, name, burst, arrival, priority, process.state.name)
            )
            
            # Clear entries
            for entry in self.entries.values():
                entry.delete(0, tk.END)
            
            # Auto-increment PID
            self.entries['pid'].insert(0, str(pid + 1))
            
            self.log_message(f"✓ Added Process {pid}: {name}")
            
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid input: {e}")
    
    def run_scheduler(self):
        """Run the selected scheduling algorithm"""
        if not self.processes:
            messagebox.showwarning("No Processes", "Please add processes first!")
            return
        
        algo = self.algorithm_var.get()
        
        # Create scheduler
        self.scheduler = scheduler(algo)
        
        # Add processes (create fresh copies)
        for p in self.processes:
            new_process = Process(p.P_id, p.Name, p.b_time, p.arrival_time, p.priority)
            self.scheduler.add_process(new_process)
        
        # Capture output
        self.results_text.delete(1.0, tk.END)
        
        # Redirect stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()
        
        try:
            # Run algorithm
            if algo == "FCFS":
                self.scheduler.fcfs_schedule()
            elif algo == "SJF":
                self.scheduler.sjf_schedule()
            elif algo == "Priority":
                self.scheduler.priority_schedule()
            elif algo == "RoundRobin":
                quantum = int(self.quantum_entry.get())
                self.scheduler.rr_schedule(time_quantum=quantum)
            
            # Display Gantt chart
            self.scheduler.display_gantt_chart()
            
            # Get output
            output = sys.stdout.getvalue()
            
            # Restore stdout
            sys.stdout = old_stdout
            
            # Display output
            self.results_text.insert(tk.END, output)
            
            # Display metrics
            self.display_metrics()
            
            # Update process states
            self.update_process_states()
            
        except Exception as e:
            sys.stdout = old_stdout
            messagebox.showerror("Execution Error", f"Error running scheduler: {e}")
    
    def display_metrics(self):
        """Display performance metrics"""
        if not self.scheduler:
            return
        
        metrics_text = f"\n\n{'='*80}\n"
        metrics_text += "PERFORMANCE METRICS\n"
        metrics_text += f"{'='*80}\n"
        metrics_text += f"Average Waiting Time:      {self.scheduler.avg_waiting_time:.2f} ms\n"
        metrics_text += f"Average Turnaround Time:   {self.scheduler.avg_turnaround_time:.2f} ms\n"
        metrics_text += f"Average Response Time:     {self.scheduler.avg_response_time:.2f} ms\n"
        metrics_text += f"CPU Utilization:           {self.scheduler.cpu_utilization:.2f} %\n"
        metrics_text += f"Throughput:                {self.scheduler.throughput:.4f} processes/ms\n"
        
        if hasattr(self.scheduler, 'total_context_switches'):
            metrics_text += f"Total Context Switches:    {self.scheduler.total_context_switches}\n"
        
        metrics_text += f"{'='*80}\n"
        
        self.results_text.insert(tk.END, metrics_text)
    
    def update_process_states(self):
        """Update process states in the tree"""
        if not self.scheduler:
            return
        
        # Clear tree
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        # Re-populate with updated states
        for process in self.scheduler.processes:
            self.process_tree.insert(
                "",
                tk.END,
                values=(
                    process.P_id,
                    process.Name,
                    process.b_time,
                    process.arrival_time,
                    process.priority,
                    process.state.name
                )
            )
    
    def compare_algorithms(self):
        """Compare all 4 algorithms"""
        if not self.processes:
            messagebox.showwarning("No Processes", "Please add processes first!")
            return
        
        self.results_text.delete(1.0, tk.END)
        
        algorithms = [
            ("FCFS", "fcfs_schedule"),
            ("SJF", "sjf_schedule"),
            ("Priority", "priority_schedule"),
            ("RoundRobin", "rr_schedule")
        ]
        
        results = []
        
        # Redirect stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()
        
        for algo_name, method_name in algorithms:
            try:
                # Create scheduler
                sched = scheduler(algo_name)
                
                # Add processes
                for p in self.processes:
                    new_process = Process(p.P_id, p.Name, p.b_time, p.arrival_time, p.priority)
                    sched.add_process(new_process)
                
                # Run algorithm
                if method_name == "rr_schedule":
                    quantum = int(self.quantum_entry.get())
                    sched.rr_schedule(time_quantum=quantum)
                else:
                    getattr(sched, method_name)()
                
                results.append((algo_name, sched))
                
            except Exception as e:
                print(f"Error in {algo_name}: {e}")
        
        # Restore stdout
        sys.stdout = old_stdout
        
        # Display comparison
        comparison_text = f"\n{'='*80}\n"
        comparison_text += "ALGORITHM COMPARISON\n"
        comparison_text += f"{'='*80}\n\n"
        comparison_text += f"{'Algorithm':<15} {'Avg Wait':<12} {'Avg Turn':<12} {'CPU Util':<12} {'Switches':<10}\n"
        comparison_text += f"{'-'*80}\n"
        
        for algo_name, sched in results:
            switches = getattr(sched, 'total_context_switches', 0)
            comparison_text += f"{algo_name:<15} {sched.avg_waiting_time:<12.2f} {sched.avg_turnaround_time:<12.2f} "
            comparison_text += f"{sched.cpu_utilization:<12.2f} {switches:<10}\n"
        
        comparison_text += f"{'-'*80}\n"
        
        # Find best algorithm
        best_wait = min(results, key=lambda x: x[1].avg_waiting_time)
        comparison_text += f"\n✓ Best for Average Waiting Time: {best_wait[0]}\n"
        
        comparison_text += f"{'='*80}\n"
        
        self.results_text.insert(tk.END, comparison_text)
    
    def load_example(self):
        """Load example processes"""
        # Clear existing
        self.processes.clear()
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        # Example processes
        examples = [
            (1, "Browser", 24, 0, 3),
            (2, "Editor", 3, 0, 5),
            (3, "Music", 3, 0, 1),
            (4, "FileManager", 12, 2, 4)
        ]
        
        for pid, name, burst, arrival, priority in examples:
            process = Process(pid, name, burst, arrival, priority)
            self.processes.append(process)
            
            self.process_tree.insert(
                "",
                tk.END,
                values=(pid, name, burst, arrival, priority, process.state.name)
            )
        
        self.log_message("✓ Loaded example processes")
        
        # Set next PID
        self.entries['pid'].delete(0, tk.END)
        self.entries['pid'].insert(0, "5")
    
    def clear_all(self):
        """Clear all processes and results"""
        self.processes.clear()
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        self.results_text.delete(1.0, tk.END)
        self.scheduler = None
        
        # Reset entries
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        
        self.entries['pid'].insert(0, "1")
        
        self.log_message("✓ Cleared all data")
    
    def log_message(self, message):
        """Log a message to results"""
        self.results_text.insert(tk.END, f"{message}\n")
        self.results_text.see(tk.END)


def main():
    """Main function to run the GUI"""
    root = tk.Tk()
    app = OSSchedulerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()