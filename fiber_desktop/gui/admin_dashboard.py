import customtkinter as ctk
from tkinter import messagebox, ttk
from api import client


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


def show_admin_dashboard(username):
    window = ctk.CTk()
    window.title(f"Admin Dashboard - {username}")
    
    window.after(100, lambda: window.state("zoomed"))

    sidebar = ctk.CTkFrame(window, width=200)
    sidebar.pack(side="left", fill="y", padx=10, pady=10)

    main_frame = ctk.CTkFrame(window)
    main_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    title_label = ctk.CTkLabel(sidebar, text=f"WELCOME {username}", font=ctk.CTkFont(size=18, weight="bold"))
    title_label.pack(pady=(20, 10))

    tab_names = ["Technicians", "Add Technician", "Nodes", "Add Node", "Fiber Lines","Logout"]
    tabs = {}

    def show_tab(tab_name):
        for name, frame in tabs.items():
            frame.pack_forget()
        tabs[tab_name].pack(fill="both", expand=True)

    for name in tab_names:
        btn = ctk.CTkButton(sidebar, text=name, command=lambda n=name: show_tab(n))
        btn.pack(pady=5, fill="x")

    # -------------------- Tab: View Technicians --------------------
    tech_tab = ctk.CTkFrame(main_frame)
    tabs["Technicians"] = tech_tab

    tech_tree = ctk.CTkScrollableFrame(tech_tab)
    tech_tree.pack(fill="both", expand=True)

    tree1 = ctk.CTkTextbox(tech_tree, height=300)
    tree1.pack(fill="both", expand=True)

    def load_users():
        tree1.delete("0.0", "end")
        try:
            users = client.get_users()
            for user in users:
                tree1.insert("end", f"{user['username']} - {user['role']}\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    load_users()

    # -------------------- Tab: Add Technician --------------------
    add_tech_tab = ctk.CTkFrame(main_frame)
    tabs["Add Technician"] = add_tech_tab

    ctk.CTkLabel(add_tech_tab, text="Username").pack(pady=5)
    new_username = ctk.CTkEntry(add_tech_tab)
    new_username.pack(pady=5)

    ctk.CTkLabel(add_tech_tab, text="Password").pack(pady=5)
    new_password = ctk.CTkEntry(add_tech_tab, show="*")
    new_password.pack(pady=5)

    ctk.CTkLabel(add_tech_tab, text="Role").pack(pady=5)
    role_entry = ctk.CTkComboBox(add_tech_tab, values=["technician"])
    role_entry.set("technician")
    role_entry.pack(pady=5)

    def add_user():
        try:
            client.add_user(new_username.get(), new_password.get(), role_entry.get())
            messagebox.showinfo("Success", "Technician added successfully")
            new_username.delete(0, "end")
            new_password.delete(0, "end")
            load_users()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    ctk.CTkButton(add_tech_tab, text="Add", command=add_user).pack(pady=10)

    # -------------------- Tab: View Nodes --------------------
    node_tab = ctk.CTkFrame(main_frame)
    tabs["Nodes"] = node_tab

    tree_frame = ctk.CTkFrame(node_tab)
    tree_frame.pack(fill="both", expand=True)

    columns = ("ID", "Name", "Type")
    node_table = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
    for col in columns:
        node_table.heading(col, text=col)
        node_table.column(col, anchor="center")
    node_table.pack(fill="both", expand=True)

    def load_nodes():
        for item in node_table.get_children():
            node_table.delete(item)
        try:
            nodes = client.get_nodes()
            for node in nodes:
                node_table.insert("", "end", values=(node["id"], node["name"], node["type"]))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_node():
        selected = node_table.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a node to delete.")
            return

        node_id = node_table.item(selected[0])["values"][0]
        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete node ID {node_id}?")
        if confirm:
            try:
                client.delete_node(node_id)
                messagebox.showinfo("Success", "Node deleted successfully.")
                load_nodes()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    ctk.CTkButton(node_tab, text="Delete Selected Node", command=delete_node).pack(pady=10)

    load_nodes()

    # -------------------- Tab: Add Node --------------------
    add_node_tab = ctk.CTkFrame(main_frame)
    tabs["Add Node"] = add_node_tab

    ctk.CTkLabel(add_node_tab, text="Node Name").pack(pady=5)
    node_name = ctk.CTkEntry(add_node_tab)
    node_name.pack(pady=5)

    ctk.CTkLabel(add_node_tab, text="Node Type").pack(pady=5)
    node_type = ctk.CTkComboBox(add_node_tab, values=["autocommutateur", "répartiteur", "chambre", "département"])
    node_type.pack(pady=5)

    def add_node():
        try:
            client.add_node(node_name.get(), node_type.get())
            messagebox.showinfo("Success", "Node added successfully")
            node_name.delete(0, "end")
            load_nodes()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    ctk.CTkButton(add_node_tab, text="Add Node", command=add_node).pack(pady=10)

    # -------------------- Tab: View Fiber Lines --------------------
    # -------------------- Tab: View Lines --------------------
    line_tab = ctk.CTkFrame(main_frame)
    tabs["Fiber Lines"] = line_tab

    tree_frame = ctk.CTkFrame(line_tab)
    tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

    line_tree = ttk.Treeview(tree_frame, columns=("ID", "From", "To", "Stages"), show="headings", selectmode="browse")
    line_tree.heading("ID", text="Line ID")
    line_tree.heading("From", text="From")
    line_tree.heading("To", text="To")
    line_tree.heading("Stages", text="Stages")

    line_tree.column("ID", width=80)
    line_tree.column("From", width=100)
    line_tree.column("To", width=100)
    line_tree.column("Stages", width=500)

    vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=line_tree.yview)
    hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=line_tree.xview)
    line_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    line_tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")

    tree_frame.grid_rowconfigure(0, weight=1)
    tree_frame.grid_columnconfigure(0, weight=1)

    def load_lines():
        for row in line_tree.get_children():
            line_tree.delete(row)
        try:
            for line in client.get_full_lines():
                stage_str = " -> ".join(map(str, line.get("stages", [])))
                line_tree.insert("", "end", values=(line.get("line_id"), line.get("from"), line.get("to"), stage_str))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load lines: {e}")

    load_lines()
    # -------------------- Tab: logout --------------------
    logout_tab = ctk.CTkFrame(main_frame)
    tabs["Logout"] = logout_tab
    def logout():
        confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if confirm:
            window.destroy()
            from gui.login import show_login_window
            show_login_window()  # This should bring you back to login.py UI

    ctk.CTkButton(logout_tab, text="Logout", command=logout).pack(pady=20)


    show_tab("Technicians")  # Default tab
    window.mainloop()
