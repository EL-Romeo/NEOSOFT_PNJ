import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox
from db import init_db, get_connection
from datetime import datetime
from tkcalendar import DateEntry

class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Penjualan - Prototype")
        self.geometry('900x600')

        init_db()

        # Tab view
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill='both', expand=True, padx=12, pady=12)
        self.tabview.add("Penjualan")
        self.tabview.add("Barang Masuk")
        self.tabview.add("Pengelolaan Barang")
        self.tabview.add("Setting")

        self._build_sales_tab()
        self._build_incoming_tab()
        self._build_items_tab()
        self._build_settings_tab()

    def _build_sales_tab(self):
        frame = self.tabview.tab("Penjualan")
        header = ctk.CTkFrame(frame)
        header.pack(fill='x', padx=8, pady=(6,0))
        new_btn = ctk.CTkButton(header, text='Pembelian Baru', command=self._show_new_sale_popup, width=160, corner_radius=8)
        new_btn.pack(side='left', padx=8, pady=6)
        # create nested tabs: Histori, Laporan
        sub_tabs = ctk.CTkTabview(frame)
        sub_tabs.pack(fill='both', expand=True, padx=8, pady=8)
        sub_tabs.add("Histori")
        sub_tabs.add("Laporan")
        self._build_sale_history_tab(sub_tabs.tab("Histori"))
        self._build_sales_report_tab(sub_tabs.tab("Laporan"))

    def _show_new_sale_popup(self):
        # if hasattr(self, 'sale_popup') and self.sale_popup.winfo_exists():
        #     self.sale_popup.focus()
        #     return

        # Use a standard Toplevel to avoid conflicts with tkcalendar
        self.sale_popup = tk.Toplevel(self)
        self.sale_popup.title('Pembelian Baru')
        self.sale_popup.geometry('900x650')

        # Set background color to match customtkinter theme
        bg_color = self._apply_appearance_mode(ctk.ThemeManager.theme["CTkFrame"]["fg_color"])
        self.sale_popup.configure(bg=bg_color)

        # Create a main CTkFrame to hold all content
        main_frame = ctk.CTkFrame(self.sale_popup, fg_color="transparent")
        main_frame.pack(fill='both', expand=True)

        main_frame.grid_columnconfigure(0, weight=1) # Left frame
        main_frame.grid_columnconfigure(1, weight=1) # Right frame
        main_frame.grid_rowconfigure(0, weight=1)

        self.cart = {}

        # Left frame for item list
        left_frame = ctk.CTkFrame(main_frame)
        left_frame.grid(row=0, column=0, padx=8, pady=8, sticky='nsew')
        left_frame.grid_rowconfigure(0, weight=1)
        left_frame.grid_columnconfigure(0, weight=1)
        
        # Right frame for cart and customer info
        right_frame = ctk.CTkFrame(main_frame)
        right_frame.grid(row=0, column=1, padx=8, pady=8, sticky='nsew')
        right_frame.grid_rowconfigure(1, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        # Top right frame for controls and customer info
        right_top_frame = ctk.CTkFrame(right_frame)
        right_top_frame.grid(row=0, column=0, sticky='new', padx=8, pady=8)
        
        # Bottom right frame for cart
        right_bottom_frame = ctk.CTkFrame(right_frame)
        right_bottom_frame.grid(row=1, column=0, sticky='nsew', padx=8, pady=8)
        right_bottom_frame.grid_columnconfigure(0, weight=1)
        right_bottom_frame.grid_rowconfigure(0, weight=1)

        # --- Left Frame Content ---
        # Items list
        cols = ("name","quantity","warehouse") # Simplified columns
        items_tree = ttk.Treeview(left_frame, columns=cols, show='headings', height=15)
        for c in cols:
            items_tree.heading(c, text=c.capitalize())
            items_tree.column(c, anchor='center', width=70)
        items_tree.pack(side='left', fill='both', expand=True)
        vsb = ttk.Scrollbar(left_frame, orient='vertical', command=items_tree.yview)
        items_tree.configure(yscroll=vsb.set)
        vsb.pack(side='right', fill='y')

        # --- Top Right Frame Content ---
        # Customer Info
        info_frame = ctk.CTkFrame(right_top_frame)
        info_frame.pack(fill='x', expand=True, pady=4)
        
        info_frame.grid_columnconfigure(1, weight=1)
        
        lbl_cust = ctk.CTkLabel(info_frame, text='Pelanggan')
        lbl_cust.grid(row=0, column=0, padx=4, pady=4, sticky='w')
        ent_cust = ctk.CTkEntry(info_frame, placeholder_text='Nama pelanggan')
        ent_cust.grid(row=0, column=1, padx=4, pady=4, sticky='ew')
        
        lbl_sales = ctk.CTkLabel(info_frame, text='Sales')
        lbl_sales.grid(row=1, column=0, padx=4, pady=4, sticky='w')
        ent_sales = ctk.CTkEntry(info_frame, placeholder_text='Nama sales')
        ent_sales.grid(row=1, column=1, padx=4, pady=4, sticky='ew')

        lbl_date = ctk.CTkLabel(info_frame, text='Tanggal')
        lbl_date.grid(row=2, column=0, padx=4, pady=4, sticky='w')
        
        date_frame = ctk.CTkFrame(info_frame)
        date_frame.grid(row=2, column=1, padx=4, pady=4, sticky='ew')
        date_frame.grid_columnconfigure(0, weight=1)
        
        ent_date = ctk.CTkEntry(date_frame, placeholder_text='DD Bulan YYYY')
        ent_date.insert(0, datetime.now().strftime('%d %B %Y'))
        ent_date.grid(row=0, column=0, sticky='ew')

        date_btn = ctk.CTkButton(date_frame, text='...', width=30, command=lambda: self._select_date(ent_date))
        date_btn.grid(row=0, column=1, padx=(4,0))
        
        lbl_note = ctk.CTkLabel(info_frame, text='Keterangan')
        lbl_note.grid(row=3, column=0, padx=4, pady=4, sticky='w')
        ent_note = ctk.CTkEntry(info_frame, placeholder_text='(opsional)')
        ent_note.grid(row=3, column=1, padx=4, pady=4, sticky='ew')
        
        lbl_pay = ctk.CTkLabel(info_frame, text='Pembayaran')
        lbl_pay.grid(row=4, column=0, padx=4, pady=4, sticky='w')
        pay_menu = ctk.CTkOptionMenu(info_frame, values=['Tunai', 'Bon'])
        pay_menu.set('Tunai')
        pay_menu.grid(row=4, column=1, padx=4, pady=4, sticky='ew')
        
        # Controls to add to cart
        ctrl = ctk.CTkFrame(right_top_frame)
        ctrl.pack(fill='x', expand=True, pady=10)
        ctrl.grid_columnconfigure(0, weight=1)
        
        qty_var = ctk.CTkEntry(ctrl, placeholder_text='Jumlah')
        qty_var.grid(row=0, column=0, padx=4, pady=4, sticky='ew')
        
        ent_discount_rp = ctk.CTkEntry(ctrl, placeholder_text='Diskon (Rp)')
        ent_discount_rp.grid(row=1, column=0, padx=4, pady=4, sticky='ew')
        
        ent_discount_percent = ctk.CTkEntry(ctrl, placeholder_text='Diskon (%)')
        ent_discount_percent.grid(row=1, column=1, padx=4, pady=4, sticky='ew')

        add_btn = ctk.CTkButton(ctrl, text='Tambah ke Keranjang', command=lambda: self._add_to_cart(items_tree, qty_var, cart_tree, total_label, ent_discount_rp, ent_discount_percent), corner_radius=8)
        add_btn.grid(row=0, column=1, rowspan=2, padx=4, pady=4, sticky='ns')

        # --- Bottom Right Frame Content ---
        # Cart
        cart_cols = ("id", "name", "qty", "price", "discount", "subtotal")
        cart_tree = ttk.Treeview(right_bottom_frame, columns=cart_cols, show='headings', height=5)
        for c in cart_cols:
            cart_tree.heading(c, text=c.capitalize())
            cart_tree.column(c, anchor='center', width=60)
        cart_tree.grid(row=0, column=0, sticky='nsew')
        
        cart_btns = ctk.CTkFrame(right_bottom_frame)
        cart_btns.grid(row=1, column=0, sticky='ew', pady=8)
        cart_btns.grid_columnconfigure(1, weight=1)
        
        rem_btn = ctk.CTkButton(cart_btns, text='Hapus Item', command=lambda: self._remove_from_cart(cart_tree, total_label), width=120, corner_radius=8)
        rem_btn.grid(row=0, column=0, padx=8)

        total_label = ctk.CTkLabel(cart_btns, text='Total: Rp 0', font=('Arial', 16, 'bold'))
        total_label.grid(row=0, column=1, padx=8, sticky='e')

        checkout_btn = ctk.CTkButton(cart_btns, text='Checkout', command=lambda: self._checkout(self.sale_popup, ent_cust, ent_date, ent_sales, ent_note, pay_menu), width=140, corner_radius=8)
        checkout_btn.grid(row=0, column=2, padx=8)
        
        # Calling _load_items_into_tree with the updated items_tree
        self._load_items_into_tree(items_tree)

    def _select_date(self, target_entry):
        top = ctk.CTkToplevel(self)
        top.title('Pilih Tanggal')
        
        cal = Calendar(top, selectmode='day',
                       year=datetime.now().year, month=datetime.now().month,
                       day=datetime.now().day)
        cal.pack(pady=20)

        def confirm_date():
            selected_date = cal.get_date()
            target_entry.delete(0, 'end')
            target_entry.insert(0, selected_date.strftime('%d %B %Y'))
            top.destroy()

        ok_btn = ctk.CTkButton(top, text="Confirm", command=confirm_date)
        ok_btn.pack(pady=10)

    def _load_items_into_tree(self, tree):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('SELECT name, quantity, warehouse_id FROM items ORDER BY id')
        rows = cur.fetchall()
        conn.close()
        for i in tree.get_children():
            tree.delete(i)
        for row in rows:
            tree.insert('', 'end', values=row)

    def _add_to_cart(self, items_tree, qty_var, cart_tree, total_label, ent_discount_rp, ent_discount_percent):
        sel = items_tree.selection()
        if not sel:
            messagebox.showwarning('Pilih Item', 'Pilih item dari daftar.')
            return
        try:
            qty = int(qty_var.get().strip())
        except Exception:
            messagebox.showwarning('Jumlah Salah', 'Masukkan jumlah valid.')
            return

        item_name = items_tree.item(sel[0])['values'][0]
        
        # Fetch full item details from DB as the tree is simplified
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name, sku, quantity, price FROM items WHERE name = ?", (item_name,))
        item_data = cur.fetchone()
        conn.close()

        if not item_data:
            messagebox.showerror('Error', f'Item "{item_name}" tidak ditemukan di database.')
            return
            
        item_id, name, sku, stock, price = item_data

        if qty <= 0:
            messagebox.showwarning('Jumlah Salah', 'Jumlah harus > 0')
            return
        if qty > int(stock):
            messagebox.showwarning('Stok Kurang', 'Jumlah melebihi stok tersedia')
            return

        # Handle discounts
        discount_rp = 0.0
        discount_percent_val = 0.0
        
        try:
            discount_percent_str = ent_discount_percent.get().strip()
            if discount_percent_str:
                discount_percent_val = float(discount_percent_str)
                discount_rp = price * (discount_percent_val / 100.0)
            else:
                discount_rp_str = ent_discount_rp.get().strip()
                if discount_rp_str:
                    discount_rp = float(discount_rp_str)
        except ValueError:
            messagebox.showwarning('Diskon Salah', 'Masukkan nilai diskon yang valid.')
            return

        final_price_per_item = price - discount_rp
        if final_price_per_item < 0:
            final_price_per_item = 0

        # Add to cart
        if item_id in self.cart:
            # Note: This logic might need refinement for handling discounts on existing items
            self.cart[item_id]['qty'] += qty
        else:
            self.cart[item_id] = {
                'id': item_id, 
                'name': name, 
                'price': float(price), 
                'qty': qty,
                'discount_per_item': discount_rp,
                'final_price_per_item': final_price_per_item
            }
        self._refresh_cart(cart_tree, total_label)
        
        # Clear discount fields
        qty_var.delete(0, 'end')
        ent_discount_rp.delete(0, 'end')
        ent_discount_percent.delete(0, 'end')

    def _refresh_cart(self, cart_tree, total_label):
        for i in cart_tree.get_children():
            cart_tree.delete(i)
        total = 0.0
        for it in self.cart.values():
            subtotal = it['qty'] * it['final_price_per_item']
            total += subtotal
            cart_tree.insert('', 'end', values=(it['id'], it['name'], it['qty'], it['price'], round(it['discount_per_item'],2), round(subtotal,2)))
        total_label.configure(text=f'Total: Rp {round(total,2)}')

    def _remove_from_cart(self, cart_tree, total_label):
        sel = cart_tree.selection()
        if not sel:
            return
        item = cart_tree.item(sel[0])['values']
        item_id = item[0]
        if item_id in self.cart:
            del self.cart[item_id]
        self._refresh_cart(cart_tree, total_label)

    def _checkout(self, parent_win, ent_cust, cal, ent_sales, ent_note, pay_menu):
        if not self.cart:
            messagebox.showwarning('Keranjang Kosong', 'Tidak ada item di keranjang.')
            return

        customer = ent_cust.get().strip()
        date_str = cal.get_date().isoformat() # Get date from DateEntry
        sales_person = ent_sales.get().strip()
        note = ent_note.get().strip()
        payment_type = pay_menu.get()

        if not customer or not sales_person:
            messagebox.showwarning('Data Tidak Lengkap', 'Masukkan nama pelanggan dan sales.')
            return
            
        # simple date validation
        try:
            created_at = datetime.fromisoformat(date_str).isoformat()
        except Exception:
            # fallback to today
            created_at = datetime.now().isoformat()
            
        total = sum(it['qty'] * it['final_price_per_item'] for it in self.cart.values())
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('INSERT INTO sales (created_at, total) VALUES (?, ?)', (created_at, total))
        sale_id = cur.lastrowid
        for it in self.cart.values():
            cur.execute('INSERT INTO sale_items (sale_id, item_id, qty, price) VALUES (?, ?, ?, ?)',
                        (sale_id, it['id'], it['qty'], it['final_price_per_item']))
            cur.execute('UPDATE items SET quantity = quantity - ? WHERE id = ?', (it['qty'], it['id']))
            cur.execute('INSERT INTO stock_transactions (item_id, change, note, created_at) VALUES (?, ?, ?, ?)',
                        (it['id'], -it['qty'], f'Sale #{sale_id}', datetime.now().isoformat()))
        # insert meta
        cur.execute('INSERT INTO sale_meta (sale_id, customer, sales, note, payment_type) VALUES (?, ?, ?, ?, ?)',
                    (sale_id, customer, sales_person, note, payment_type))
        conn.commit()
        conn.close()
        messagebox.showinfo('Sukses', f'Terjual. ID penjualan: {sale_id}')
        parent_win.destroy()
        self.cart = {}
        self._load_items()
        try:
            self._load_sale_history()
        except Exception:
            pass

    def _build_sale_history_tab(self, frame):
        top = ctk.CTkFrame(frame)
        top.pack(fill='both', expand=True, padx=8, pady=8)
        cols = ("id","created_at","total")
        self.history_tree = ttk.Treeview(top, columns=cols, show='headings')
        for c in cols:
            self.history_tree.heading(c, text=c.capitalize())
            self.history_tree.column(c, anchor='center')
        self.history_tree.pack(fill='both', expand=True)
        btns = ctk.CTkFrame(frame)
        btns.pack(fill='x', padx=8, pady=6)
        view_btn = ctk.CTkButton(btns, text='Lihat Detail', command=self._view_sale, width=140, corner_radius=8)
        view_btn.pack(side='left', padx=8, pady=6)
        refresh_btn = ctk.CTkButton(btns, text='Refresh', command=self._load_sale_history, width=140, corner_radius=8)
        refresh_btn.pack(side='right', padx=8, pady=6)
        self._load_sale_history()

    def _load_sale_history(self):
        for i in self.history_tree.get_children():
            self.history_tree.delete(i)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('SELECT id, created_at, total FROM sales ORDER BY id DESC')
        rows = cur.fetchall()
        conn.close()
        for r in rows:
            self.history_tree.insert('', 'end', values=r)

    def _view_sale(self):
        sel = self.history_tree.selection()
        if not sel:
            return
        sale = self.history_tree.item(sel[0])['values']
        sale_id = sale[0]
        win = tk.Toplevel(self)
        win.title(f'Detail Penjualan #{sale_id}')
        cols = ("item_name","qty","price")
        tree = ttk.Treeview(win, columns=cols, show='headings')
        for c in cols:
            tree.heading(c, text=c.capitalize())
            tree.column(c, anchor='center')
        tree.pack(fill='both', expand=True)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('SELECT si.qty, si.price, i.name FROM sale_items si JOIN items i ON si.item_id = i.id WHERE si.sale_id = ?', (sale_id,))
        for qty, price, name in cur.fetchall():
            tree.insert('', 'end', values=(name, qty, price))
        conn.close()

    def _build_sales_report_tab(self, frame):
        frm = ctk.CTkFrame(frame)
        frm.pack(fill='both', expand=True, padx=8, pady=8)
        lbl1 = ctk.CTkLabel(frm, text='Filter tanggal (YYYY-MM-DD)')
        lbl1.pack(pady=4)
        entry_frame = ctk.CTkFrame(frm)
        entry_frame.pack(pady=4)
        self.r_start = ctk.CTkEntry(entry_frame, placeholder_text='Mulai (YYYY-MM-DD)')
        self.r_end = ctk.CTkEntry(entry_frame, placeholder_text='Akhir (YYYY-MM-DD)')
        self.r_start.pack(side='left', padx=4)
        self.r_end.pack(side='left', padx=4)
        gen_btn = ctk.CTkButton(frm, text='Generate', command=self._generate_report, width=140, corner_radius=8)
        gen_btn.pack(pady=8, anchor='center')
        self.report_text = tk.Text(frm, height=10)
        self.report_text.pack(fill='both', expand=True)

    def _generate_report(self):
        start = self.r_start.get().strip()
        end = self.r_end.get().strip()
        if not start or not end:
            messagebox.showwarning('Input Salah', 'Masukkan tanggal mulai dan akhir (YYYY-MM-DD).')
            return
        start_iso = start + 'T00:00:00'
        end_iso = end + 'T23:59:59'
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('SELECT COUNT(*), COALESCE(SUM(total),0) FROM sales WHERE created_at BETWEEN ? AND ?', (start_iso, end_iso))
        cnt, total = cur.fetchone()
        cur.execute('SELECT id, created_at, total FROM sales WHERE created_at BETWEEN ? AND ? ORDER BY created_at', (start_iso, end_iso))
        rows = cur.fetchall()
        conn.close()
        self.report_text.delete('1.0', 'end')
        self.report_text.insert('end', f'Transaksi: {cnt}\nTotal: {total}\n\n')
        for r in rows:
            self.report_text.insert('end', f'ID: {r[0]} | {r[1]} | Total: {r[2]}\n')

    def _build_incoming_tab(self):
        frame = self.tabview.tab("Barang Masuk")
        form = ctk.CTkFrame(frame)
        form.pack(pady=20, padx=20, fill='x')

        self.in_name = ctk.CTkEntry(form, placeholder_text='Nama')
        self.in_sku = ctk.CTkEntry(form, placeholder_text='SKU')
        self.in_qty = ctk.CTkEntry(form, placeholder_text='Jumlah')
        self.in_name.pack(pady=6, fill='x')
        self.in_sku.pack(pady=6, fill='x')
        self.in_qty.pack(pady=6, fill='x')

        btn = ctk.CTkButton(form, text='Terima Barang', command=self._handle_receive, width=180, corner_radius=8)
        btn.pack(pady=12, anchor='center')

    def _build_items_tab(self):
        frame = self.tabview.tab("Pengelolaan Barang")
        top = ctk.CTkFrame(frame)
        top.pack(fill='both', expand=True, padx=8, pady=8)

        cols = ("id","name","sku","quantity","price")
        self.tree = ttk.Treeview(top, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c.capitalize())
            self.tree.column(c, anchor='center')
        vsb = ttk.Scrollbar(top, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscroll=vsb.set)
        self.tree.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')

        btns = ctk.CTkFrame(frame)
        btns.pack(fill='x', padx=8, pady=4)
        refresh = ctk.CTkButton(btns, text='Refresh', command=self._load_items, width=120, corner_radius=8)
        refresh.pack(side='left', padx=8, pady=6)

        self._load_items()

    def _build_settings_tab(self):
        frame = self.tabview.tab("Setting")
        lbl = ctk.CTkLabel(frame, text='Pengelolaan user dan gudang - (placeholder)')
        lbl.pack(pady=10)

    def _handle_receive(self):
        name = self.in_name.get().strip()
        sku = self.in_sku.get().strip()
        try:
            qty = int(self.in_qty.get().strip())
        except Exception:
            qty = 0
        if not name or not sku or qty <= 0:
            messagebox.showwarning('Input Salah', 'Masukkan nama, SKU, dan jumlah valid.')
            return
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id FROM items WHERE sku = ?", (sku,))
        row = cur.fetchone()
        if row:
            cur.execute("UPDATE items SET quantity = quantity + ? WHERE id = ?", (qty, row[0]))
        else:
            cur.execute("INSERT INTO items (name, sku, price, warehouse_id, quantity) VALUES (?, ?, ?, ?, ?)",
                        (name, sku, 0.0, 1, qty))
        conn.commit()
        conn.close()
        self.in_name.delete(0, 'end')
        self.in_sku.delete(0, 'end')
        self.in_qty.delete(0, 'end')
        self._load_items()

    def _load_items(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('SELECT id, name, sku, quantity, price FROM items ORDER BY id')
        rows = cur.fetchall()
        conn.close()
        # populate Pengelolaan Barang tree if present
        try:
            if hasattr(self, 'tree') and self.tree is not None:
                for i in self.tree.get_children():
                    self.tree.delete(i)
                for row in rows:
                    self.tree.insert('', 'end', values=row)
        except Exception:
            pass

if __name__ == '__main__':
    ctk.set_appearance_mode('System')
    try:
        app = MainApp()
        app.mainloop()
    except Exception as e:
        import traceback
        traceback.print_exc()
        with open('error_log.txt', 'w', encoding='utf8') as f:
            traceback.print_exc(file=f)
        # re-raise so running in console shows the error
        raise


    def _load_items_into_tree(self, tree):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('SELECT name, quantity, warehouse_id FROM items ORDER BY id')
        rows = cur.fetchall()
        conn.close()
        for i in tree.get_children():
            tree.delete(i)
        for row in rows:
            tree.insert('', 'end', values=row)

    def _add_to_cart(self, items_tree, qty_var, cart_tree, total_label, ent_discount_rp, ent_discount_percent):
        sel = items_tree.selection()
        if not sel:
            messagebox.showwarning('Pilih Item', 'Pilih item dari daftar.')
            return
        try:
            qty = int(qty_var.get().strip())
        except Exception:
            messagebox.showwarning('Jumlah Salah', 'Masukkan jumlah valid.')
            return

        item_name = items_tree.item(sel[0])['values'][0]
        
        # Fetch full item details from DB as the tree is simplified
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name, sku, quantity, price FROM items WHERE name = ?", (item_name,))
        item_data = cur.fetchone()
        conn.close()

        if not item_data:
            messagebox.showerror('Error', f'Item "{item_name}" tidak ditemukan di database.')
            return
            
        item_id, name, sku, stock, price = item_data

        if qty <= 0:
            messagebox.showwarning('Jumlah Salah', 'Jumlah harus > 0')
            return
        if qty > int(stock):
            messagebox.showwarning('Stok Kurang', 'Jumlah melebihi stok tersedia')
            return

        # Handle discounts
        discount_rp = 0.0
        discount_percent_val = 0.0
        
        try:
            discount_percent_str = ent_discount_percent.get().strip()
            if discount_percent_str:
                discount_percent_val = float(discount_percent_str)
                discount_rp = price * (discount_percent_val / 100.0)
            else:
                discount_rp_str = ent_discount_rp.get().strip()
                if discount_rp_str:
                    discount_rp = float(discount_rp_str)
        except ValueError:
            messagebox.showwarning('Diskon Salah', 'Masukkan nilai diskon yang valid.')
            return

        final_price_per_item = price - discount_rp
        if final_price_per_item < 0:
            final_price_per_item = 0

        # Add to cart
        if item_id in self.cart:
            # Note: This logic might need refinement for handling discounts on existing items
            self.cart[item_id]['qty'] += qty
        else:
            self.cart[item_id] = {
                'id': item_id, 
                'name': name, 
                'price': float(price), 
                'qty': qty,
                'discount_per_item': discount_rp,
                'final_price_per_item': final_price_per_item
            }
        self._refresh_cart(cart_tree, total_label)
        
        # Clear discount fields
        ent_discount_rp.delete(0, 'end')
        ent_discount_percent.delete(0, 'end')

    def _refresh_cart(self, cart_tree, total_label):
        for i in cart_tree.get_children():
            cart_tree.delete(i)
        total = 0.0
        for it in self.cart.values():
            subtotal = it['qty'] * it['final_price_per_item']
            total += subtotal
            cart_tree.insert('', 'end', values=(it['id'], it['name'], it['qty'], it['price'], round(it['discount_per_item'],2), round(subtotal,2)))
        total_label.configure(text=f'Total: Rp {round(total,2)}')

    def _remove_from_cart(self, cart_tree, total_label):
        sel = cart_tree.selection()
        if not sel:
            return
        item = cart_tree.item(sel[0])['values']
        item_id = item[0]
        if item_id in self.cart:
            del self.cart[item_id]
        self._refresh_cart(cart_tree, total_label)

    def _checkout(self, parent_win, ent_cust, cal, ent_sales, ent_note, pay_menu):
        if not self.cart:
            messagebox.showwarning('Keranjang Kosong', 'Tidak ada item di keranjang.')
            return

        customer = ent_cust.get().strip()
        date_str = cal.get_date().isoformat() # Get date from DateEntry
        sales_person = ent_sales.get().strip()
        note = ent_note.get().strip()
        payment_type = pay_menu.get()

        if not customer or not sales_person:
            messagebox.showwarning('Data Tidak Lengkap', 'Masukkan nama pelanggan dan sales.')
            return
            
        # simple date validation
        try:
            created_at = datetime.fromisoformat(date_str).isoformat()
        except Exception:
            # fallback to today
            created_at = datetime.now().isoformat()
            
        total = sum(it['qty'] * it['final_price_per_item'] for it in self.cart.values())
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('INSERT INTO sales (created_at, total) VALUES (?, ?)', (created_at, total))
        sale_id = cur.lastrowid
        for it in self.cart.values():
            cur.execute('INSERT INTO sale_items (sale_id, item_id, qty, price) VALUES (?, ?, ?, ?)',
                        (sale_id, it['id'], it['qty'], it['final_price_per_item']))
            cur.execute('UPDATE items SET quantity = quantity - ? WHERE id = ?', (it['qty'], it['id']))
            cur.execute('INSERT INTO stock_transactions (item_id, change, note, created_at) VALUES (?, ?, ?, ?)',
                        (it['id'], -it['qty'], f'Sale #{sale_id}', datetime.now().isoformat()))
        # insert meta
        cur.execute('INSERT INTO sale_meta (sale_id, customer, sales, note, payment_type) VALUES (?, ?, ?, ?, ?)',
                    (sale_id, customer, sales_person, note, payment_type))
        conn.commit()
        conn.close()
        messagebox.showinfo('Sukses', f'Terjual. ID penjualan: {sale_id}')
        parent_win.destroy()
        self.cart = {}
        self._load_items()
        try:
            self._load_sale_history()
        except Exception:
            pass

    def _build_sale_history_tab(self, frame):
        top = ctk.CTkFrame(frame)
        top.pack(fill='both', expand=True, padx=8, pady=8)
        cols = ("id","created_at","total")
        self.history_tree = ttk.Treeview(top, columns=cols, show='headings')
        for c in cols:
            self.history_tree.heading(c, text=c.capitalize())
            self.history_tree.column(c, anchor='center')
        self.history_tree.pack(fill='both', expand=True)
        btns = ctk.CTkFrame(frame)
        btns.pack(fill='x', padx=8, pady=6)
        view_btn = ctk.CTkButton(btns, text='Lihat Detail', command=self._view_sale, width=140, corner_radius=8)
        view_btn.pack(side='left', padx=8, pady=6)
        refresh_btn = ctk.CTkButton(btns, text='Refresh', command=self._load_sale_history, width=140, corner_radius=8)
        refresh_btn.pack(side='right', padx=8, pady=6)
        self._load_sale_history()

    def _load_sale_history(self):
        for i in self.history_tree.get_children():
            self.history_tree.delete(i)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('SELECT id, created_at, total FROM sales ORDER BY id DESC')
        rows = cur.fetchall()
        conn.close()
        for r in rows:
            self.history_tree.insert('', 'end', values=r)

    def _view_sale(self):
        sel = self.history_tree.selection()
        if not sel:
            return
        sale = self.history_tree.item(sel[0])['values']
        sale_id = sale[0]
        win = tk.Toplevel(self)
        win.title(f'Detail Penjualan #{sale_id}')
        cols = ("item_name","qty","price")
        tree = ttk.Treeview(win, columns=cols, show='headings')
        for c in cols:
            tree.heading(c, text=c.capitalize())
            tree.column(c, anchor='center')
        tree.pack(fill='both', expand=True)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('SELECT si.qty, si.price, i.name FROM sale_items si JOIN items i ON si.item_id = i.id WHERE si.sale_id = ?', (sale_id,))
        for qty, price, name in cur.fetchall():
            tree.insert('', 'end', values=(name, qty, price))
        conn.close()

    def _build_sales_report_tab(self, frame):
        frm = ctk.CTkFrame(frame)
        frm.pack(fill='both', expand=True, padx=8, pady=8)
        lbl1 = ctk.CTkLabel(frm, text='Filter tanggal (YYYY-MM-DD)')
        lbl1.pack(pady=4)
        entry_frame = ctk.CTkFrame(frm)
        entry_frame.pack(pady=4)
        self.r_start = ctk.CTkEntry(entry_frame, placeholder_text='Mulai (YYYY-MM-DD)')
        self.r_end = ctk.CTkEntry(entry_frame, placeholder_text='Akhir (YYYY-MM-DD)')
        self.r_start.pack(side='left', padx=4)
        self.r_end.pack(side='left', padx=4)
        gen_btn = ctk.CTkButton(frm, text='Generate', command=self._generate_report, width=140, corner_radius=8)
        gen_btn.pack(pady=8, anchor='center')
        self.report_text = tk.Text(frm, height=10)
        self.report_text.pack(fill='both', expand=True)

    def _generate_report(self):
        start = self.r_start.get().strip()
        end = self.r_end.get().strip()
        if not start or not end:
            messagebox.showwarning('Input Salah', 'Masukkan tanggal mulai dan akhir (YYYY-MM-DD).')
            return
        start_iso = start + 'T00:00:00'
        end_iso = end + 'T23:59:59'
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('SELECT COUNT(*), COALESCE(SUM(total),0) FROM sales WHERE created_at BETWEEN ? AND ?', (start_iso, end_iso))
        cnt, total = cur.fetchone()
        cur.execute('SELECT id, created_at, total FROM sales WHERE created_at BETWEEN ? AND ? ORDER BY created_at', (start_iso, end_iso))
        rows = cur.fetchall()
        conn.close()
        self.report_text.delete('1.0', 'end')
        self.report_text.insert('end', f'Transaksi: {cnt}\nTotal: {total}\n\n')
        for r in rows:
            self.report_text.insert('end', f'ID: {r[0]} | {r[1]} | Total: {r[2]}\n')

    def _build_incoming_tab(self):
        frame = self.tabview.tab("Barang Masuk")
        form = ctk.CTkFrame(frame)
        form.pack(pady=20, padx=20, fill='x')

        self.in_name = ctk.CTkEntry(form, placeholder_text='Nama')
        self.in_sku = ctk.CTkEntry(form, placeholder_text='SKU')
        self.in_qty = ctk.CTkEntry(form, placeholder_text='Jumlah')
        self.in_name.pack(pady=6, fill='x')
        self.in_sku.pack(pady=6, fill='x')
        self.in_qty.pack(pady=6, fill='x')

        btn = ctk.CTkButton(form, text='Terima Barang', command=self._handle_receive, width=180, corner_radius=8)
        btn.pack(pady=12, anchor='center')

    def _build_items_tab(self):
        frame = self.tabview.tab("Pengelolaan Barang")
        top = ctk.CTkFrame(frame)
        top.pack(fill='both', expand=True, padx=8, pady=8)

        cols = ("id","name","sku","quantity","price")
        self.tree = ttk.Treeview(top, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c.capitalize())
            self.tree.column(c, anchor='center')
        vsb = ttk.Scrollbar(top, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscroll=vsb.set)
        self.tree.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')

        btns = ctk.CTkFrame(frame)
        btns.pack(fill='x', padx=8, pady=4)
        refresh = ctk.CTkButton(btns, text='Refresh', command=self._load_items, width=120, corner_radius=8)
        refresh.pack(side='left', padx=8, pady=6)

        self._load_items()

    def _build_settings_tab(self):
        frame = self.tabview.tab("Setting")
        lbl = ctk.CTkLabel(frame, text='Pengelolaan user dan gudang - (placeholder)')
        lbl.pack(pady=10)

    def _handle_receive(self):
        name = self.in_name.get().strip()
        sku = self.in_sku.get().strip()
        try:
            qty = int(self.in_qty.get().strip())
        except Exception:
            qty = 0
        if not name or not sku or qty <= 0:
            messagebox.showwarning('Input Salah', 'Masukkan nama, SKU, dan jumlah valid.')
            return
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id FROM items WHERE sku = ?", (sku,))
        row = cur.fetchone()
        if row:
            cur.execute("UPDATE items SET quantity = quantity + ? WHERE id = ?", (qty, row[0]))
        else:
            cur.execute("INSERT INTO items (name, sku, price, warehouse_id, quantity) VALUES (?, ?, ?, ?, ?)",
                        (name, sku, 0.0, 1, qty))
        conn.commit()
        conn.close()
        self.in_name.delete(0, 'end')
        self.in_sku.delete(0, 'end')
        self.in_qty.delete(0, 'end')
        self._load_items()

    def _load_items(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('SELECT id, name, sku, quantity, price FROM items ORDER BY id')
        rows = cur.fetchall()
        conn.close()
        # populate Pengelolaan Barang tree if present
        try:
            if hasattr(self, 'tree') and self.tree is not None:
                for i in self.tree.get_children():
                    self.tree.delete(i)
                for row in rows:
                    self.tree.insert('', 'end', values=row)
        except Exception:
            pass

if __name__ == '__main__':
    ctk.set_appearance_mode('System')
    try:
        app = MainApp()
        app.mainloop()
    except Exception as e:
        import traceback
        traceback.print_exc()
        with open('error_log.txt', 'w', encoding='utf8') as f:
            traceback.print_exc(file=f)
        # re-raise so running in console shows the error
        raise
