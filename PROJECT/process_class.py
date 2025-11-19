from enum import Enum

#ENUM class used here for well defined state of the process
class process_state(Enum):
    NEW=1
    READY=2
    RUNNING=3
    WAITING=4
    TERMINATED=5

#Standard class handling all kinds of processes in a system
class Process:
    def __init__(self,P_id,Name,time,arrival_time=0,priority=0,memory_reqd=0):
        #properties of a process 
        self.P_id=P_id
        self.Name=Name
        self.priority=priority
        self.memory_reqd=memory_reqd

        #time related properties of a process
        self.rem_time=time
        self.b_time=time
        self.arrival_time=arrival_time
        self.time_executed=0
        self.start_time=None
        self.waiting_time=0
        self.completion_time=0
        self.turnaround_time=0

        #state of a process when it is made
        self.state= process_state.NEW

    #Defining a string for cleaner process display 
    def __str__(self):
        
        return f"Process(PID={self.P_id}, Name={self.Name}, State={self.state.name}, Burst={self.b_time}ms)"
    
    def __repr__(self):
        
        return f"Process(pid={self.P_id}, name='{self.Name}', burst_time={self.b_time}, arrival_time={self.arrival_time})"
    

    ########## VARIOUS METHODS TO MAINTAIN PROCESSES ##########
    #A function to register state changes and validate them as well
    def change_state(self, new_state):
        if not isinstance(new_state,process_state):
            print(f"Error: {new_state} not a valid Process state")
            return False
    
        old_state= self.state

        if self.can_transition(new_state):
             print("VALID STATE TRANSITION")
             self.state= new_state
             return True
        else:
             print("INVALID STATE TRANSITION")
             
            
    #A validating function to check if a possible transitiion is valid or not       
    def can_transition(self,new_state):   
            current= self.state


            #A dictionary for maininting valid states
            valid_transitions = {
            process_state.NEW: [process_state.READY],
            process_state.READY: [process_state.RUNNING, process_state.WAITING],
            process_state.RUNNING: [process_state.READY, process_state.WAITING, process_state.TERMINATED],
            process_state.WAITING: [process_state.READY],
            process_state.TERMINATED: []
        }
            
            return new_state in valid_transitions.get(current,[])

#A FUNCTION VALIDATING IF A PROCESS IS COMPLETED OR NOT
    def is_complete(self):
        if self.state== process_state.TERMINATED or self.rem_time==0:
          return True

#RETURNS THE CURRENT STATE
    def get_state(self):
     return self.state.name

#A function for marking the terminated processes

    def mark_terminated(self):
        if self.state!= process_state.TERMINATED:
            self.change_state(process_state.TERMINATED)
        return True

#reset function for restting a given program

    def reset(self):
        self.rem_time = self.b_time
        self.time_executed = 0
        self.waiting_time = 0
        self.turnaround_time = 0
        self.completion_time = 0
        self.start_time = None
        self.state = process_state.NEW
        print(f"Process {self.P_id} ({self.Name}) has been reset to initial state")


########## VARIOUS METHODS FOR PROCESS EXECUTION #########

#EXECUTION OF THE PROCESS METHOD

    def execute(self, exe_time):

        if self.state != process_state.RUNNING:
            print(f"Process {self.Name} is not in RUNNING STATE")

        if self.rem_time==0:
            print(f"Process {self.Name} has already finished its execution")
        
        run_time= min(exe_time,self.rem_time)

        self.rem_time-= run_time
        self.time_executed+= run_time

        if self.rem_time==0:
            print(f"Process {self.Name} just completed its execution")
        return run_time
    

#A method to assign the TIME when cpu is alloted to a given process
    def set_start(self,st_time):
        if self.start_time==None:
            self.start_time= st_time
            print(f"Process {self.Name} started at {self.start_time}")
    
#A method for setting the completion time
    def set_CT(self, ct_time):

        self.completion_time= ct_time
        self.turnaround_time= ct_time-self.arrival_time
#A method for calculating waiting time

    def compute_WT(self):
        if self.turnaround_time>0:
            self.waiting_time= self.turnaround_time-self.b_time
        return self.waiting_time

#a function which calculates all timinh parameters when a process is validated for completiuon
    def calculate_times(self, current_time):
        if self.is_complete() and self.completion_time == 0:
            self.set_CT(current_time)

        self.compute_WT()

#returns the percentage with which progress can be managed  
    def get_progress_percentage(self):
        if self.b_time == 0:
            return 100.0
        return (self.time_executed / self.b_time) * 100 #basic math jitna execute hua divided by total burtst time


