import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import csv
import json
import hashlib
import secrets
import hmac
from pathlib import Path
class WeatherOutput:
    """Display and retain weather analysis results."""

    def __init__(self, parent):
        self.output_window = tk.Toplevel(parent)
        self.output_window.title("Weather Data Output")
        self.output_window.geometry("850x450")

        tk.Label(self.output_window,
                 text="Weather Analysis Results",
                 font=("Arial", 18, "bold")).pack(pady=15)

        columns = ("Temperature", "Wind Speed",
                   "Dew Point", "Wind Chill", "Cloud Base")

        self.table = ttk.Treeview(
            self.output_window,
            columns=columns,
            show="headings")

        headers = ("Temperature (F)", "Wind Speed (mph)",
                   "Dew Point (F)", "Wind Chill (F)",
                   "Cloud Base (ft)")

        for column, header in zip(columns, headers):
            self.table.heading(column, text=header)
            self.table.column(column, width=150, anchor="e")

        self.table.pack(fill="both", expand=True,
                        padx=10, pady=10)
        tk.Button(self.output_window, text="Save CSV",
                  width=15, command=self.save_csv).pack(pady=5)
        tk.Button(self.output_window, text="Clear Results",
                  width=15, command=self.clear_results).pack(pady=5)
        tk.Button(self.output_window, text="Load CSV",
                  width=15, command=self.load_csv).pack(pady=5)
    def clear_results(self):
        for row in self.table.get_children():
            self.table.delete(row)
    def append_data(self, temp, ws, dew_point, wc, cloud_base):
        wind_chill = "N/A" if wc is None else f"{wc:,.2f}"

        self.table.insert("", "end", values=(
            f"{temp:,.2f}",
            f"{ws:,.2f}",
            f"{dew_point:,.2f}",
            wind_chill,
            f"{cloud_base:,.2f}"))


    def save_csv(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            parent=self.output_window
        )

        if not file_path:
            return

        try:
            with open(file_path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)

                writer.writerow([
                    "Temperature (F)",
                    "Wind Speed (mph)",
                    "Dew Point (F)",
                    "Wind Chill (F)",
                    "Cloud Base (ft)"
                ])

                for row in self.table.get_children():
                    writer.writerow(self.table.item(row)["values"])

            messagebox.showinfo(
                "Success", "Weather data saved successfully.",
                parent=self.output_window
            )

        except OSError as error:
            messagebox.showerror(
                "Save Error", str(error),
                parent=self.output_window
            )
    def load_csv(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV Files", "*.csv")],
            parent=self.output_window
        )

        if not file_path:
            return

        try:
            with open(file_path, "r", newline="",
                      encoding="utf-8-sig") as file:
                reader = csv.reader(file)
                headers = next(reader, [])

                expected = [
                    "Temperature (F)",
                    "Wind Speed (mph)",
                    "Dew Point (F)",
                    "Wind Chill (F)",
                    "Cloud Base (ft)"
                ]

                if headers != expected:
                    raise ValueError("Invalid weather CSV file.")

                rows = list(reader)

                if any(len(row) != 5 for row in rows):
                    raise ValueError("Invalid weather data.")

                for row in rows:
                    self.table.insert("", "end", values=row)

            messagebox.showinfo(
                "Success", "Weather data loaded successfully.",
                parent=self.output_window
            )

        except (OSError, ValueError, csv.Error) as error:
            messagebox.showerror(
                "Load Error", str(error),
                parent=self.output_window
            )



ACCOUNT_FILE = Path.home() / "weather_accounts.json"

def load_accounts():
    try:
        with ACCOUNT_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}

def save_accounts():
    with ACCOUNT_FILE.open("w", encoding="utf-8") as file:
        json.dump(accounts, file, indent=4)

accounts = load_accounts()
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        600000
    ).hex()

def verify_password(password, account):
    hashed = hash_password(password, account["salt"])
    return hmac.compare_digest(hashed, account["password"])
def login():
    username = username_entry.get()
    password = password_entry.get()

    if username == "" or password == "":
        messagebox.showerror("Login Error", "Please enter a username and password.")
    elif username in accounts and verify_password(password, accounts[username]):
        messagebox.showinfo("Login", "Welcome, " + username + "!")
        open_weather_selection()
    else:
        messagebox.showerror("Login Error", "Incorrect username or password.")

def open_weather_selection():
    weather_window = tk.Toplevel(window)
    weather_window.title("Weather Data Analysis")
    weather_window.geometry("500x400")

    tk.Label(weather_window, text="Weather Data Analysis",
             font=("Arial", 20, "bold")).pack(pady=20)

    input_frame = tk.Frame(weather_window)
    input_frame.pack(pady=10)

    tk.Label(input_frame, text="Temperature (F):").grid(
        row=0, column=0, padx=10, pady=10, sticky="w")
    temperature_entry = tk.Entry(input_frame, justify="right")
    temperature_entry.grid(row=0, column=1)

    tk.Label(input_frame, text="Wind Speed (mph):").grid(
        row=1, column=0, padx=10, pady=10, sticky="w")
    wind_speed_entry = tk.Entry(input_frame, justify="right")
    wind_speed_entry.grid(row=1, column=1)

    tk.Label(input_frame, text="Dew Point (F):").grid(
        row=2, column=0, padx=10, pady=10, sticky="w")
    dew_point_entry = tk.Entry(input_frame, justify="right")
    dew_point_entry.grid(row=2, column=1)

    wind_chill_label = tk.Label(weather_window, text="Wind Chill: -- F")
    wind_chill_label.pack(pady=5)

    cloud_base_label = tk.Label(weather_window, text="Cloud Base: -- ft")
    cloud_base_label.pack(pady=5)

    output = None

    def compute_weather():
        nonlocal output

        try:
            temp = float(temperature_entry.get())
            ws = float(wind_speed_entry.get())
            dew_point = float(dew_point_entry.get())

            if not all(float("-inf") < x < float("inf")
                       for x in (temp, ws, dew_point)):
                raise ValueError("Enter finite numbers.")

            if ws < 0:
                raise ValueError("Wind speed cannot be negative.")

            if dew_point > temp:
                raise ValueError("Dew point cannot exceed temperature.")

            wc = None

            if temp <= 50 and ws > 3:
                wc = (35.74 + 0.6215 * temp
                      - 35.75 * ws**0.16
                      + 0.4275 * temp * ws**0.16)

                wind_chill_label.config(
                    text=f"Wind Chill: {wc:.2f} F")
            else:
                wind_chill_label.config(
                    text="Wind Chill: Not applicable")

            cloud_base = (temp - dew_point) / 4.4 * 1000

            cloud_base_label.config(
                text=f"Cloud Base: {cloud_base:,.2f} ft")

            if output is None:
                output = WeatherOutput(weather_window)
                output.output_window.protocol(
                    "WM_DELETE_WINDOW",
                    output.output_window.withdraw)

            output.append_data(temp, ws, dew_point,
                               wc, cloud_base)

            output.output_window.deiconify()
            output.output_window.lift()

        except ValueError as error:
            messagebox.showerror("Input Error", str(error),
                                 parent=weather_window)

        except tk.TclError as error:
            messagebox.showerror("Output Error", str(error),
                                 parent=weather_window)

    tk.Button(weather_window, text="Compute", width=15,
              command=compute_weather).pack(pady=10)



    def confirm_logout():
        if messagebox.askyesno("Confirm Logout",
                               "Are you sure you want to log out?"):
            weather_window.destroy()
            username_entry.delete(0, tk.END)
            password_entry.delete(0, tk.END)

    tk.Button(weather_window, text="Logout", width=15,
              command=confirm_logout).pack(pady=5)



def create_account():
    account_window = tk.Toplevel(window)
    account_window.title("Create Account")
    account_window.geometry("400x300")

    title = tk.Label(account_window, text="Create Account", font=("Arial", 18, "bold"))
    title.pack(pady=20)

    new_username_label = tk.Label(account_window, text="Username:")
    new_username_label.pack()

    new_username_entry = tk.Entry(account_window, width=30)
    new_username_entry.pack(pady=5)

    new_password_label = tk.Label(account_window, text="Password:")
    new_password_label.pack()

    new_password_entry = tk.Entry(account_window, width=30, show="*")
    new_password_entry.pack(pady=5)
    
    def save_account():
        username = new_username_entry.get()
        password = new_password_entry.get()

        if username == "" or password == "":
            messagebox.showerror("Error", "Please enter a username and password.")


        elif len(password) < 9:
            messagebox.showerror("Error", "Password must be at least 9 characters.")

        elif not any(c.isupper() for c in password):
            messagebox.showerror("Error", "Password must contain an uppercase letter.")
            
        elif not any(c.islower() for c in password):
            messagebox.showerror("Error", "Password must contain an lowercase letter.")
            
        elif not any(c.isdigit() for c in password):
            messagebox.showerror("Error", "Password must contain a number.")
            
        elif username in accounts:
            messagebox.showerror("Error", "Username already exists.")

        else:
            salt = secrets.token_hex(16)
            accounts[username] = {
                "salt": salt,
                "password": hash_password(password, salt)
            }
            save_accounts()
            messagebox.showinfo("Account Created", "Your account was created successfully.")

    create_button = tk.Button(account_window, text="Create", width=15, command=save_account)
    create_button.pack(pady=10)

def cancel():
    window.destroy()

window = tk.Tk()
window.title("Weather Data Login")
window.geometry("400x300")

title_label = tk.Label(window, text="Weather Data", font=("Arial", 20, "bold"))
title_label.pack(pady=20)

username_label = tk.Label(window, text="Username:")
username_label.pack()

username_entry = tk.Entry(window, width=30)
username_entry.pack(pady=5)

password_label = tk.Label(window, text="Password:")
password_label.pack()

password_entry = tk.Entry(window, width=30, show="*")
password_entry.pack(pady=5)
def toggle_password():
    if show_password_var.get():
        password_entry.config(show="")
    else:
        password_entry.config(show="*")

show_password_var = tk.BooleanVar()

show_password_checkbox = tk.Checkbutton(
    window,
    text="Show Password",
    variable=show_password_var,
    command=toggle_password
)
show_password_checkbox.pack(pady=5)
login_button = tk.Button(window, text="Login", width=15, command=login)
login_button.pack(pady=5)

create_button = tk.Button(window, text="Create Account", width=15, command=create_account)
create_button.pack(pady=5)

cancel_button = tk.Button(window, text="Cancel", width=15, command=cancel)
cancel_button.pack(pady=5)

window.mainloop()
