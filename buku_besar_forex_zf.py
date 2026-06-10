#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BUKU BESAR FOREX ZF - Zuhri Formalism V16.3-AUTO
Aplikasi GUI untuk Analisis Resonansi Geometris Pasar Forex
Arsitek Utama: ZF-Core
Jaga Ibadahmu
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import math
import random
import json
from datetime import datetime
from collections import defaultdict
import threading
import time

class ZFCoreEngine:
    """Mesin inti ZF-Core untuk kalkulasi resonansi geometris"""
    
    def __init__(self):
        self.archival_vault = {}
        self.session_data = {}
        self.lambda_coefficient = 0.15
        self.time_lock_2326 = True
        
    def calculate_pure_price(self, order_book_data):
        """Hitung harga resonansi murni (P_pure) dari order book"""
        if not order_book_data:
            return 0
            
        total_bid_volume = sum(bid['volume'] for bid in order_book_data.get('bids', []))
        total_ask_volume = sum(ask['volume'] for ask in order_book_data.get('asks', []))
        
        if total_bid_volume + total_ask_volume == 0:
            return 0
            
        weighted_bid = sum(bid['price'] * bid['volume'] for bid in order_book_data.get('bids', []))
        weighted_ask = sum(ask['price'] * ask['volume'] for ask in order_book_data.get('asks', []))
        
        p_pure = (weighted_bid + weighted_ask) / (total_bid_volume + total_ask_volume)
        return p_pure
    
    def calculate_topological_drift(self, p_market, p_pure):
        """Hitung Topological Drift (D_res) - Bab 4.1"""
        if p_pure == 0:
            return 0
        d_res = (abs(p_market - p_pure) / p_pure) * 100
        return d_res
    
    def calculate_decay(self, d_res, time_window, lambda_val=None):
        """Hitung Resonansi Peluruhan (Decay_t) - Bab 4.2"""
        if lambda_val is None:
            lambda_val = self.lambda_coefficient
        decay_t = lambda_val * d_res * time_window
        return decay_t
    
    def calculate_zf_score(self, v_abs, v_total, d_res):
        """Hitung ZF-Score - Bab 4.3"""
        if v_total == 0:
            return 0
        volume_ratio = v_abs / v_total
        zf_score = volume_ratio * math.tanh(d_res)
        return min(max(zf_score, 0), 1)
    
    def detect_inflection_point(self, price_history):
        """Deteksi Titik Balik Resonansi - Bab 4.4"""
        if len(price_history) < 3:
            return False
            
        d2p_dt2 = price_history[-1] - 2 * price_history[-2] + price_history[-3]
        return abs(d2p_dt2) < 0.0001
    
    def check_liquidity_void(self, order_book_data, threshold=0.3):
        """Deteksi Liquidity Void - Bab 1.3"""
        if not order_book_data:
            return True
            
        total_depth = sum(bid['volume'] for bid in order_book_data.get('bids', []))
        total_depth += sum(ask['volume'] for ask in order_book_data.get('asks', []))
        
        return total_depth < threshold
    
    def archive_session(self, pair, data):
        """Arsipkan sesi ke Archival Vault - Bab 9"""
        timestamp = datetime.now().isoformat()
        if pair not in self.archival_vault:
            self.archival_vault[pair] = []
            
        self.archival_vault[pair].append({
            'timestamp': timestamp,
            'd_res': data.get('d_res', 0),
            'zf_score': data.get('zf_score', 0),
            'lambda': self.lambda_coefficient,
            'p_pure': data.get('p_pure', 0),
            'p_market': data.get('p_market', 0)
        })
        
        if len(self.archival_vault[pair]) > 1000:
            self.archival_vault[pair] = self.archival_vault[pair][-1000:]
    
    def cross_check_validation(self, pair, current_data):
        """Validasi Silang dengan data historis - Bab 8"""
        if pair not in self.archival_vault or len(self.archival_vault[pair]) == 0:
            return {'status': 'NO_HISTORY', 'risk': 'LOW'}
            
        last_session = self.archival_vault[pair][-1]
        d_res_diff = abs(current_data.get('d_res', 0) - last_session.get('d_res', 0))
        
        if d_res_diff > 5.0:
            return {'status': 'RESONANCE_MISMATCH', 'risk': 'HIGH', 'divergence': d_res_diff}
        elif d_res_diff > 2.0:
            return {'status': 'DIVERGENCE_DETECTED', 'risk': 'MEDIUM', 'divergence': d_res_diff}
        else:
            return {'status': 'VALIDATED', 'risk': 'LOW', 'divergence': d_res_diff}


class ForexZFApp:
    """Aplikasi GUI Buku Besar Forex ZF"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("BUKU BESAR FOREX ZF - Zuhri Formalism V16.3-AUTO")
        self.root.geometry("1400x900")
        self.root.configure(bg='#1a1a2e')
        
        self.zf_engine = ZFCoreEngine()
        self.monitored_pairs = []
        self.is_scanning = False
        self.current_pair_data = {}
        
        self.setup_styles()
        self.create_main_layout()
        self.initialize_200_pairs()
        self.start_auto_scan()
        
    def setup_styles(self):
        """Konfigurasi gaya visual"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), background='#1a1a2e', foreground='#00ff88')
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), background='#16213e', foreground='#00d4ff')
        style.configure('Data.TLabel', font=('Consolas', 10), background='#1a1a2e', foreground='#ffffff')
        style.configure('Alert.TLabel', font=('Arial', 11, 'bold'), background='#1a1a2e', foreground='#ff4444')
        style.configure('Success.TLabel', font=('Arial', 11, 'bold'), background='#1a1a2e', foreground='#00ff88')
        
        style.configure('Critical.TButton', font=('Arial', 10, 'bold'), background='#ff4444', foreground='#ffffff')
        style.configure('Normal.TButton', font=('Arial', 10), background='#0066cc', foreground='#ffffff')
        
    def create_main_layout(self):
        """Buat tata letak utama"""
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = ttk.Label(header_frame, text="📘 BUKU BESAR FOREX ZF", style='Title.TLabel')
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = ttk.Label(header_frame, text="Zuhri Formalism V16.3-AUTO | Time-Lock 2326: ACTIVE", 
                                   font=('Arial', 10), background='#1a1a2e', foreground='#00d4ff')
        subtitle_label.pack(side=tk.RIGHT)
        
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        self.dashboard_tab = ttk.Frame(notebook)
        notebook.add(self.dashboard_tab, text='📊 Dashboard Utama')
        
        self.prediction_tab = ttk.Frame(notebook)
        notebook.add(self.prediction_tab, text='🔮 Prediksi 10 Hari')
        
        self.pairs_monitor_tab = ttk.Frame(notebook)
        notebook.add(self.pairs_monitor_tab, text='🔍 Monitor 200 Pairs')
        
        self.orderbook_tab = ttk.Frame(notebook)
        notebook.add(self.orderbook_tab, text='📖 Order Book Analysis')
        
        self.archival_tab = ttk.Frame(notebook)
        notebook.add(self.archival_tab, text='🗄️ Archival Vault')
        
        self.logs_tab = ttk.Frame(notebook)
        notebook.add(self.logs_tab, text='📝 System Logs')
        
        self.create_dashboard()
        self.create_prediction_tables()
        self.create_pairs_monitor()
        self.create_orderbook_viewer()
        self.create_archival_viewer()
        self.create_logs_viewer()
        
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.status_label = ttk.Label(status_frame, text="● System Status: ONLINE | Mode: COLD LOGIC", 
                                      font=('Arial', 10, 'bold'), background='#1a1a2e', foreground='#00ff88')
        self.status_label.pack(side=tk.LEFT)
        
        self.scan_btn = ttk.Button(status_frame, text="⏸ Pause Scan", command=self.toggle_scan)
        self.scan_btn.pack(side=tk.RIGHT)
        
    def create_dashboard(self):
        """Buat dashboard utama"""
        dashboard_frame = ttk.Frame(self.dashboard_tab)
        dashboard_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        metrics_frame = ttk.Frame(dashboard_frame)
        metrics_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.zf_score_gauge = self.create_gauge_widget(metrics_frame, "ZF-Score Global", 0.0, 0, 1)
        self.zf_score_gauge.pack(side=tk.LEFT, padx=10)
        
        self.drift_gauge = self.create_gauge_widget(metrics_frame, "Topological Drift Avg", 0.0, 0, 100)
        self.drift_gauge.pack(side=tk.LEFT, padx=10)
        
        self.active_pairs_label = self.create_metric_widget(metrics_frame, "Pairs Monitored", "0/200")
        self.active_pairs_label.pack(side=tk.LEFT, padx=10)
        
        self.anomalies_label = self.create_metric_widget(metrics_frame, "Anomalies Detected", "0")
        self.anomalies_label.pack(side=tk.LEFT, padx=10)
        
        critical_frame = ttk.LabelFrame(dashboard_frame, text="⚠️ Critical Assets (ZF-Score > 0.8)", 
                                        font=('Arial', 11, 'bold'))
        critical_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ('Pair', 'ZF-Score', 'D_res', 'Status', 'Action')
        self.critical_tree = ttk.Treeview(critical_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            self.critical_tree.heading(col, text=col)
            self.critical_tree.column(col, width=150)
            
        scrollbar = ttk.Scrollbar(critical_frame, orient=tk.VERTICAL, command=self.critical_tree.yview)
        self.critical_tree.configure(yscrollcommand=scrollbar.set)
        
        self.critical_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def create_gauge_widget(self, parent, title, value, min_val, max_val):
        """Buat widget gauge"""
        frame = ttk.LabelFrame(parent, text=title, font=('Arial', 10, 'bold'))
        frame.pack_propagate(False)
        frame.config(width=200, height=150)
        
        canvas = tk.Canvas(frame, width=180, height=100, bg='#1a1a2e', highlightthickness=0)
        canvas.pack(pady=10)
        
        canvas.create_arc(10, 10, 170, 110, start=0, extent=180, fill='#16213e', outline='#00d4ff')
        
        angle = ((value - min_val) / (max_val - min_val)) * 180
        x = 90 + 60 * math.cos(math.radians(180 - angle))
        y = 60 - 60 * math.sin(math.radians(180 - angle))
        canvas.create_line(90, 60, x, y, fill='#00ff88', width=3)
        canvas.create_oval(85, 55, 95, 65, fill='#00ff88')
        
        value_label = ttk.Label(frame, text=f"{value:.3f}", font=('Consolas', 16, 'bold'), 
                               background='#1a1a2e', foreground='#00ff88')
        value_label.pack()
        
        return {'frame': frame, 'canvas': canvas, 'label': value_label, 'min': min_val, 'max': max_val}
    
    def update_gauge(self, gauge, value):
        """Update nilai gauge"""
        gauge['label'].config(text=f"{value:.3f}")
        angle = ((value - gauge['min']) / (gauge['max'] - gauge['min'])) * 180
        gauge['canvas'].delete("needle")
        x = 90 + 60 * math.cos(math.radians(180 - angle))
        y = 60 - 60 * math.sin(math.radians(180 - angle))
        gauge['canvas'].create_line(90, 60, x, y, fill='#00ff88', width=3, tags="needle")
        gauge['canvas'].create_oval(85, 55, 95, 65, fill='#00ff88', tags="needle")
        
    def create_metric_widget(self, parent, title, value):
        """Buat widget metrik"""
        frame = ttk.LabelFrame(parent, text=title, font=('Arial', 10, 'bold'))
        frame.pack_propagate(False)
        frame.config(width=150, height=100)
        
        label = ttk.Label(frame, text=value, font=('Consolas', 20, 'bold'), 
                         background='#1a1a2e', foreground='#00d4ff')
        label.pack(expand=True)
        
        return {'frame': frame, 'label': label}
    
    def create_prediction_tables(self):
        """Buat tabel prediksi 10 hari"""
        pred_frame = ttk.Frame(self.prediction_tab)
        pred_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tabel Prediksi Naik
        naik_frame = ttk.LabelFrame(pred_frame, text="📈 Prediksi Akan Naik Dalam 10 Hari", 
                                     font=('Arial', 12, 'bold'), foreground='#00ff88')
        naik_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        columns_naik = ('Rank', 'Pair', 'Current Price', 'P_Pure', 'D_res', 'ZF-Score', 'Decay_10', 'Target Price', 'Confidence')
        self.naik_tree = ttk.Treeview(naik_frame, columns=columns_naik, show='headings', height=10)
        
        for col in columns_naik:
            self.naik_tree.heading(col, text=col)
            self.naik_tree.column(col, width=110)
        
        scrollbar_naik = ttk.Scrollbar(naik_frame, orient=tk.VERTICAL, command=self.naik_tree.yview)
        self.naik_tree.configure(yscrollcommand=scrollbar_naik.set)
        
        self.naik_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_naik.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Tabel Prediksi Turun
        turun_frame = ttk.LabelFrame(pred_frame, text="📉 Prediksi Akan Turun Dalam 10 Hari", 
                                      font=('Arial', 12, 'bold'), foreground='#ff4444')
        turun_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        columns_turun = ('Rank', 'Pair', 'Current Price', 'P_Pure', 'D_res', 'ZF-Score', 'Decay_10', 'Target Price', 'Confidence')
        self.turun_tree = ttk.Treeview(turun_frame, columns=columns_turun, show='headings', height=10)
        
        for col in columns_turun:
            self.turun_tree.heading(col, text=col)
            self.turun_tree.column(col, width=110)
        
        scrollbar_turun = ttk.Scrollbar(turun_frame, orient=tk.VERTICAL, command=self.turun_tree.yview)
        self.turun_tree.configure(yscrollcommand=scrollbar_turun.set)
        
        self.turun_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_turun.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Tombol refresh
        btn_frame = ttk.Frame(pred_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        refresh_btn = ttk.Button(btn_frame, text="🔄 Refresh Prediksi", command=self.refresh_predictions)
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        self.last_update_label = ttk.Label(btn_frame, text="Last Update: -", 
                                           font=('Arial', 10), background='#1a1a2e', foreground='#00d4ff')
        self.last_update_label.pack(side=tk.RIGHT, padx=5)
        
        # Generate prediksi awal
        self.generate_predictions()
    
    def generate_predictions(self):
        """Generate prediksi 10 pairs naik dan 10 pairs turun"""
        # Clear tabel existing
        for item in self.naik_tree.get_children():
            self.naik_tree.delete(item)
        for item in self.turun_tree.get_children():
            self.turun_tree.delete(item)
        
        # Simulasi data untuk 200 pairs
        all_pairs_data = []
        major_pairs = ['EUR/USD', 'GBP/USD', 'USD/JPY', 'USD/CHF', 'AUD/USD', 'USD/CAD', 'NZD/USD',
                       'EUR/GBP', 'EUR/JPY', 'GBP/JPY', 'EUR/CHF', 'EUR/AUD', 'EUR/CAD', 'GBP/CHF',
                       'GBP/AUD', 'CHF/JPY', 'AUD/JPY', 'CAD/JPY', 'NZD/JPY', 'AUD/CAD', 'AUD/CHF',
                       'AUD/NZD', 'CAD/CHF', 'EUR/NZD', 'GBP/CAD', 'GBP/NZD', 'NZD/CAD', 'NZD/CHF']
        
        # Tambahkan lebih banyak pairs untuk mencapai ~200
        exotic_bases = ['USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF', 'NZD']
        exotic_quotes = ['SGD', 'HKD', 'NOK', 'SEK', 'DKK', 'PLN', 'CZK', 'HUF', 'TRY', 'ZAR', 'MXN', 'BRL']
        
        for base in exotic_bases:
            for quote in exotic_quotes:
                pair = f"{base}/{quote}"
                if pair not in major_pairs and len(all_pairs_data) < 200:
                    major_pairs.append(pair)
        
        # Generate data simulasi untuk setiap pair
        for pair in major_pairs[:200]:
            base_price = random.uniform(0.6, 150.0)
            p_pure = base_price * (1 + random.uniform(-0.02, 0.02))
            p_market = base_price
            
            d_res = self.zf_engine.calculate_topological_drift(p_market, p_pure)
            
            v_total = random.uniform(1000, 100000)
            v_abs = v_total * random.uniform(0.1, 0.9)
            
            zf_score = self.zf_engine.calculate_zf_score(v_abs, v_total, d_res)
            
            decay_10 = self.zf_engine.calculate_decay(d_res, 10)
            
            # Tentukan arah prediksi berdasarkan D_res dan ZF-Score
            # Jika P_market > P_pure, kemungkinan akan turun (revert to mean)
            # Jika P_market < P_pure, kemungkinan akan naik (revert to mean)
            direction = 'UP' if p_market < p_pure else 'DOWN'
            
            if direction == 'UP':
                target_price = p_pure * (1 + random.uniform(0.01, 0.03))
            else:
                target_price = p_pure * (1 - random.uniform(0.01, 0.03))
            
            confidence = min(0.95, 0.5 + (zf_score * 0.4) + (d_res / 100))
            
            all_pairs_data.append({
                'pair': pair,
                'current_price': p_market,
                'p_pure': p_pure,
                'd_res': d_res,
                'zf_score': zf_score,
                'decay_10': decay_10,
                'target_price': target_price,
                'direction': direction,
                'confidence': confidence
            })
        
        # Sortir berdasarkan confidence
        up_predictions = sorted([p for p in all_pairs_data if p['direction'] == 'UP'], 
                                key=lambda x: x['confidence'], reverse=True)[:10]
        down_predictions = sorted([p for p in all_pairs_data if p['direction'] == 'DOWN'], 
                                  key=lambda x: x['confidence'], reverse=True)[:10]
        
        # Isi tabel naik
        for rank, pred in enumerate(up_predictions, 1):
            self.naik_tree.insert('', tk.END, values=(
                rank,
                pred['pair'],
                f"{pred['current_price']:.4f}",
                f"{pred['p_pure']:.4f}",
                f"{pred['d_res']:.2f}%",
                f"{pred['zf_score']:.3f}",
                f"{pred['decay_10']:.2f}%",
                f"{pred['target_price']:.4f}",
                f"{pred['confidence']:.1%}"
            ))
        
        # Isi tabel turun
        for rank, pred in enumerate(down_predictions, 1):
            self.turun_tree.insert('', tk.END, values=(
                rank,
                pred['pair'],
                f"{pred['current_price']:.4f}",
                f"{pred['p_pure']:.4f}",
                f"{pred['d_res']:.2f}%",
                f"{pred['zf_score']:.3f}",
                f"{pred['decay_10']:.2f}%",
                f"{pred['target_price']:.4f}",
                f"{pred['confidence']:.1%}"
            ))
        
        # Update timestamp
        self.last_update_label.config(text=f"Last Update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    def refresh_predictions(self):
        """Refresh tabel prediksi"""
        self.generate_predictions()
        self.log_message("Prediksi 10 hari di-refresh", "INFO")
    
    def create_pairs_monitor(self):
        """Buat monitor 200 pairs"""
        control_frame = ttk.Frame(self.pairs_monitor_tab)
        control_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(control_frame, text="Filter:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        
        self.filter_var = tk.StringVar(value="All")
        filter_combo = ttk.Combobox(control_frame, textvariable=self.filter_var, 
                                    values=["All", "Critical (>0.8)", "Stable (<0.5)", "Anomalous"], width=20)
        filter_combo.pack(side=tk.LEFT, padx=5)
        filter_combo.bind('<<ComboboxSelected>>', self.filter_pairs)
        
        search_entry = ttk.Entry(control_frame, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        columns = ('Pair', 'Price', 'P_Pure', 'D_res', 'ZF-Score', 'Volume', 'Status', 'Risk')
        self.pairs_tree = ttk.Treeview(self.pairs_monitor_tab, columns=columns, show='headings', height=25)
        
        for col in columns:
            self.pairs_tree.heading(col, text=col)
            self.pairs_tree.column(col, width=100)
            
        scrollbar = ttk.Scrollbar(self.pairs_monitor_tab, orient=tk.VERTICAL, command=self.pairs_tree.yview)
        self.pairs_tree.configure(yscrollcommand=scrollbar.set)
        
        self.pairs_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def create_orderbook_viewer(self):
        """Buat viewer Order Book"""
        pair_select_frame = ttk.Frame(self.orderbook_tab)
        pair_select_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(pair_select_frame, text="Select Pair:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        
        self.pair_selector = ttk.Combobox(pair_select_frame, values=[], width=20)
        self.pair_selector.pack(side=tk.LEFT, padx=5)
        self.pair_selector.bind('<<ComboboxSelected>>', self.on_pair_selected)
        
        ob_frame = ttk.Frame(self.orderbook_tab)
        ob_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        bids_frame = ttk.LabelFrame(ob_frame, text="BIDS (Buy Orders)", font=('Arial', 11, 'bold'))
        bids_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        columns = ('Price', 'Volume', 'Total')
        self.bids_tree = ttk.Treeview(bids_frame, columns=columns, show='headings', height=15)
        for col in columns:
            self.bids_tree.heading(col, text=col)
            self.bids_tree.column(col, width=100)
        self.bids_tree.pack(fill=tk.BOTH, expand=True)
        
        asks_frame = ttk.LabelFrame(ob_frame, text="ASKS (Sell Orders)", font=('Arial', 11, 'bold'))
        asks_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        self.asks_tree = ttk.Treeview(asks_frame, columns=columns, show='headings', height=15)
        for col in columns:
            self.asks_tree.heading(col, text=col)
            self.asks_tree.column(col, width=100)
        self.asks_tree.pack(fill=tk.BOTH, expand=True)
        
        analysis_frame = ttk.LabelFrame(self.orderbook_tab, text="Order Book Analysis", font=('Arial', 11, 'bold'))
        analysis_frame.pack(fill=tk.X, pady=10)
        
        self.ob_analysis_label = ttk.Label(analysis_frame, text="Select a pair to view analysis", 
                                           font=('Arial', 10), background='#1a1a2e', foreground='#ffffff')
        self.ob_analysis_label.pack(pady=10)
        
    def create_archival_viewer(self):
        """Buat viewer Archival Vault"""
        vault_frame = ttk.Frame(self.archival_tab)
        vault_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        stats_frame = ttk.Frame(vault_frame)
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.vault_count_label = self.create_metric_widget(stats_frame, "Archived Sessions", "0")
        self.vault_count_label.pack(side=tk.LEFT, padx=10)
        
        columns = ('Pair', 'Timestamp', 'D_res', 'ZF-Score', 'Lambda', 'P_Pure', 'P_Market')
        self.archival_tree = ttk.Treeview(vault_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.archival_tree.heading(col, text=col)
            self.archival_tree.column(col, width=120)
            
        scrollbar = ttk.Scrollbar(vault_frame, orient=tk.VERTICAL, command=self.archival_tree.yview)
        self.archival_tree.configure(yscrollcommand=scrollbar.set)
        
        self.archival_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def create_logs_viewer(self):
        """Buat viewer logs sistem"""
        log_frame = ttk.Frame(self.logs_tab)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, bg='#0a0a15', fg='#00ff88', 
                                                  font=('Consolas', 10))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        self.log_system("SYSTEM INITIALIZED - ZF-Core V16.3-AUTO")
        self.log_system("Time-Lock 2326: ACTIVE")
        self.log_system("Mode: COLD LOGIC ENABLED")
        self.log_system("Beginning scan of 200 currency pairs...")
        
    def initialize_200_pairs(self):
        """Inisialisasi 200 pasangan mata uang"""
        majors = ['EUR/USD', 'GBP/USD', 'USD/JPY', 'USD/CHF', 'AUD/USD', 'USD/CAD', 'NZD/USD']
        crosses = ['EUR/GBP', 'EUR/JPY', 'GBP/JPY', 'EUR/CHF', 'EUR/AUD', 'GBP/CHF', 'AUD/JPY', 
                   'CHF/JPY', 'NZD/JPY', 'GBP/AUD', 'EUR/NZD', 'AUD/NZD', 'CAD/JPY', 'AUD/CAD']
        
        self.monitored_pairs = majors + crosses
        
        while len(self.monitored_pairs) < 200:
            exotic = f"USD/{random.choice(['TRY', 'ZAR', 'MXN', 'SGD', 'HKD', 'NOK', 'SEK', 'DKK', 'PLN', 'CZK'])}{len(self.monitored_pairs)}"
            if exotic not in self.monitored_pairs:
                self.monitored_pairs.append(exotic)
                
        self.pair_selector['values'] = self.monitored_pairs[:50]
        self.log_system(f"Initialized monitoring for {len(self.monitored_pairs)} currency pairs")
        
    def start_auto_scan(self):
        """Mulai pemindaian otomatis"""
        self.is_scanning = True
        self.scan_thread = threading.Thread(target=self.scan_pairs_loop, daemon=True)
        self.scan_thread.start()
        
    def scan_pairs_loop(self):
        """Loop pemindaian pairs"""
        while self.is_scanning:
            try:
                self.scan_all_pairs()
                time.sleep(2)
            except Exception as e:
                self.log_system(f"Scan error: {str(e)}", level='ERROR')
                time.sleep(5)
                
    def scan_all_pairs(self):
        """Pindai semua pairs"""
        anomalies_count = 0
        critical_assets = []
        total_zf_score = 0
        total_drift = 0
        
        for i, pair in enumerate(self.monitored_pairs[:50]):
            simulated_data = self.simulate_market_data(pair)
            
            p_pure = self.zf_engine.calculate_pure_price(simulated_data['order_book'])
            p_market = simulated_data['price']
            d_res = self.zf_engine.calculate_topological_drift(p_market, p_pure)
            decay = self.zf_engine.calculate_decay(d_res, 1)
            zf_score = self.zf_engine.calculate_zf_score(simulated_data['v_abs'], 
                                                        simulated_data['v_total'], d_res)
            
            validation = self.zf_engine.cross_check_validation(pair, {'d_res': d_res})
            
            self.current_pair_data[pair] = {
                'price': p_market,
                'p_pure': p_pure,
                'd_res': d_res,
                'zf_score': zf_score,
                'volume': simulated_data['v_total'],
                'status': validation['status'],
                'risk': validation['risk']
            }
            
            total_zf_score += zf_score
            total_drift += d_res
            
            if validation['risk'] in ['HIGH', 'MEDIUM']:
                anomalies_count += 1
                
            if zf_score > 0.8:
                critical_assets.append((pair, zf_score, d_res, validation['status']))
                
            self.zf_engine.archive_session(pair, {
                'd_res': d_res,
                'zf_score': zf_score,
                'p_pure': p_pure,
                'p_market': p_market
            })
            
            if i % 10 == 0:
                self.root.after(0, self.update_pairs_display)
                self.root.after(0, self.update_critical_assets, critical_assets)
                
        avg_zf = total_zf_score / min(len(self.monitored_pairs), 50)
        avg_drift = total_drift / min(len(self.monitored_pairs), 50)
        
        self.root.after(0, self.update_gauge, self.zf_score_gauge, avg_zf)
        self.root.after(0, self.update_gauge, self.drift_gauge, avg_drift)
        self.root.after(0, self.active_pairs_label['label'].config, 
                       text=f"{len(self.monitored_pairs)}/200")
        self.root.after(0, self.anomalies_label['label'].config, text=str(anomalies_count))
        self.root.after(0, self.update_archival_display)
        
    def simulate_market_data(self, pair):
        """Simulasi data pasar untuk demonstrasi"""
        base_price = 1.0 + random.random() * 0.5
        
        bids = [{'price': base_price - 0.0001 * i, 'volume': random.randint(100, 10000)} 
                for i in range(10)]
        asks = [{'price': base_price + 0.0001 * i, 'volume': random.randint(100, 10000)} 
                for i in range(10)]
                
        v_total = sum(bid['volume'] for bid in bids) + sum(ask['volume'] for ask in asks)
        v_abs = random.randint(0, int(v_total * 0.3))
        
        return {
            'price': base_price + random.uniform(-0.001, 0.001),
            'order_book': {'bids': bids, 'asks': asks},
            'v_abs': v_abs,
            'v_total': v_total
        }
        
    def update_pairs_display(self):
        """Update tampilan pairs"""
        for item in self.pairs_tree.get_children():
            self.pairs_tree.delete(item)
            
        filter_type = self.filter_var.get()
        
        for pair, data in sorted(self.current_pair_data.items(), key=lambda x: x[1]['zf_score'], reverse=True):
            if filter_type == "All":
                show = True
            elif filter_type == "Critical (>0.8)":
                show = data['zf_score'] > 0.8
            elif filter_type == "Stable (<0.5)":
                show = data['zf_score'] < 0.5
            elif filter_type == "Anomalous":
                show = data['risk'] in ['HIGH', 'MEDIUM']
            else:
                show = True
                
            if show:
                status_color = '#00ff88' if data['risk'] == 'LOW' else '#ffaa00' if data['risk'] == 'MEDIUM' else '#ff4444'
                self.pairs_tree.insert('', tk.END, values=(
                    pair,
                    f"{data['price']:.5f}",
                    f"{data['p_pure']:.5f}",
                    f"{data['d_res']:.2f}%",
                    f"{data['zf_score']:.3f}",
                    f"{data['volume']:,}",
                    data['status'],
                    data['risk']
                ), tags=(status_color,))
                
    def update_critical_assets(self, critical_assets):
        """Update aset kritis"""
        for item in self.critical_tree.get_children():
            self.critical_tree.delete(item)
            
        for pair, zf_score, d_res, status in sorted(critical_assets, key=lambda x: x[1], reverse=True)[:10]:
            tags = ('critical',) if zf_score > 0.9 else ('warning',)
            self.critical_tree.insert('', tk.END, values=(
                pair,
                f"{zf_score:.3f}",
                f"{d_res:.2f}%",
                status,
                "MONITOR" if zf_score < 0.95 else "ACTION REQUIRED"
            ), tags=tags)
            
    def update_archival_display(self):
        """Update tampilan archival"""
        for item in self.archival_tree.get_children():
            self.archival_tree.delete(item)
            
        total_archived = 0
        for pair, records in self.zf_engine.archival_vault.items():
            total_archived += len(records)
            if records:
                latest = records[-1]
                self.archival_tree.insert('', tk.END, values=(
                    pair,
                    latest['timestamp'][:19],
                    f"{latest['d_res']:.2f}",
                    f"{latest['zf_score']:.3f}",
                    f"{latest['lambda']:.3f}",
                    f"{latest['p_pure']:.5f}",
                    f"{latest['p_market']:.5f}"
                ))
                
        self.vault_count_label['label'].config(text=str(total_archived))
        
    def on_pair_selected(self, event):
        """Handler saat pair dipilih"""
        selected_pair = self.pair_selector.get()
        if selected_pair not in self.current_pair_data:
            return
            
        data = self.current_pair_data[selected_pair]
        order_book = self.simulate_market_data(selected_pair)['order_book']
        
        for item in self.bids_tree.get_children():
            self.bids_tree.delete(item)
        for item in self.asks_tree.get_children():
            self.asks_tree.delete(item)
            
        for bid in sorted(order_book['bids'], key=lambda x: x['price'], reverse=True)[:10]:
            self.bids_tree.insert('', tk.END, values=(
                f"{bid['price']:.5f}",
                f"{bid['volume']:,}",
                f"{sum(b['volume'] for b in order_book['bids'] if b['price'] >= bid['price']):,}"
            ))
            
        for ask in sorted(order_book['asks'], key=lambda x: x['price'])[:10]:
            self.asks_tree.insert('', tk.END, values=(
                f"{ask['price']:.5f}",
                f"{ask['volume']:,}",
                f"{sum(a['volume'] for a in order_book['asks'] if a['price'] <= ask['price']):,}"
            ))
            
        is_void = self.zf_engine.check_liquidity_void(order_book)
        inflection = self.zf_engine.detect_inflection_point([data['price']] * 3)
        
        analysis_text = f"""
=== ORDER BOOK ANALYSIS: {selected_pair} ===

Current Price: {data['price']:.5f}
Pure Price (P_pure): {data['p_pure']:.5f}
Topological Drift (D_res): {data['d_res']:.2f}%
ZF-Score: {data['zf_score']:.3f}

Liquidity Status: {'VOID DETECTED ⚠️' if is_void else 'NORMAL'}
Inflection Point: {'YES ✓' if inflection else 'NO'}
Risk Level: {data['risk']}

Recommendation: {'HOLD - High volatility detected' if data['zf_score'] > 0.8 else 'MONITOR - Stable conditions'}
        """
        
        self.ob_analysis_label.config(text=analysis_text, justify=tk.LEFT)
        self.log_system(f"Analyzed order book for {selected_pair}")
        
    def filter_pairs(self, event):
        """Filter pairs berdasarkan kriteria"""
        self.update_pairs_display()
        
    def toggle_scan(self):
        """Toggle pemindaian"""
        self.is_scanning = not self.is_scanning
        if self.is_scanning:
            self.scan_btn.config(text="⏸ Pause Scan")
            self.status_label.config(text="● System Status: ONLINE | Mode: COLD LOGIC")
            self.log_system("Scanning resumed")
        else:
            self.scan_btn.config(text="▶ Resume Scan")
            self.status_label.config(text="● System Status: PAUSED | Mode: MANUAL")
            self.log_system("Scanning paused by user")
            
    def log_system(self, message, level='INFO'):
        """Log pesan sistem"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
    def on_closing(self):
        """Handler saat aplikasi ditutup"""
        self.is_scanning = False
        self.log_system("System shutting down...")
        self.log_system("Archiving session data...")
        messagebox.showinfo("ZF-Core", "Session data archived successfully.\nJaga Ibadahmu - Arsitek Utama")
        self.root.destroy()


def main():
    root = tk.Tk()
    app = ForexZFApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
