import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import database
import payment
import receipt
from datetime import datetime

class BookingDashboard:
    def __init__(self, root, user_id, username, on_logout):
        self.root = root
        self.root.title(f"Railway Reservation - {username}")
        self.root.geometry("900x650")
        self.user_id = user_id
        self.username = username
        self.on_logout = on_logout
        
        self.setup_ui()
        
    def setup_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#2c3e50", height=70)
        header.pack(fill=tk.X)
        tk.Label(header, text=f"Welcome, {self.username}", fg="white", bg="#2c3e50", font=("Arial", 14)).pack(side=tk.LEFT, padx=20, pady=20)
        tk.Button(header, text="Logout", command=self.logout, bg="#e74c3c", fg="white", font=("Arial", 10)).pack(side=tk.RIGHT, padx=20, pady=20)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.tab_search = ttk.Frame(self.notebook)
        self.tab_history = ttk.Frame(self.notebook)
        
        self.notebook.add(self.tab_search, text="Search & Book")
        self.notebook.add(self.tab_history, text="Booking History")
        
        self.setup_search_tab()
        self.setup_history_tab()
        
    def setup_search_tab(self):
        # Search area
        search_frame = tk.LabelFrame(self.tab_search, text="Search Trains", padx=10, pady=10)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        
        sources, dests = database.get_locations()
        
        tk.Label(search_frame, text="Source:").grid(row=0, column=0, padx=5)
        self.src_cb = ttk.Combobox(search_frame, values=sources)
        self.src_cb.grid(row=0, column=1, padx=5)
        
        tk.Label(search_frame, text="Destination:").grid(row=0, column=2, padx=5)
        self.dest_cb = ttk.Combobox(search_frame, values=dests)
        self.dest_cb.grid(row=0, column=3, padx=5)
        
        tk.Label(search_frame, text="Date:").grid(row=0, column=4, padx=5)
        self.date_entry = DateEntry(search_frame, date_pattern='y-mm-dd')
        self.date_entry.grid(row=0, column=5, padx=5)
        
        tk.Button(search_frame, text="Search", command=self.search_trains, bg="#3498db", fg="white").grid(row=0, column=6, padx=10)
        
        # Results Table
        self.tree = ttk.Treeview(self.tab_search, columns=("No", "Name", "Src", "Dest", "Date", "Seats", "Fare"), show="headings")
        self.tree.heading("No", text="Train No")
        self.tree.heading("Name", text="Train Name")
        self.tree.heading("Src", text="Source")
        self.tree.heading("Dest", text="Destination")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Seats", text="Available")
        self.tree.heading("Fare", text="Fare (₹)")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Passenger Details
        p_frame = tk.LabelFrame(self.tab_search, text="Passenger Details", padx=10, pady=10)
        p_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(p_frame, text="Name:").grid(row=0, column=0, padx=5)
        self.p_name = tk.Entry(p_frame)
        self.p_name.grid(row=0, column=1, padx=5)
        
        tk.Label(p_frame, text="Age:").grid(row=0, column=2, padx=5)
        self.p_age = tk.Entry(p_frame, width=5)
        self.p_age.grid(row=0, column=3, padx=5)
        
        tk.Label(p_frame, text="Gender:").grid(row=0, column=4, padx=5)
        self.p_gen = ttk.Combobox(p_frame, values=["Male", "Female", "Other"], width=10)
        self.p_gen.grid(row=0, column=5, padx=5)
        
        tk.Button(p_frame, text="Confirm Booking & Pay", command=self.initiate_payment, bg="#2ecc71", fg="white", font=("Arial", 10, "bold")).grid(row=0, column=6, padx=20)

    def setup_history_tab(self):
        tk.Button(self.tab_history, text="Refresh History", command=self.load_history).pack(pady=5)
        
        self.hist_tree = ttk.Treeview(self.tab_history, columns=("PNR", "Train", "Date", "Passenger", "Status", "Amount", "Time"), show="headings")
        self.hist_tree.heading("PNR", text="PNR")
        self.hist_tree.heading("Train", text="Train")
        self.hist_tree.heading("Date", text="Date")
        self.hist_tree.heading("Passenger", text="Passenger")
        self.hist_tree.heading("Status", text="Status")
        self.hist_tree.heading("Amount", text="Amount")
        self.hist_tree.heading("Time", text="Booking Time")
        self.hist_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        hist_btn_frame = tk.Frame(self.tab_history)
        hist_btn_frame.pack(pady=10)
        
        tk.Button(hist_btn_frame, text="View/Print Receipt", command=self.view_receipt, bg="#f39c12", fg="white", width=15).pack(side=tk.LEFT, padx=10)
        tk.Button(hist_btn_frame, text="Cancel Ticket", command=self.confirm_cancel_ticket, bg="#e74c3c", fg="white", width=15).pack(side=tk.LEFT, padx=10)
        
        self.load_history()

    def search_trains(self):
        src = self.src_cb.get()
        dest = self.dest_cb.get()
        date = self.date_entry.get()
        
        for i in self.tree.get_children(): self.tree.delete(i)
        
        trains = database.search_trains(src, dest, date)
        for t in trains:
            self.tree.insert("", tk.END, values=(t['train_no'], t['train_name'], t['source'], t['destination'], t['date'], t['available_seats'], t['fare']))

    def initiate_payment(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a train first.")
            return
            
        t_data = self.tree.item(selected, 'values')
        t_no, t_name, src, dest, date, avail, fare = t_data
        
        name = self.p_name.get()
        age = self.p_age.get()
        gen = self.p_gen.get()
        
        if not all([name, age, gen]):
            messagebox.showwarning("Warning", "Please fill all passenger details.")
            return
            
        # 1. Create Pending Booking
        booking_res, msg = database.create_pending_booking(self.user_id, t_no, name, age, gen)
        if not booking_res:
            messagebox.showerror("Error", msg)
            return
            
        pnr = booking_res['pnr']
        final_fare = booking_res['fare']
        
        # 2. Open Payment Gateway
        def on_payment_success(trans_id):
            # 3. On success, show receipt
            details = {
                'pnr': pnr,
                'booking_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'passenger_name': name,
                'age': age,
                'gender': gen,
                'train_name': t_name,
                'train_no': t_no,
                'source': src,
                'destination': dest,
                'date': date,
                'amount': final_fare,
                'status': "Confirmed",
                'transaction_id': trans_id
            }
            receipt.show_receipt_preview(self.root, details)
            self.load_history()
            self.search_trains() # Update seats
            
        payment.PaymentGateway(self.root, pnr, final_fare, name, t_no, on_payment_success)

    def load_history(self):
        for i in self.hist_tree.get_children(): self.hist_tree.delete(i)
        history = database.get_booking_history(self.user_id)
        for h in history:
            self.hist_tree.insert("", tk.END, values=(h['pnr'], h['train_name'], h['date'], h['passenger_name'], h['status'], f"₹{h['amount']}", h['booking_time']))

    def view_receipt(self):
        selected = self.hist_tree.focus()
        if not selected: return
        pnr = self.hist_tree.item(selected, 'values')[0]
        # Re-fetch full details for receipt
        history = database.get_booking_history(self.user_id)
        details = next((h for h in history if h['pnr'] == pnr), None)
        if details:
            receipt.show_receipt_preview(self.root, details)

    def confirm_cancel_ticket(self):
        selected = self.hist_tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a ticket to cancel.")
            return
            
        pnr = self.hist_tree.item(selected, 'values')[0]
        status = self.hist_tree.item(selected, 'values')[4]
        
        if status == "Cancelled":
            messagebox.showwarning("Warning", "This ticket is already cancelled.")
            return
            
        if messagebox.askyesno("Confirm Cancellation", f"Are you sure you want to cancel ticket {pnr}?"):
            success, msg = database.cancel_reservation(pnr)
            if success:
                messagebox.showinfo("Success", msg)
                self.load_history()
                self.search_trains() # Update available seats display
            else:
                messagebox.showerror("Error", msg)

    def logout(self):
        self.root.destroy()
        self.on_logout()
