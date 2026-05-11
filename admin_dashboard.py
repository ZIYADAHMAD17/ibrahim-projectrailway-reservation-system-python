import tkinter as tk
from tkinter import ttk, messagebox
import database

class AdminDashboard:
    def __init__(self, root, on_logout):
        self.root = root
        self.root.title("Admin Dashboard - Railway Reservation System")
        self.root.geometry("800x600")
        self.on_logout = on_logout
        
        self.create_widgets()
        
    def create_widgets(self):
        # Header
        header = tk.Frame(self.root, bg="#2c3e50", height=60)
        header.pack(fill=tk.X)
        tk.Label(header, text="Admin Dashboard", fg="white", bg="#2c3e50", font=("Arial", 16, "bold")).pack(side=tk.LEFT, padx=20, pady=15)
        tk.Button(header, text="Logout", command=self.logout, bg="#e74c3c", fg="white", font=("Arial", 10, "bold")).pack(side=tk.RIGHT, padx=20, pady=15)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tabs
        self.tab_trains = ttk.Frame(self.notebook)
        self.tab_reservations = ttk.Frame(self.notebook)
        
        self.notebook.add(self.tab_trains, text="Manage Trains")
        self.notebook.add(self.tab_reservations, text="All Reservations")
        
        self.setup_trains_tab()
        self.setup_reservations_tab()
        
    def setup_trains_tab(self):
        # Input Frame
        input_frame = tk.LabelFrame(self.tab_trains, text="Train Details", padx=10, pady=10)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Variables
        self.t_no_var = tk.StringVar()
        self.t_name_var = tk.StringVar()
        self.t_src_var = tk.StringVar()
        self.t_dest_var = tk.StringVar()
        self.t_date_var = tk.StringVar()
        self.t_seats_var = tk.StringVar()
        self.t_fare_var = tk.StringVar(value="500")
        
        # Grid layout for inputs
        tk.Label(input_frame, text="Train No:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        tk.Entry(input_frame, textvariable=self.t_no_var).grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Train Name:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        tk.Entry(input_frame, textvariable=self.t_name_var).grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(input_frame, text="Source:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        tk.Entry(input_frame, textvariable=self.t_src_var).grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Destination:").grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)
        tk.Entry(input_frame, textvariable=self.t_dest_var).grid(row=1, column=3, padx=5, pady=5)
        
        tk.Label(input_frame, text="Date (YYYY-MM-DD):").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        tk.Entry(input_frame, textvariable=self.t_date_var).grid(row=2, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Total Seats:").grid(row=2, column=2, padx=5, pady=5, sticky=tk.W)
        tk.Entry(input_frame, textvariable=self.t_seats_var).grid(row=2, column=3, padx=5, pady=5)

        tk.Label(input_frame, text="Fare (₹):").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        tk.Entry(input_frame, textvariable=self.t_fare_var).grid(row=3, column=1, padx=5, pady=5)
        
        # Buttons
        btn_frame = tk.Frame(input_frame)
        btn_frame.grid(row=4, column=0, columnspan=4, pady=10)
        
        tk.Button(btn_frame, text="Add Train", command=self.add_train, bg="#2ecc71", fg="white", width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Delete Train", command=self.delete_train, bg="#e74c3c", fg="white", width=15).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_train_inputs, width=15).pack(side=tk.LEFT, padx=5)
        
        # Treeview for displaying trains
        self.train_tree = ttk.Treeview(self.tab_trains, columns=("No", "Name", "Source", "Dest", "Date", "Total", "Avail", "Fare"), show="headings")
        self.train_tree.heading("No", text="Train No")
        self.train_tree.heading("Name", text="Train Name")
        self.train_tree.heading("Source", text="Source")
        self.train_tree.heading("Dest", text="Destination")
        self.train_tree.heading("Date", text="Date")
        self.train_tree.heading("Total", text="Total Seats")
        self.train_tree.heading("Avail", text="Avail Seats")
        self.train_tree.heading("Fare", text="Fare")
        
        self.train_tree.column("No", width=70)
        self.train_tree.column("Date", width=100)
        self.train_tree.column("Total", width=70)
        self.train_tree.column("Avail", width=70)
        
        self.train_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.train_tree.bind("<ButtonRelease-1>", self.select_train)
        
        self.load_trains()
        
    def setup_reservations_tab(self):
        tk.Button(self.tab_reservations, text="Refresh Reservations", command=self.load_reservations).pack(pady=10)
        
        self.res_tree = ttk.Treeview(self.tab_reservations, columns=("PNR", "User", "TrainNo", "TrainName", "Date", "PassName", "Status"), show="headings")
        self.res_tree.heading("PNR", text="PNR")
        self.res_tree.heading("User", text="Username")
        self.res_tree.heading("TrainNo", text="Train No")
        self.res_tree.heading("TrainName", text="Train Name")
        self.res_tree.heading("Date", text="Date")
        self.res_tree.heading("PassName", text="Passenger Name")
        self.res_tree.heading("Status", text="Status")
        
        self.res_tree.column("PNR", width=80)
        self.res_tree.column("User", width=80)
        self.res_tree.column("TrainNo", width=70)
        
        self.res_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        btn_frame = tk.Frame(self.tab_reservations)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Delete Reservation", command=self.confirm_delete_reservation, bg="#e74c3c", fg="white", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Refresh", command=self.load_reservations, width=15).pack(side=tk.LEFT, padx=10)
        
        self.load_reservations()
        
    def load_trains(self):
        for row in self.train_tree.get_children():
            self.train_tree.delete(row)
        trains = database.get_all_trains()
        for t in trains:
            self.train_tree.insert("", tk.END, values=(t['train_no'], t['train_name'], t['source'], t['destination'], t['date'], t['total_seats'], t['available_seats'], t['fare']))
            
    def load_reservations(self):
        for row in self.res_tree.get_children():
            self.res_tree.delete(row)
        reservations = database.get_all_reservations()
        for r in reservations:
            self.res_tree.insert("", tk.END, values=(r['pnr'], r['username'], r['train_no'], r['train_name'], r['date'], r['passenger_name'], r['status']))

    def confirm_delete_reservation(self):
        selected = self.res_tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a reservation to delete.")
            return
            
        pnr = self.res_tree.item(selected, 'values')[0]
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete reservation {pnr}?\nThis will restore the seat count if the booking was confirmed."):
            if database.delete_reservation(pnr):
                messagebox.showinfo("Success", f"Reservation {pnr} deleted successfully.")
                self.load_reservations()
                self.load_trains() # Update seats display
            else:
                messagebox.showerror("Error", "Failed to delete reservation.")

    def clear_train_inputs(self):
        self.t_no_var.set("")
        self.t_name_var.set("")
        self.t_src_var.set("")
        self.t_dest_var.set("")
        self.t_date_var.set("")
        self.t_seats_var.set("")
        self.t_fare_var.set("500")
        
    def select_train(self, event):
        selected = self.train_tree.focus()
        if not selected:
            return
        values = self.train_tree.item(selected, 'values')
        if values:
            self.t_no_var.set(values[0])
            self.t_name_var.set(values[1])
            self.t_src_var.set(values[2])
            self.t_dest_var.set(values[3])
            self.t_date_var.set(values[4])
            self.t_seats_var.set(values[5])
            self.t_fare_var.set(values[7])
            
    def add_train(self):
        no = self.t_no_var.get()
        name = self.t_name_var.get()
        src = self.t_src_var.get()
        dest = self.t_dest_var.get()
        date = self.t_date_var.get()
        seats = self.t_seats_var.get()
        fare = self.t_fare_var.get()
        
        if not all([no, name, src, dest, date, seats, fare]):
            messagebox.showerror("Error", "All fields are required")
            return
            
        try:
            seats = int(seats)
            fare = float(fare)
        except ValueError:
            messagebox.showerror("Error", "Seats and Fare must be numeric")
            return
            
        if database.add_train(no, name, src, dest, date, seats, fare):
            messagebox.showinfo("Success", "Train added successfully")
            self.clear_train_inputs()
            self.load_trains()
        else:
            messagebox.showerror("Error", "Failed to add train. Train No might already exist.")
            
    def delete_train(self):
        no = self.t_no_var.get()
        if not no:
            messagebox.showerror("Error", "Select a train to delete or enter Train No")
            return
            
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete Train No {no}?"):
            if database.delete_train(no):
                messagebox.showinfo("Success", "Train deleted successfully")
                self.clear_train_inputs()
                self.load_trains()
            else:
                messagebox.showerror("Error", "Failed to delete train. It might have existing reservations.")
                
    def logout(self):
        self.root.destroy()
        self.on_logout()
