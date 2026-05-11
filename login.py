import tkinter as tk
from tkinter import messagebox
import database
from booking import BookingDashboard
from admin_dashboard import AdminDashboard # Keep using existing admin dash

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Railway Reservation - Login")
        self.root.geometry("400x450")
        self.root.configure(bg="#ecf0f1")
        
        if not database.initialize_database():
            messagebox.showerror("Error", "Could not initialize database.")
            
        self.setup_ui()
        
    def setup_ui(self):
        tk.Label(self.root, text="Railway Login", font=("Arial", 20, "bold"), bg="#ecf0f1", fg="#2c3e50").pack(pady=30)
        
        frame = tk.Frame(self.root, bg="white", padx=30, pady=30, bd=1, relief=tk.RIDGE)
        frame.pack(pady=10)
        
        tk.Label(frame, text="Username", bg="white").pack(anchor=tk.W)
        self.user_ent = tk.Entry(frame, font=("Arial", 12))
        self.user_ent.pack(pady=5, fill=tk.X)
        
        tk.Label(frame, text="Password", bg="white").pack(anchor=tk.W, pady=(10,0))
        self.pass_ent = tk.Entry(frame, font=("Arial", 12), show="*")
        self.pass_ent.pack(pady=5, fill=tk.X)
        
        tk.Button(frame, text="Login", command=self.login, bg="#3498db", fg="white", font=("Arial", 12, "bold"), pady=5).pack(fill=tk.X, pady=20)
        
        tk.Button(self.root, text="Create New User Account", command=self.register, bg="#ecf0f1", fg="#2980b9", bd=0, font=("Arial", 10, "underline")).pack()

    def login(self):
        u = self.user_ent.get()
        p = self.pass_ent.get()
        user = database.authenticate(u, p)
        if user:
            self.root.withdraw()
            dash = tk.Toplevel(self.root)
            if user['role'] == 'Admin':
                AdminDashboard(dash, self.show_login)
            else:
                BookingDashboard(dash, user['id'], u, self.show_login)
        else:
            messagebox.showerror("Error", "Invalid credentials.")

    def register(self):
        u = self.user_ent.get()
        p = self.pass_ent.get()
        if not u or not p:
            messagebox.showwarning("Warning", "Enter username and password.")
            return
        if database.register_user(u, p):
            messagebox.showinfo("Success", "Account created! Now login.")
        else:
            messagebox.showerror("Error", "Username exists or database error.")

    def show_login(self):
        self.user_ent.delete(0, tk.END)
        self.pass_ent.delete(0, tk.END)
        self.root.deiconify()
