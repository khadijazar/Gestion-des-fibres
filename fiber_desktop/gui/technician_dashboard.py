import customtkinter as ctk
from tkinter import messagebox, ttk
from api import client

def show_technician_dashboard(username):
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    window = ctk.CTk()
    window.title(f"Technician Dashboard - {username}")
    
    window.after(100, lambda: window.state("zoomed"))

    sidebar = ctk.CTkFrame(window, width=200)
    sidebar.pack(side="left", fill="y", padx=10, pady=10)

    main_frame = ctk.CTkFrame(window)
    main_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    title_label = ctk.CTkLabel(sidebar, text=f"WELCOME {username}", font=ctk.CTkFont(size=18, weight="bold"))
    title_label.pack(pady=(20, 10))

    tab_names = ["View Nodes", "View Lines", "Add Line", "Logout"]
    tabs = {}
    name_to_id = {}
    id_to_name = {}

    def show_tab(tab_name):
        for name, frame in tabs.items():
            frame.pack_forget()
        tabs[tab_name].pack(fill="both", expand=True)

    for name in tab_names:
        btn = ctk.CTkButton(sidebar, text=name, command=lambda n=name: show_tab(n))
        btn.pack(pady=5, fill="x")

    # -------------------- Tab: View Nodes --------------------
    node_tab = ctk.CTkFrame(main_frame)
    tabs["View Nodes"] = node_tab

    tree_frame = ctk.CTkFrame(node_tab)
    tree_frame.pack(fill="both", expand=True)

    columns = ("ID", "Name", "Type")
    node_table = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
    for col in columns:
        node_table.heading(col, text=col)
        node_table.column(col, anchor="center")
    node_table.pack(fill="both", expand=True)

    def load_nodes():
        name_to_id.clear()
        id_to_name.clear()
        for item in node_table.get_children():
            node_table.delete(item)
        try:
            nodes = client.get_nodes()
            for node in nodes:
                node_table.insert("", "end", values=(node["id"], node["name"], node["type"]))
                name_to_id[node["name"]] = node["id"]
                id_to_name[node["id"]] = node["name"]
        except Exception as e:
            messagebox.showerror("Error", str(e))

    load_nodes()

    # -------------------- Tab: View Lines --------------------
    line_tab = ctk.CTkFrame(main_frame)
    tabs["View Lines"] = line_tab

    tree_frame = ctk.CTkFrame(line_tab)
    tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

    line_tree = ttk.Treeview(
        tree_frame,
        columns=("ID", "From", "To", "Stages"),
        show="headings",
        selectmode="browse"
    )

    line_tree.heading("ID", text="ID")
    line_tree.heading("From", text="From")
    line_tree.heading("To", text="To")
    line_tree.heading("Stages", text="Stages")

    line_tree.column("ID", width=100, anchor="center")
    line_tree.column("From", width=150, anchor="center")
    line_tree.column("To", width=150, anchor="center")
    line_tree.column("Stages", width=600, anchor="w")  # Wide column to enable scrolling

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
                from_name = id_to_name.get(line.get("from"), str(line.get("from")))
                to_name = id_to_name.get(line.get("to"), str(line.get("to")))
                stage_names = [id_to_name.get(s, str(s)) for s in line.get("stages", [])]
                stage_str = " -> ".join(stage_names)
                line_tree.insert("", "end", values=(line.get("line_id"), from_name, to_name, stage_str))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load lines: {e}")

    def delete_selected_line():
        selected = line_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a line to delete.")
            return
        line_id = line_tree.item(selected[0])["values"][0]
        confirm = messagebox.askyesno("Confirm", f"Delete line ID {line_id}?")
        if confirm:
            try:
                client.delete_line(line_id)
                load_lines()
                messagebox.showinfo("Success", "Line deleted.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    button_frame = ctk.CTkFrame(line_tab)
    button_frame.pack(pady=10)
    ctk.CTkButton(button_frame, text="Delete Line", command=delete_selected_line).pack(side="left", padx=10)

    load_lines()

    # -------------------- Tab: Add Line --------------------
    add_line_tab = ctk.CTkFrame(main_frame)
    tabs["Add Line"] = add_line_tab

    form_frame = ctk.CTkFrame(add_line_tab)
    form_frame.pack(fill="both", expand=True, padx=20, pady=20)

    try:
        node_list = client.get_nodes()
        node_names = [node["name"] for node in node_list]
        name_to_id = {node["name"]: node["id"] for node in node_list}
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load nodes: {e}")
        node_names = []
        name_to_id = {}

    line_name = ctk.CTkEntry(form_frame)
    from_node_dropdown = ctk.CTkComboBox(form_frame, values=node_names)
    to_node_dropdown = ctk.CTkComboBox(form_frame, values=node_names)

    ctk.CTkLabel(form_frame, text="Line Name").pack(anchor="w", pady=(10, 0))
    line_name.pack(fill="x", padx=5)

    ctk.CTkLabel(form_frame, text="From Node").pack(anchor="w", pady=(10, 0))
    from_node_dropdown.pack(fill="x", padx=5)

    ctk.CTkLabel(form_frame, text="To Node").pack(anchor="w", pady=(10, 0))
    to_node_dropdown.pack(fill="x", padx=5)

    ctk.CTkLabel(form_frame, text="Add Stages").pack(anchor="w", pady=(15, 0))
    stage_entry_frame = ctk.CTkFrame(form_frame)
    stage_entry_frame.pack(fill="x", pady=(5, 10))

    stage_entry = ctk.CTkEntry(stage_entry_frame)
    stage_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

    stage_list = []

    def refresh_stage_list():
        for widget in scrollable_stage_frame.winfo_children():
            widget.destroy()
        for i, stage_name in enumerate(stage_list):
            frame = ctk.CTkFrame(scrollable_stage_frame)
            frame.pack(fill="x", pady=2, padx=5)
            label = ctk.CTkLabel(frame, text=stage_name)
            label.pack(side="left", fill="x", expand=True)
            def remove_stage(index=i):
                stage_list.pop(index)
                refresh_stage_list()
            remove_btn = ctk.CTkButton(frame, text="Remove", width=80, command=remove_stage)
            remove_btn.pack(side="right", padx=5)

    def add_stage():
        name = stage_entry.get().strip()
        if name and name in name_to_id:
            if name in stage_list:
                messagebox.showwarning("Duplicate", f"{name} is already in stages.")
            else:
                stage_list.append(name)
                refresh_stage_list()
                stage_entry.delete(0, "end")
        else:
            messagebox.showerror("Invalid", "Please enter a valid node name.")

    ctk.CTkButton(stage_entry_frame, text="Add", width=80, command=add_stage).pack(side="right")

    scrollable_stage_frame = ctk.CTkScrollableFrame(form_frame, height=150)
    scrollable_stage_frame.pack(fill="both", expand=True, padx=5, pady=(5, 10))

    def add_line():
        try:
            from_name = from_node_dropdown.get().strip()
            to_name = to_node_dropdown.get().strip()
            if from_name not in name_to_id or to_name not in name_to_id:
                raise ValueError("Invalid 'from' or 'to' node.")
            stage_ids = [name_to_id[s] for s in stage_list if s in name_to_id]
            client.add_line(
                name=line_name.get(),
                from_node=name_to_id[from_name],
                to_node=name_to_id[to_name],
                stages=stage_ids,
            )
            messagebox.showinfo("Success", "Line added.")
            line_name.delete(0, "end")
            from_node_dropdown.set("")
            to_node_dropdown.set("")
            stage_list.clear()
            refresh_stage_list()
            load_lines()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    ctk.CTkButton(form_frame, text="Add Line", command=add_line).pack(pady=20)

    # -------------------- Tab: Logout --------------------
    def logout():
        confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if confirm:
            window.destroy()
            from gui.login import show_login_window
            show_login_window()

    tabs["Logout"] = ctk.CTkFrame(main_frame)
    ctk.CTkButton(tabs["Logout"], text="Logout", command=logout).pack(pady=20)

    show_tab("View Nodes")
    window.mainloop()

