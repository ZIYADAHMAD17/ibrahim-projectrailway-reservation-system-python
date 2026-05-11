import os
import qrcode
from PIL import ImageTk, Image
import tkinter as tk
from tkinter import messagebox, filedialog
from datetime import datetime

class ReceiptGenerator:
    def __init__(self, booking_details):
        self.details = booking_details # Expected a dict with all info
        
    def generate_text_receipt(self):
        receipt_content = f"""
=========================================
      RAILWAY RESERVATION SYSTEM
=========================================
PNR Number      : {self.details.get('pnr')}
Booking Time    : {self.details.get('booking_time')}
-----------------------------------------
Passenger Name  : {self.details.get('passenger_name')}
Age / Gender    : {self.details.get('age')} / {self.details.get('gender')}
-----------------------------------------
Train Name      : {self.details.get('train_name')}
Train Number    : {self.details.get('train_no')}
Source          : {self.details.get('source')}
Destination     : {self.details.get('destination')}
Journey Date    : {self.details.get('date')}
-----------------------------------------
Amount Paid     : ₹{self.details.get('amount')}
Payment Status  : {self.details.get('status')}
Transaction ID  : {self.details.get('transaction_id')}
=========================================
      WISH YOU A HAPPY JOURNEY
=========================================
"""
        filename = f"receipt_{self.details.get('pnr')}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(receipt_content)
        return filename

    def generate_qr(self):
        qr_data = f"PNR: {self.details.get('pnr')}, Train: {self.details.get('train_no')}, Date: {self.details.get('date')}"
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(qr_data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        qr_filename = f"qr_{self.details.get('pnr')}.png"
        img.save(qr_filename)
        return qr_filename

def show_receipt_preview(parent, booking_details):
    rg = ReceiptGenerator(booking_details)
    txt_file = rg.generate_text_receipt()
    qr_file = rg.generate_qr()
    
    preview = tk.Toplevel(parent)
    preview.title("Booking Receipt")
    preview.geometry("500x700")
    
    tk.Label(preview, text="Booking Confirmed!", font=("Arial", 16, "bold"), fg="#27ae60").pack(pady=10)
    
    # Text content
    text_area = tk.Text(preview, height=15, width=50)
    with open(txt_file, "r") as f:
        text_area.insert(tk.END, f.read())
    text_area.config(state=tk.DISABLED)
    text_area.pack(pady=10)
    
    # QR Code
    qr_img = Image.open(qr_file)
    qr_img = qr_img.resize((150, 150))
    qr_photo = ImageTk.PhotoImage(qr_img)
    qr_label = tk.Label(preview, image=qr_photo)
    qr_label.image = qr_photo
    qr_label.pack(pady=10)
    
    btn_frame = tk.Frame(preview)
    btn_frame.pack(pady=20)
    
    def print_receipt():
        try:
            os.startfile(txt_file, "print")
            messagebox.showinfo("Success", "Sending to printer...")
        except:
            messagebox.showerror("Error", "Could not connect to printer.")
            
    def download_receipt():
        save_path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=txt_file)
        if save_path:
            import shutil
            shutil.copy(txt_file, save_path)
            messagebox.showinfo("Success", f"Receipt saved to {save_path}")

    tk.Button(btn_frame, text="Print Receipt", command=print_receipt, bg="#3498db", fg="white", width=15).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Download", command=download_receipt, bg="#2ecc71", fg="white", width=15).pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Close", command=preview.destroy, width=15).pack(side=tk.LEFT, padx=5)
