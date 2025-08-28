import json
from tkinter import *
from tkinter import simpledialog, messagebox
from datetime import datetime
import os

DATE_FMT = "%Y-%m-%d"
DATA_FILE = "library_data.json"

# ---------- DATA ----------
books = {}       
members = {}     
transactions = []  

def today():
    return datetime.now().strftime(DATE_FMT)

# ---------- SAVE / LOAD ----------
def save_data():
    data = {"books": books, "members": members, "transactions": transactions}
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)
    messagebox.showinfo("Saved", "Data saved successfully.")

def load_data():
    global books, members, transactions
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            books = {int(k): v for k, v in data.get("books", {}).items()}
            members = {int(k): v for k, v in data.get("members", {}).items()}
            transactions = data.get("transactions", [])
    else:
        books, members, transactions = {}, {}, []

# ---------- BOOKS ----------
def add_book():
    bid = simpledialog.askinteger("Book", "Book ID:")
    if not bid or bid in books:
        messagebox.showerror("Error", "Invalid or duplicate Book ID")
        return
    name = simpledialog.askstring("Book", "Book Name:")
    author = simpledialog.askstring("Book", "Author:")
    qty = simpledialog.askinteger("Book", "Quantity:")
    if not all([name, author, qty]):
        return
    books[bid] = {"name": name, "author": author, "qty_total": qty, "qty_avail": qty}
    messagebox.showinfo("Success", "Book added.")

def list_books():
    if not books:
        messagebox.showinfo("Books", "No books available.")
        return
    text = "\n".join([f"{bid} - {b['name']} ({b['author']}) Avail:{b['qty_avail']}/{b['qty_total']}" for bid, b in books.items()])
    messagebox.showinfo("Books", text)

# ---------- MEMBERS ----------
def add_member():
    mid = simpledialog.askinteger("Member", "Member ID:")
    if not mid or mid in members:
        messagebox.showerror("Error", "Invalid or duplicate Member ID")
        return
    name = simpledialog.askstring("Member", "Member Name:")
    if not name:
        return
    members[mid] = {"name": name, "bcount": 0}
    messagebox.showinfo("Success", "Member added.")

def list_members():
    if not members:
        messagebox.showinfo("Members", "No members available.")
        return
    text = "\n".join([f"{mid} - {m['name']} (Loans:{m['bcount']})" for mid, m in members.items()])
    messagebox.showinfo("Members", text)

# ---------- TRANSACTIONS ----------
def issue_book():
    mid = simpledialog.askinteger("Issue", "Member ID:")
    bid = simpledialog.askinteger("Issue", "Book ID:")
    if mid not in members:
        messagebox.showerror("Error", "Member not found")
        return
    if bid not in books:
        messagebox.showerror("Error", "Book not found")
        return
    m = members[mid]
    b = books[bid]
    if m["bcount"] >= 3:
        messagebox.showerror("Error", "Member already has 3 books")
        return
    if b["qty_avail"] <= 0:
        messagebox.showerror("Error", "Book not available")
        return
    transactions.append({"mem_id": mid, "book_id": bid, "issue_date": today(), "return_date": None})
    m["bcount"] += 1
    b["qty_avail"] -= 1
    messagebox.showinfo("Success", "Book issued.")

def return_book():
    mid = simpledialog.askinteger("Return", "Member ID:")
    bid = simpledialog.askinteger("Return", "Book ID:")
    for t in transactions:
        if t["mem_id"] == mid and t["book_id"] == bid and t["return_date"] is None:
            t["return_date"] = today()
            members[mid]["bcount"] -= 1
            books[bid]["qty_avail"] += 1
            messagebox.showinfo("Success", "Book returned.")
            return
    messagebox.showerror("Error", "No such active issue.")

def list_issues():
    active = [t for t in transactions if t["return_date"] is None]
    if not active:
        messagebox.showinfo("Issues", "No active issues.")
        return
    text = "\n".join([f"Mem:{t['mem_id']} Book:{t['book_id']} Issued:{t['issue_date']}" for t in active])
    messagebox.showinfo("Issues", text)

# ---------- GUI ----------
def main_window():
    root = Tk()
    root.title("Library Management System - Simple with Save")
    root.geometry("420x400")

    Label(root, text="Library Management System", font=("Arial", 14, "bold")).pack(pady=10)

    Button(root, text="Add Book", command=add_book, width=25).pack(pady=5)
    Button(root, text="List Books", command=list_books, width=25).pack(pady=5)
    Button(root, text="Add Member", command=add_member, width=25).pack(pady=5)
    Button(root, text="List Members", command=list_members, width=25).pack(pady=5)
    Button(root, text="Issue Book", command=issue_book, width=25).pack(pady=5)
    Button(root, text="Return Book", command=return_book, width=25).pack(pady=5)
    Button(root, text="Active Issues", command=list_issues, width=25).pack(pady=5)

    Button(root, text="Save Data", command=save_data, width=25, bg="lightgreen").pack(pady=5)
    Button(root, text="Exit", command=root.destroy, width=25, bg="tomato").pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    load_data()  # load saved data if file exists
    main_window()
