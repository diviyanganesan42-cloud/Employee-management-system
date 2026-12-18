
import tkinter as tk
from tkinter import messagebox


root = tk.Tk()
root.title("Employee Management System")
root.geometry("500x350")
root.resizable(False, False)
root.configure(bg="#0f172a")


title = tk.Label(
    root,
    text="Employee Management System",
    font=("Arial", 18, "bold"),
    bg="#0f172a",
    fg="white"
)
title.pack(pady=25)


tk.Label(
    root,
    text="Username",
    font=("Arial", 12),
    bg="#0f172a",
    fg="white"
).pack()

username_entry = tk.Entry(root, font=("Arial", 12))
username_entry.pack(pady=5)


tk.Label(
    root,
    text="Password",
    font=("Arial", 12),
    bg="#0f172a",
    fg="white"
).pack()

password_entry = tk.Entry(root, show="*", font=("Arial", 12))
password_entry.pack(pady=5)


def login():
    username = username_entry.get()
    password = password_entry.get()

    if username == "admin" and password == "Admin@123":
        messagebox.showinfo("Login", "Login Successful!")
    else:
        messagebox.showerror(
            "Login Failed",
            "Invalid username or password"
        )


# Login Button
tk.Button(
    root,
    text="Login",
    font=("Arial", 12, "bold"),
    bg="#2563eb",
    fg="white",
    width=15,
    command=login
).pack(pady=20)

root.mainloop()
