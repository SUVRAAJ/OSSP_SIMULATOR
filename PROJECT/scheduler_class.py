from process_class import process_state,Process


def get_burst_time(p):
    return p.b_time


class scheduler: 
    def __init__(self, algorithm='SJF'):
        self.algorithm = algorithm
        
        #MEMBERS FOR MAINTAING PROCESS COMPLETED AND PENDING
        self.processes = []              # All processes
        self.completed = []    # Finished processes
        
        #
        self.current_time = 0
    
        self.gantt_chart = []  
        
        #various time metrics calculated after algorithm runs 
        self.total_waiting_time = 0
        self.total_turnaround_time = 0
        self.total_response_time = 0
        self.avg_waiting_time = 0       #all avg values here are float quantities
        self.avg_turnaround_time = 0
        self.avg_response_time = 0
        self.cpu_utilization = 0 
        self.throughput = 0

          ##### Round Robin specific attributes #####
        self.time_quantum = 4  # Default time quantum (ms)
        self.context_switch_overhead = 0  # Context switch overhead (ms)
        self.total_context_switches = 0  # Track number of context switches
        
        print(f"Scheduler initialized with {self.algorithm} algorithm")
    
    def __str__(self): #used a string representation in this scheduler
        return (f"Scheduler(Algorithm={self.algorithm}, "
                f"Processes={len(self.processes)}, "
                f"Completed={len(self.completed)})")
    
    #### adding helper methods to support various operations#####
    
    #to reset the scheduler completely including the completed and ongoing process lists

    def reset(self):
        
        print("\nResetting scheduler...")
        
        self.current_time = 0 #bringing clock back to 0
        
        self.gantt_chart = []
        self.completed = [] #resetting the completed part
        
        # Reset all processes
        for process in self.processes:
            process.reset()
        
        # Reset metrics
        self.total_waiting_time = 0
        self.total_turnaround_time = 0
        self.total_response_time = 0
        self.avg_waiting_time = 0
        self.avg_turnaround_time = 0
        self.avg_response_time = 0
        self.cpu_utilization = 0
        self.throughput = 0
        
        print("Scheduler reset complete")
    
    def total_count(self): #get total processes
        return len(self.processes)
    
    def completed_count(self): #get number of completed processes
        return len(self.completed)
    
    def pending_count(self): #get number of pending processes
        return len(self.processes) - len(self.completed)
    

    ######prcoess management methods##########
    
    def add_process(self, process):
        
        # CHECK KRO KI PROCESS OBJECT HAI BHI YA NAHI
        if not isinstance(process, Process):
            print(f"Error: {process} is not a Process object")
            return False
        
        # Check wether the process id is unique
        if any(p.P_id == process.P_id for p in self.processes):
            print(f"Error: Process with P_id {process.P_id} already exists")
            return False
        
        # if yes then add to process list
        self.processes.append(process)
        
        print(f" Added Process {process.P_id}: {process.Name} "
              f"(Burst={process.b_time}ms, Arrival={process.arrival_time}ms)")
        
        return True
    

    ##for adding multiple processes through a process list##
    def add_processes(self, process_list):
        count = 0

        ##iterating over process list and cecking validity of weach oprocess using add function
        for process in process_list:
            if self.add_process(process):
                count += 1
        
        print("-" * 60)
        print(f"Successfully added {count}/{len(process_list)} processes\n")
        
        return count ##ADDING MULTIPLE PROCESSES BY CHEKCING FOR ADDING ONE


  ##for getting arrived processes  
    def get_arrived(self, current_time):
        ##making a new list using list comprehension to form and find arrived processes
        arrived = [
            p for p in self.processes 
            if p.arrival_time <= current_time 
            and p not in self.completed
        ]
        
        return arrived
    

    
    def get_next_process_sjf(self, current_time):
        # Get all arrived processes
        arrived = self.get_arrived(current_time)
        
        # If no processes have arrived, return None
        if not arrived:
            return None

        shortest = min(arrived, key=get_burst_time)  #picking the minimum and criteria is burst time
        return shortest
    

    ##validates whether processes are penind or not
    def has_pending_processes(self):
        return len(self.completed) < len(self.processes)
    
    ## display processes and every related attribute
    def display_process_list(self):
        if not self.processes:
            print("\n No processes in scheduler")
            return
        
        print("PROCESS LIST")
        print("-"*80)
        print(f"{'P_id':<6} {'Name':<15} {'Arrival':<10} {'Burst':<10} "
              f"{'Priority':<10} {'State':<12}")
        print("-"*80)
        
        for p in self.processes:
            print(f"{p.P_id:<6} {p.Name:<15} {p.arrival_time:<10} "
                  f"{p.b_time:<10} {p.priority:<10} {p.state.name:<12}")
        
        print("-"*80)
        print(f"Total Processes: {len(self.processes)}")
        print("="*80)


    ##QUEUE KE CURRENT UPDATES KE LIYE HAI YE
    def display_queue_status(self):
        print(f"\n{'─'*70}")
        print(f"SCHEDULER STATUS at Time {self.current_time}ms")
        print(f"{'─'*70}")
        print(f"Total Processes: {self.total_count()}")
        print(f"Completed: {self.completed_count()}")
        print(f"Pending: {self.pending_count()}")
        
        # Get processes that have arrived
        arrived = self.get_arrived(self.current_time)
        
        if arrived:
            print(f"\nReady Queue ({len(arrived)} processes):")
            print(f"{'P_id':<6} {'Name':<15} {'Burst':<10} {'Arrival':<10}")
            print("-"*50)
            
            # Sort by burst time for SJF display
            arrived_sorted = sorted(arrived, key=lambda p: p.b_time)
            
            for p in arrived_sorted:
                marker = "→" if p == arrived_sorted[0] else " "
                print(f"{marker} {p.P_id:<6} {p.Name:<15} {p.b_time:<10} {p.arrival_time:<10}")
            
            # Show which will be selected next
            next_proc = self.get_next_process_sjf(self.current_time)
            if next_proc:
                print(f"\n→ Next to execute (SJF): {next_proc.Name} (Burst: {next_proc.b_time}ms)")
        else:
            print("\nReady Queue: Empty (no processes have arrived yet)")
        
        print(f"{'─'*70}")

    def calculate_metrics(self):
       
        if not self.completed:
            print("No completed processes to calculate metrics")
            return
        
        n = len(self.completed)
        
        # Calculate totals
        self.total_waiting_time = sum(p.waiting_time for p in self.completed)
        self.total_turnaround_time = sum(p.turnaround_time for p in self.completed)
        self.total_response_time = sum(
            (p.start_time - p.arrival_time) for p in self.completed
        )
        
        # Calculate averages
        self.avg_waiting_time = self.total_waiting_time / n
        self.avg_turnaround_time = self.total_turnaround_time / n
        self.avg_response_time = self.total_response_time / n
        
        # CPU Utilization = (Total burst time / Total time) * 100
        total_burst = sum(p.b_time for p in self.completed)
        total_time = self.current_time
        self.cpu_utilization = (total_burst / total_time * 100) if total_time > 0 else 0
        
        # Throughput = Processes completed / Total time
        self.throughput = n / total_time if total_time > 0 else 0

## to change pre defined default time quantum just in case the user wants us to
    def set_time_quantum(self, quantum):
        self.time_quantum = quantum
        print(f"✓ Time quantum set to {quantum}ms")


  ##in case there is a context switch overhead that is taken care of as well  
    def set_context_switch_overhead(self, overhead):
        self.context_switch_overhead = overhead
        print(f"✓ Context switch overhead set to {overhead}ms")

##to append new processes with ready states
    def get_ready_queue_rr(self, current_time, current_ready_queue):
       
        newly_arrived = []
        
        for process in self.processes:
            # Check if process has arrived and is not already handled
            if (process.arrival_time <= current_time and 
                process not in self.completed and
                process not in current_ready_queue):
                
                newly_arrived.append(process)
        
        return newly_arrived

#this is FIRST COME FIRST SERVE ALGORITHM    
    def fcfs_schedule(self): 
        print("\n" + "="*80)
        print(" "*25 + "FCFS SCHEDULING STARTED")
        print("="*80)
        print(f"Algorithm: First Come First Serve (Non-Preemptive)")
        print(f"Total Processes: {len(self.processes)}")
        print("="*80)
        
        # Initialize
        self.current_time = 0
        self.completed = []
        self.gantt_chart = []
        
        # Sort by arrival time 
        self.processes.sort(key=lambda p: p.arrival_time)
        
        print("\nExecution Timeline:")
        print("-"*80)
        
        # Main scheduling loop - YAHA ARRIVAL TIME KE BASIS PE LOOP HPTA HAI
        for current_process in self.processes:
            
            # If process hasn't arrived yet, CPU is idle
            if self.current_time < current_process.arrival_time:
                print(f"\n⏸  Time {self.current_time}ms: CPU IDLE (waiting for next process)")
                print(f"   Next arrival: P{current_process.P_id} at {current_process.arrival_time}ms")
                self.current_time = current_process.arrival_time
            
            # Display selection
            print(f"\n Time {self.current_time}ms: Executing Process {current_process.P_id} ({current_process.Name})")
            print(f"   Burst Time: {current_process.b_time}ms")
            print(f"   Arrival Time: {current_process.arrival_time}ms")
            print(f"   Order: Arrived {list(self.processes).index(current_process) + 1} of {len(self.processes)}")
            
            # Change of state current waale ke comparison ke saath
            if current_process.state == process_state.NEW:
                current_process.change_state(process_state.READY)
            current_process.change_state(process_state.RUNNING)
            
            # Set start time (for response time calculation)
            if current_process.start_time is None:
                current_process.set_start(self.current_time)
                response_time = self.current_time - current_process.arrival_time
                print(f"   Response Time: {response_time}ms")
            
            # Record start time for Gantt chart
            start_time = self.current_time
            
            # Execute process completely (non-preemptive)
            print(f"\n   Executing {current_process.Name} for {current_process.b_time}ms...")
            execution_time = current_process.b_time
            current_process.execute(execution_time)
            
            # Update current time
            self.current_time += execution_time
            
            # Set completion time
            current_process.set_CT(self.current_time)
            
            # Calculate metrics for this process
            current_process.calculate_times(self.current_time)
            
            print(f"   Completed at time {self.current_time}ms")
            print(f"   Waiting Time: {current_process.waiting_time}ms")
            print(f"   Turnaround Time: {current_process.turnaround_time}ms")
            
            # Add to Gantt chart
            self.gantt_chart.append((current_process, start_time, self.current_time))
            
            # Mark as terminated
            current_process.mark_terminated()
            
            # Add to completed list
            self.completed.append(current_process)
            
            print(f"   Progress: {len(self.completed)}/{len(self.processes)} processes completed")
        
        print("\n" + "-"*80)
        
        # Calculate aggregate metrics
        self.calculate_metrics()
        
        print("\n" + "="*80)
        print(" "*25 + "FCFS SCHEDULING COMPLETE")
        print("="*80)
        print(f"Total Time: {self.current_time}ms")
        print(f"Processes Completed: {len(self.completed)}")
        print("="*80 + "\n")


##THIS IS SJF SCHEDULE ALGORITHM
    def sjf_schedule(self):
        
        print("\n" + "="*80)
        print(" "*25 + "SJF SCHEDULING STARTED")
        print("="*80)
        print(f"Algorithm: Shortest Job First (Non-Preemptive)")
        print(f"Total Processes: {len(self.processes)}")
        print("="*80)
        
        # Initialize
        self.current_time = 0
        self.completed = []
        self.gantt_chart = []
        
        # Sort processes by arrival time for reference
        self.processes.sort(key=lambda p: p.arrival_time)
        
        print("\nExecution Timeline:")
        print("-"*80)
        
        # Main scheduling loop
        while self.has_pending_processes():
            
            # Get all arrived processes
            arrived = self.get_arrived(self.current_time)
            
            # If no process has arrived yet, CPU is idle
            if not arrived:
                # Find next arrival time
                pending = [p for p in self.processes if p not in self.completed]
                next_arrival = min(p.arrival_time for p in pending)
                
                print(f"\n⏸  Time {self.current_time}ms: CPU IDLE (waiting for next process)")
                print(f"   Next arrival at {next_arrival}ms")
                
                # Jump to next arrival time
                self.current_time = next_arrival
                continue
            
            # Select process with shortest burst time (SJF)
            current_process = self.get_next_process_sjf(self.current_time)
            
            if current_process is None:
                break
            
            # Display selection
            print(f"\n⚙  Time {self.current_time}ms: Selected Process {current_process.P_id} "
                  f"({current_process.Name})")
            print(f"   Burst Time: {current_process.b_time}ms")
            print(f"   Arrival Time: {current_process.arrival_time}ms")
            
            # Show why this was selected (SJF criteria)
            if len(arrived) > 1:
                print(f"   Available processes: {[(p.Name, p.b_time) for p in arrived]}")
                print(f"   → Shortest burst time: {current_process.b_time}ms")
            
            # Change state to READY (if NEW)
            if current_process.state == process_state.NEW:
                current_process.change_state(process_state.READY)
            
            # Change state to RUNNING
            current_process.change_state(process_state.RUNNING)
            
            # Set start time (response time calculation)
            if current_process.start_time is None:
                current_process.set_start(self.current_time)
                response_time = self.current_time - current_process.arrival_time
                print(f"   Response Time: {response_time}ms (first execution)")
            
            # Record start time for Gantt chart
            start_time = self.current_time
            
            # Execute process completely (non-preemptive)
            print(f"\n   ▶ Executing {current_process.Name} for {current_process.b_time}ms...")
            execution_time = current_process.b_time
            current_process.execute(execution_time)
            
            # Update current time
            self.current_time += execution_time
            
            # Set completion time
            current_process.set_CT(self.current_time)
            
            # Calculate metrics for this process
            current_process.calculate_times(self.current_time)
            
            print(f"   ✓ Completed at time {self.current_time}ms")
            print(f"   Waiting Time: {current_process.waiting_time}ms")
            print(f"   Turnaround Time: {current_process.turnaround_time}ms")
            
            # Add to Gantt chart
            self.gantt_chart.append((current_process, start_time, self.current_time))
            
            # Mark as terminated
            current_process.mark_terminated()
            
            # Move to completed processes
            self.completed.append(current_process)
            
            print(f"   Progress: {len(self.completed)}/{len(self.processes)} processes completed")
        
        print("\n" + "-"*80)
        
        # Calculate aggregate metrics
        self.calculate_metrics()
        
        print("\n" + "="*80)
        print(" "*25 + "SJF SCHEDULING COMPLETE")
        print("="*80)
        print(f"Total Time: {self.current_time}ms")
        print(f"Processes Completed: {len(self.completed)}")
        print("="*80 + "\n")


### THIS IS PRIORITY BASED SCHEDULING ALGORITHM
    def priority_schedule(self):
        
        print("\n" + "="*80)
        print(" "*22 + "PRIORITY SCHEDULING STARTED")
        print("="*80)
        print(f"Algorithm: Priority Scheduling (Non-Preemptive)")
        print(f"Convention: Higher number = Higher priority")
        print(f"Total Processes: {len(self.processes)}")
        print("="*80)
        
        # Initialize
        self.current_time = 0
        self.completed = []
        self.gantt_chart = []
        
        # Sort by arrival time for reference
        self.processes.sort(key=lambda p: p.arrival_time)
        
        print("\nExecution Timeline:")
        print("-"*80)
        
        # Main scheduling loop
        while self.has_pending_processes():
            
            # Get all arrived processes that haven't completed
            arrived = self.get_arrived(self.current_time)
            
            # If no process has arrived yet, CPU is idle
            if not arrived:
                # Find next arrival time
                pending = [p for p in self.processes if p not in self.completed]
                next_arrival = min(p.arrival_time for p in pending)
                
                print(f"\n⏸  Time {self.current_time}ms: CPU IDLE (no processes arrived yet)")
                print(f"   Next arrival at {next_arrival}ms")
                
                # Jump to next arrival time
                self.current_time = next_arrival
                continue
            
            # Select process with HIGHEST priority (max priority value)
            # If tie, select the one that arrived first (FCFS as tiebreaker)
            current_process = max(arrived, key=lambda p: (p.priority, -p.arrival_time))
            
            # Display selection
            print(f"\n⚙  Time {self.current_time}ms: Selected Process {current_process.P_id} ({current_process.Name})")
            print(f"   Priority: {current_process.priority} (Highest)")
            print(f"   Burst Time: {current_process.b_time}ms")
            print(f"   Arrival Time: {current_process.arrival_time}ms")
            
            # Show why this was selected (Priority criteria)
            if len(arrived) > 1:
                print(f"   Available processes: {[(p.Name, 'Priority=' + str(p.priority)) for p in arrived]}")
                print(f"   → Selected: Highest priority = {current_process.priority}")
            
            # Change state to READY (if NEW)
            if current_process.state == process_state.NEW:
                current_process.change_state(process_state.READY)
            
            # Change state to RUNNING
            current_process.change_state(process_state.RUNNING)
            
            # Set start time (response time calculation)
            if current_process.start_time is None:
                current_process.set_start(self.current_time)
                response_time = self.current_time - current_process.arrival_time
                print(f"   Response Time: {response_time}ms (first execution)")
            
            # Record start time for Gantt chart
            start_time = self.current_time
            
            # Execute process completely (non-preemptive)
            print(f"\n   ▶ Executing {current_process.Name} for {current_process.b_time}ms...")
            execution_time = current_process.b_time
            current_process.execute(execution_time)
            
            # Update current time
            self.current_time += execution_time
            
            # Set completion time
            current_process.set_CT(self.current_time)
            
            # Calculate metrics for this process
            current_process.calculate_times(self.current_time)
            
            print(f"   ✓ Completed at time {self.current_time}ms")
            print(f"   Waiting Time: {current_process.waiting_time}ms")
            print(f"   Turnaround Time: {current_process.turnaround_time}ms")
            
            # Add to Gantt chart
            self.gantt_chart.append((current_process, start_time, self.current_time))
            
            # Mark as terminated
            current_process.mark_terminated()
            
            # Move to completed processes
            self.completed.append(current_process)
            
            print(f"   Progress: {len(self.completed)}/{len(self.processes)} processes completed")
        
        print("\n" + "-"*80)
        
        # Calculate aggregate metrics
        self.calculate_metrics()
        
        print("\n" + "="*80)
        print(" "*22 + "PRIORITY SCHEDULING COMPLETE")
        print("="*80)
        print(f"Total Time: {self.current_time}ms")
        print(f"Processes Completed: {len(self.completed)}")
        print("="*80 + "\n")

#### THIS IS ROUND ROBIN SCHEDULING ALGORITHM
    def rr_schedule(self, time_quantum=None, context_switch_overhead=None):
        
        # Use provided values or defaults
        if time_quantum is not None:
            self.time_quantum = time_quantum
        if context_switch_overhead is not None:
            self.context_switch_overhead = context_switch_overhead
        
        # Print header
        print("\n" + "="*80)
        print(" "*25 + "ROUND ROBIN SCHEDULING")
        print("="*80)
        print(f"Algorithm: Round Robin (Preemptive)")
        print(f"Time Quantum: {self.time_quantum}ms")
        print(f"Context Switch Overhead: {self.context_switch_overhead}ms")
        print(f"Total Processes: {len(self.processes)}")
        print("="*80)
        
        # Initialize
        self.current_time = 0
        self.completed = []
        self.gantt_chart = []
        self.total_context_switches = 0
        
        ready_queue = []  # FIFO queue for ready processes
        
        # Sort processes by arrival time for reference
        self.processes.sort(key=lambda p: p.arrival_time)
        
        print("\nExecution Timeline:")
        print("-"*80)
        
        # Main scheduling loop
        while self.has_pending_processes() or ready_queue:
            
            # ============ STEP 1: Add newly arrived processes to ready queue ============
            newly_arrived = self.get_ready_queue_rr(self.current_time, ready_queue)
            
            for process in newly_arrived:
                # Change state to READY if NEW
                if process.state == process_state.NEW:
                    process.change_state(process_state.READY)
                elif process.state == process_state.TERMINATED:
                    continue  # Skip if already terminated
                
                # Add to ready queue
                ready_queue.append(process)
                print(f"   [Queue] Process {process.P_id} ({process.Name}) added to ready queue at time {self.current_time}ms")
            
            
            # ============ STEP 2: Handle idle CPU ============
            if not ready_queue:
                # No process ready, CPU is idle
                # Find next arrival time
                pending = [p for p in self.processes if p not in self.completed]
                
                if not pending:
                    break  # All processes complete
                
                next_arrival = min(p.arrival_time for p in pending)
                
                print(f"\n⏸  Time {self.current_time}ms: CPU IDLE (no processes in ready queue)")
                print(f"   Advancing to next arrival at {next_arrival}ms")
                
                self.current_time = next_arrival
                continue
            
            
            # ============ STEP 3: Get next process from queue (FIFO) ============
            current_process = ready_queue.pop(0)  # Remove from front of queue
            
            print(f"\n⚙  Time {self.current_time}ms: Executing Process {current_process.P_id} ({current_process.Name})")
            print(f"   Remaining Time: {current_process.rem_time}ms")
            print(f"   Ready Queue: {[f'P{p.P_id}' for p in ready_queue]}")
            
            
            # ============ STEP 4: Change state to RUNNING ============
            if current_process.state != process_state.RUNNING:
                current_process.change_state(process_state.RUNNING)
            
            
            # ============ STEP 5: Set start time (for response time) ============
            if current_process.start_time is None:
                current_process.set_start(self.current_time)
                response_time = self.current_time - current_process.arrival_time
                print(f"   First execution | Response Time: {response_time}ms")
            
            
            # ============ STEP 6: Calculate execution time ============
            # Execute for time_quantum OR remaining_time, whichever is smaller
            execution_time = min(self.time_quantum, current_process.rem_time)
            
            print(f"   Executing for: {execution_time}ms (quantum={self.time_quantum}ms)")
            
            
            # ============ STEP 7: Record start time for Gantt chart ============
            start_time = self.current_time
            
            
            # ============ STEP 8: Execute the process ============
            current_process.execute(execution_time)
            
            
            # ============ STEP 9: Update current time ============
            self.current_time += execution_time
            
            
            # ============ STEP 10: Add to Gantt chart ============
            self.gantt_chart.append((current_process, start_time, self.current_time))
            
            
            # ============ STEP 11: Check if process completed ============
            if current_process.is_complete():
                # Process finished!
                print(f"   ✓ Process {current_process.P_id} COMPLETED at time {self.current_time}ms")
                
                # Set completion time
                current_process.set_CT(self.current_time)
                
                # Calculate metrics
                current_process.calculate_times(self.current_time)
                
                print(f"   Turnaround Time: {current_process.turnaround_time}ms | Waiting Time: {current_process.waiting_time}ms")
                
                # Mark as terminated
                current_process.mark_terminated()
                
                # Add to completed list
                self.completed.append(current_process)
                
            else:
                # Process NOT finished - PREEMPTION!
                print(f"   ⏸ Process {current_process.P_id} PREEMPTED (remaining: {current_process.rem_time}ms)")
                
                # Change state back to READY
                current_process.change_state(process_state.READY)
                
                # Add context switch overhead
                if self.context_switch_overhead > 0:
                    print(f"   ⚡ Context switch overhead: {self.context_switch_overhead}ms")
                    self.current_time += self.context_switch_overhead
                
                # Increment context switch counter
                self.total_context_switches += 1
                
                # Check for any NEW arrivals during context switch
                newly_arrived_during_cs = self.get_ready_queue_rr(self.current_time, ready_queue)
                for process in newly_arrived_during_cs:
                    if process.state == process_state.NEW:
                        process.change_state(process_state.READY)
                    if process not in ready_queue and process != current_process:
                        ready_queue.append(process)
                        print(f"   [Queue] Process {process.P_id} arrived during context switch")
                
                # Add current process back to END of ready queue
                ready_queue.append(current_process)
                print(f"   [Queue] Process {current_process.P_id} added back to ready queue")
        
        
        # ============ FINAL STEP: Calculate aggregate metrics ============
        print("\n" + "-"*80)
        self.calculate_metrics()
        
        print("\n" + "="*80)
        print(" "*25 + "ROUND ROBIN COMPLETE")
        print("="*80)
        print(f"Total Execution Time: {self.current_time}ms")
        print(f"Processes Completed: {len(self.completed)}")
        print(f"Total Context Switches: {self.total_context_switches}")
        print(f"Average Context Switch Rate: {self.total_context_switches / (self.current_time / 1000):.2f} switches/second")
        print("="*80 + "\n")

    #this is a method for diaplaying gantt chart
    def display_gantt_chart(self):
        if not self.gantt_chart:
            print("\n⚠ No Gantt chart data available. Run scheduling first.")
            return
        
        print("\n" + "="*80)
        print(" "*30 + "GANTT CHART")
        print("="*80)
        
        # Build the chart line with process blocks
        chart_line = ""
        timeline = ""
        
        for process, start, end in self.gantt_chart:
            duration = end - start
            
            # Calculate block width (minimum 8 chars for readability)
            block_width = max(8, duration // 2)  # Scale down for display
            
            # Create process name centered in block
            process_label = f" {process.Name} "
            if len(process_label) > block_width - 2:
                # Truncate if too long
                process_label = f" P{process.P_id} "
            
            block = process_label.center(block_width)
            
            # Add to chart
            chart_line += "│" + block
            
            # Add start time to timeline
            time_label = str(start)
            timeline += time_label.ljust(block_width + 1)
        
        # Close the chart and add final time
        chart_line += "│"
        final_time = self.gantt_chart[-1][2]
        timeline += str(final_time)
        
        # Print the chart
        print("\n" + chart_line)
        print(timeline)
        print()
        
        # Print detailed execution log
        print("Execution Details:")
        print("-"*80)
        print(f"{'#':<4} {'Process':<15} {'P_id':<6} {'Start':<10} {'End':<10} {'Duration':<10}")
        print("-"*80)
        
        for i, (process, start, end) in enumerate(self.gantt_chart, 1):
            duration = end - start
            print(f"{i:<4} {process.Name:<15} {process.P_id:<6} {start:<10} {end:<10} {duration:<10}")
        
        print("-"*80)
        print(f"Total Execution Time: {self.current_time}ms")
        print("="*80)
