
import customtkinter as ctk
import sqlite3
import os
from tkinter import messagebox

# ==============================
# APPLICATION SETTINGS
# ==============================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# ==============================
# DATABASE
# ==============================

class Database:

    def __init__(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(base_dir, "tasks.db")

        self.connection = sqlite3.connect(db_path)
        self.cursor = self.connection.cursor()

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                completed INTEGER DEFAULT 0
            )
        """)

        self.connection.commit()

    def add_task(self, name):
        self.cursor.execute(
            "INSERT INTO tasks (name) VALUES (?)",
            (name,)
        )
        self.connection.commit()

    def get_tasks(self):
        self.cursor.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        )
        return self.cursor.fetchall()

    def complete_task(self, task_id, completed):
        self.cursor.execute(
            "UPDATE tasks SET completed = ? WHERE id = ?",
            (completed, task_id)
        )
        self.connection.commit()

    def delete_task(self, task_id):
        self.cursor.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )
        self.connection.commit()

    def close(self):
        self.connection.close()


# ==============================
# MAIN APPLICATION
# ==============================

class TaskManager(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Personal Task Manager")
        self.geometry("1000x650")
        self.minsize(750, 500)

        self.db = Database()
        self.current_page = "Dashboard"

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.create_sidebar()

        self.content = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="transparent"
        )

        self.content.pack(
            side="right",
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        self.show_dashboard()

    # ==============================
    # SIDEBAR
    # ==============================

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=210,
            corner_radius=0
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="TASK MANAGER",
            font=("Arial", 21, "bold")
        ).pack(pady=(35, 40))

        self.nav_buttons = {}

        pages = [
            ("Dashboard", self.show_dashboard),
            ("My Tasks", self.show_tasks),
            ("Settings", self.show_settings)
        ]

        for name, command in pages:

            button = ctk.CTkButton(
                self.sidebar,
                text=name,
                height=42,
                anchor="w",
                fg_color="#2563EB",
                hover_color="#1D4ED8",
                text_color="#FFFFFF",
                font=("Arial", 14, "bold"),
                corner_radius=8,
                command=command
            )

            button.pack(
                padx=15,
                pady=8,
                fill="x"
            )

            self.nav_buttons[name] = button

        ctk.CTkLabel(
            self.sidebar,
            text="Personal Productivity",
            text_color="gray"
        ).pack(side="bottom", pady=20)

    # ==============================
    # NAVIGATION
    # ==============================

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def update_navigation(self, active_page):

        self.current_page = active_page

        for name, button in self.nav_buttons.items():

            if name == active_page:
                button.configure(
                    fg_color="#1D4ED8",
                    hover_color="#1E40AF",
                    text_color="#FFFFFF"
                )
            else:
                button.configure(
                    fg_color="#64748B",
                    hover_color="#475569",
                    text_color="#FFFFFF"
                )

    # ==============================
    # DASHBOARD
    # ==============================

    def show_dashboard(self):

        self.clear_content()
        self.update_navigation("Dashboard")

        tasks = self.db.get_tasks()

        total = len(tasks)
        completed = sum(task[2] for task in tasks)
        pending = total - completed

        ctk.CTkLabel(
            self.content,
            text="My Dashboard",
            font=("Arial", 30, "bold")
        ).pack(anchor="w", pady=(10, 5))

        ctk.CTkLabel(
            self.content,
            text="Welcome back! Here's your productivity overview.",
            text_color="gray"
        ).pack(anchor="w", pady=(0, 25))

        # Statistics cards

        stats_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        stats_frame.pack(fill="x", pady=10)

        self.create_stat_card(
            stats_frame, "Total Tasks", total, "#2563EB"
        )

        self.create_stat_card(
            stats_frame, "Completed", completed, "#16A34A"
        )

        self.create_stat_card(
            stats_frame, "Pending", pending, "#D97706"
        )

        # Progress

        ctk.CTkLabel(
            self.content,
            text="Overall Progress",
            font=("Arial", 19, "bold")
        ).pack(anchor="w", pady=(30, 10))

        percentage = (
            completed / total * 100 if total > 0 else 0
        )

        self.progress = ctk.CTkProgressBar(
            self.content,
            height=15
        )

        self.progress.pack(fill="x", pady=5)
        self.progress.set(percentage / 100)

        ctk.CTkLabel(
            self.content,
            text=f"{percentage:.0f}% completed",
            text_color="gray"
        ).pack(anchor="w", pady=5)

        # Recent tasks

        ctk.CTkLabel(
            self.content,
            text="Recent Tasks",
            font=("Arial", 19, "bold")
        ).pack(anchor="w", pady=(30, 10))

        recent_frame = ctk.CTkScrollableFrame(
            self.content,
            height=180
        )

        recent_frame.pack(fill="both", expand=True)

        if not tasks:
            ctk.CTkLabel(
                recent_frame,
                text="No tasks yet. Start by adding one!",
                text_color="gray"
            ).pack(pady=20)

        for task_id, name, status in tasks[:5]:

            status_text = (
                "Completed" if status else "Pending"
            )

            ctk.CTkLabel(
                recent_frame,
                text=f"{name}  •  {status_text}",
                anchor="w"
            ).pack(fill="x", padx=10, pady=8)

    def create_stat_card(self, parent, title, value, color):

        card = ctk.CTkFrame(
            parent,
            corner_radius=12
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            text_color="gray",
            font=("Arial", 14)
        ).pack(pady=(15, 5))

        ctk.CTkLabel(
            card,
            text=str(value),
            font=("Arial", 28, "bold"),
            text_color=color
        ).pack(pady=(5, 15))

    # ==============================
    # MY TASKS PAGE
    # ==============================

    def show_tasks(self):

        self.clear_content()
        self.update_navigation("My Tasks")

        ctk.CTkLabel(
            self.content,
            text="My Tasks",
            font=("Arial", 30, "bold")
        ).pack(anchor="w", pady=(10, 20))

        # Input field

        input_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        input_frame.pack(fill="x", pady=10)

        self.task_input = ctk.CTkEntry(
            input_frame,
            placeholder_text="Enter a new task...",
            height=42
        )

        self.task_input.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        self.task_input.bind(
            "<Return>",
            lambda event: self.add_task()
        )

        ctk.CTkButton(
            input_frame,
            text="+ Add Task",
            width=120,
            height=42,
            fg_color="#16A34A",
            hover_color="#15803D",
            text_color="#FFFFFF",
            font=("Arial", 13, "bold"),
            corner_radius=8,
            command=self.add_task
        ).pack(side="right")

        # Task statistics

        self.task_stats = ctk.CTkLabel(
            self.content,
            text="",
            text_color="gray"
        )

        self.task_stats.pack(anchor="w", pady=10)

        # Task list

        self.task_list = ctk.CTkScrollableFrame(
            self.content,
            label_text="Your Tasks"
        )

        self.task_list.pack(
            fill="both",
            expand=True,
            pady=10
        )

        self.refresh_tasks()

    # ==============================
    # ADD TASK
    # ==============================

    def add_task(self):

        name = self.task_input.get().strip()

        if not name:
            messagebox.showwarning(
                "Warning",
                "Please enter a task!"
            )
            return

        self.db.add_task(name)

        self.task_input.delete(0, "end")

        self.refresh_tasks()

    # ==============================
    # REFRESH TASKS
    # ==============================

    def refresh_tasks(self):

        for widget in self.task_list.winfo_children():
            widget.destroy()

        tasks = self.db.get_tasks()

        for task_id, name, completed in tasks:

            row = ctk.CTkFrame(
                self.task_list,
                corner_radius=10
            )

            row.pack(
                fill="x",
                pady=5,
                padx=5
            )

            checkbox = ctk.CTkCheckBox(
                row,
                text=name,
                command=lambda i=task_id: self.toggle_task(i)
            )

            checkbox.pack(
                side="left",
                padx=15,
                pady=15
            )

            if completed:
                checkbox.select()

            ctk.CTkButton(
                row,
                text="Delete",
                width=75,
                fg_color="#DC2626",
                hover_color="#B91C1C",
                text_color="#FFFFFF",
                font=("Arial", 12, "bold"),
                corner_radius=8,
                command=lambda i=task_id: self.delete_task(i)
            ).pack(
                side="right",
                padx=10
            )

        total = len(tasks)
        done = sum(task[2] for task in tasks)

        self.task_stats.configure(
            text=f"{total} total tasks  |  "
                 f"{done} completed  |  "
                 f"{total - done} pending"
        )

    # ==============================
    # COMPLETE TASK
    # ==============================

    def toggle_task(self, task_id):

        tasks = self.db.get_tasks()

        for task in tasks:

            if task[0] == task_id:

                new_status = 0 if task[2] else 1

                self.db.complete_task(
                    task_id,
                    new_status
                )

                break

        self.refresh_tasks()

    # ==============================
    # DELETE TASK
    # ==============================

    def delete_task(self, task_id):

        self.db.delete_task(task_id)
        self.refresh_tasks()

    # ==============================
    # SETTINGS
    # ==============================

    def show_settings(self):

        self.clear_content()
        self.update_navigation("Settings")

        ctk.CTkLabel(
            self.content,
            text="Settings",
            font=("Arial", 30, "bold")
        ).pack(anchor="w", pady=(10, 20))

        ctk.CTkLabel(
            self.content,
            text="Appearance",
            font=("Arial", 19, "bold")
        ).pack(anchor="w", pady=10)

        ctk.CTkLabel(
            self.content,
            text="Choose your preferred application theme:",
            text_color="gray"
        ).pack(anchor="w", pady=5)

        appearance = ctk.CTkOptionMenu(
            self.content,
            values=["Dark", "Light", "System"],
            command=ctk.set_appearance_mode,
            fg_color="#2563EB",
            button_color="#1D4ED8",
            button_hover_color="#1E40AF",
            text_color="#FFFFFF",
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color="#1F2937",
            dropdown_hover_color="#DBEAFE"
        )

        appearance.set("Dark")
        appearance.pack(anchor="w", pady=15)

        ctk.CTkLabel(
            self.content,
            text="Database",
            font=("Arial", 19, "bold")
        ).pack(anchor="w", pady=(30, 10))

        ctk.CTkLabel(
            self.content,
            text="Your tasks are stored locally in tasks.db.",
            text_color="gray"
        ).pack(anchor="w", pady=5)

    # ==============================
    # CLOSE APPLICATION
    # ==============================

    def on_close(self):

        self.db.close()
        self.destroy()


# ==============================
# RUN APPLICATION
# ==============================

if __name__ == "__main__":

    app = TaskManager()
    app.mainloop()
