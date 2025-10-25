#learning processes

class Process:
    def __init__(self,pid,pname):
        self.pid=pid
        self.pname=pname
    
    def display(self):
        print(f"id:{self.pid}")
        print(f"Name:{self.pname}")


p1=Process(1,"chrome")
p2=Process(2,"safari")

p1.display()
p2.display()

#learning methods

class pro:
    def __init__(self,time,pid,name):
        self.bt=time
        self.rem_t=time
        self.state="NEW"
        self.name=name

    def execute(self,tt):
        if self.rem_t>0:
            executed= min(self.rem_t,tt)
            rem_t-=executed



    def is_complete(self):
        return self.rem_t==0
    
    def chng_state(self,new_state):
        print(f"The state has been changed from {self.state}-->{new_state}")
        self.state=new_state
        
