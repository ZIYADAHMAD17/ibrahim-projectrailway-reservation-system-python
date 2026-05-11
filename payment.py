import razorpay
import webbrowser
import tkinter as tk
from tkinter import messagebox
import config
import database
import time
import os

class PaymentGateway:
    def __init__(self, parent, pnr, amount, passenger_name, train_no, on_success):
        self.parent = parent
        self.pnr = pnr
        self.amount = float(amount)
        self.passenger_name = passenger_name
        self.train_no = train_no
        self.on_success = on_success
        
        # Initialize Razorpay Client
        try:
            self.client = razorpay.Client(auth=(config.RAZORPAY_KEY_ID, config.RAZORPAY_KEY_SECRET))
        except:
            self.client = None
            
        self.window = tk.Toplevel(parent)
        self.window.title("Payment Gateway")
        self.window.geometry("400x500")
        self.window.configure(bg="#f4f7f6")
        
        self.setup_ui()
        
    def setup_ui(self):
        tk.Label(self.window, text="Payment Summary", font=("Arial", 16, "bold"), bg="#f4f7f6", fg="#2c3e50").pack(pady=20)
        
        details_frame = tk.Frame(self.window, bg="white", padx=20, pady=20, bd=1, relief=tk.SOLID)
        details_frame.pack(fill=tk.X, padx=30)
        
        tk.Label(details_frame, text=f"PNR: {self.pnr}", bg="white", font=("Arial", 10)).pack(anchor=tk.W)
        tk.Label(details_frame, text=f"Passenger: {self.passenger_name}", bg="white", font=("Arial", 10)).pack(anchor=tk.W)
        tk.Label(details_frame, text=f"Train: {self.train_no}", bg="white", font=("Arial", 10)).pack(anchor=tk.W)
        tk.Label(details_frame, text=f"Amount: ₹{self.amount}", bg="white", font=("Arial", 12, "bold"), fg="#27ae60").pack(pady=10)
        
        tk.Label(self.window, text="Select Payment Method:", bg="#f4f7f6", font=("Arial", 10)).pack(pady=10)
        
        self.method_var = tk.StringVar(value="UPI")
        methods = ["UPI", "Card", "Net Banking", "Wallet"]
        for m in methods:
            tk.Radiobutton(self.window, text=m, variable=self.method_var, value=m, bg="#f4f7f6").pack()
            
        tk.Button(self.window, text="Pay Now", command=self.process_payment, bg="#3498db", fg="white", font=("Arial", 12, "bold"), width=20, pady=10).pack(pady=30)

    def process_payment(self):
        try:
            # Check if keys are placeholders
            if "your_key" in config.RAZORPAY_KEY_ID or not self.client:
                raise Exception("Authentication failed: Missing or invalid API keys.")

            # Generate a real Razorpay Payment Link
            payment_data = {
                "amount": int(self.amount * 100),
                "currency": "INR",
                "accept_partial": False,
                "description": f"Railway Ticket PNR: {self.pnr}",
                "customer": {
                    "name": self.passenger_name,
                    "email": f"{self.passenger_name.lower().replace(' ', '')}@example.com",
                    "contact": "+919999999999"
                },
                "notify": {"sms": False, "email": False},
                "reminder_enable": True,
                "notes": {"pnr": self.pnr, "train_no": self.train_no},
                "callback_url": "https://example.com/callback",
                "callback_method": "get"
            }
            
            response = self.client.payment_link.create(data=payment_data)
            payment_url = response.get('short_url')
            
            messagebox.showinfo("Redirecting", "Opening Razorpay secure payment page...")
            webbrowser.open(payment_url)
            self.show_verification_dialog()
            
        except Exception as e:
            error_msg = str(e)
            if "Authentication failed" in error_msg:
                if messagebox.askyesno("Simulation Mode", "Razorpay Keys are not configured. Would you like to SIMULATE a successful payment for testing?"):
                    self.simulate_success()
                else:
                    messagebox.showerror("Payment Error", "Please provide valid Razorpay API keys in config.py to use the live gateway.")
            else:
                messagebox.showerror("Payment Error", f"Could not initiate payment: {error_msg}")

    def show_verification_dialog(self):
        # Verification dialog after opening browser
        if messagebox.askyesno("Payment Verification", "Did you complete the payment successfully in the browser?"):
            self.finalize_booking("Success")
        else:
            self.finalize_booking("Failed")

    def simulate_success(self):
        messagebox.showinfo("Simulation", "Simulating secure payment environment...")
        time.sleep(1)
        self.finalize_booking("Success")

    def finalize_booking(self, status):
        trans_id = f"PAY_{int(time.time())}" if status == "Success" else "FAILED"
        db_status = "Success" if status == "Success" else "Failed"
        
        if database.confirm_payment(self.pnr, self.amount, self.method_var.get(), trans_id, db_status):
            if status == "Success":
                messagebox.showinfo("Payment Success", f"Transaction ID: {trans_id}\nBooking Confirmed!")
                self.window.destroy()
                self.on_success(trans_id)
            else:
                messagebox.showwarning("Payment Failed", "Payment was not successful. Booking cancelled.")
                self.window.destroy()
        else:
            messagebox.showerror("Error", "Failed to update database record.")
