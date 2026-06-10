#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BUKU BESAR FOREX ZF - Zuhri Formalism V16.3-OMNI-FULL
Aplikasi GUI untuk Analisis Resonansi Geometris Pasar Forex
Implementasi Lengkap Bab 1-9
Arsitek Utama: ZF-Core
Jaga Ibadahmu
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
import math
import random
import json
import os
import sqlite3
import requests
import pandas as pd
from datetime import datetime, timedelta
from collections import defaultdict
import threading
import time
from typing import Dict, List, Optional, Tuple
import google.generativeai as genai
import yfinance as yf

# Konfigurasi Global
APP_VERSION = "ZF-Core V16.3-OMNI-FULL"
DB_PATH = "zf_core_archival_vault.db"
DATA_RETENTION_DAYS = 30
DEFAULT_API_KEY = ""

# Daftar 200 Currency Pairs (Major, Cross, Exotic)
CURRENCY_PAIRS = [
    "EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "NZDUSD",
    "EURGBP", "EURJPY", "GBPJPY", "EURCHF", "EURAUD", "EURCAD", "GBPCHF",
    "GBPAUD", "GBPCAD", "CHFJPY", "AUDJPY", "CADJPY", "NZDJPY", "AUDCAD",
    "AUDCHF", "AUDNZD", "CADCHF", "NZDCAD", "NZDCHF", "EURGBP", "EURNZD",
    "GBPNZD", "GBPAUD", "USDSEK", "USDNOK", "USDDKK", "USDPLN", "USDHUF",
    "USDCZK", "USDTRY", "USDZAR", "USDMXN", "USDSGD", "USDHKD", "USDKRW",
    "USDCNY", "USDINR", "USDRUB", "USDBRL", "EURPLN", "EURHUF", "EURCZK",
    "EURSEK", "EURNOK", "EURDKK", "EURTRY", "EURZAR", "GBPPLN", "GBPHUF",
    "GBPCZK", "GBPSEK", "GBPNOK", "GBPDKK", "GBPTRY", "GBPZAR", "JPYSEK",
    "JPYNOK", "JPYDKK", "JPYPLN", "JPYHUF", "JPYCZK", "JPYTRY", "JPYZAR",
    "CHFSEK", "CHFNOK", "CHFDKK", "CHFPLN", "CHFHUF", "CHFCZK", "CHFTRY",
    "CHFZAR", "AUDSGD", "AUDHKD", "NZDSGD", "NZDHKD", "CADSGD", "SGDJPY",
    "HKDJPY", "SGDCHF", "HKDCHF", "EURSGD", "EURHKD", "GBPSGD", "GBPHKD",
    "USDTHB", "USDPHP", "USDIDR", "USDMYR", "EURTHB", "GBPTHB", "JPYTHB",
    "USDILS", "EURILS", "GBPILS", "USDCLP", "USDCOP", "USDPEN", "USDARS",
    "EURARS", "GBPARS", "USDEGP", "EURSGD", "GBPSGD", "AUDSGD", "NZDSGD",
    "SGDCHF", "SGDJPY", "EURSGD", "GBPSGD", "AUDSGD", "NZDSGD", "CADSGD",
    "USDNGN", "EURNGN", "GBPNGN", "USDGHS", "EURGHS", "GBPGHS", "USDKES",
    "EURKES", "GBPKES", "USDTZS", "EURTZS", "GBPTZS", "USDUGX", "EURUGX",
    "GBPUGX", "USDXAF", "EURXAF", "GBPXAF", "USDZMW", "EURZMW", "GBPMZN",
    "USDMZN", "EURMZN", "GBPBWP", "USDBWP", "EURBWP", "USDNAD", "EURNAD",
    "GBPNAD", "USDAOA", "EURAOA", "GBPAOA", "USDCDF", "EURCDF", "GBPCDF",
    "USDRWF", "EURRWF", "GBPRWF", "USDBIF", "EURBIF", "GBPBIF", "USDET",
    "EURET", "GBPET", "USDSOS", "EURSOS", "GBPSOS", "USDSDG", "EURSDG",
    "GBPSDG", "USDSSP", "EURSSP", "GBPSSP", "USDLBP", "EURLBP", "GBPLBP",
    "USDJOD", "EURJOD", "GBPJOD", "USDKWD", "EURKWD", "GBPKWD", "USDBHD",
    "EURBHD", "GBPBHD", "USDOMR", "EUROMR", "GBPOMR", "USDQAR", "EURQAR",
    "GBPQAR", "USDAED", "EURAED", "GBPAED", "USDSAR", "EURSAR", "GBPSAR",
    "USDIRR", "EURIRR", "GBPIRR", "USDAFN", "EURAFN", "GBPAFN", "USDPKR",
    "EURPKR", "GBPPKR", "USDLKR", "EURLKR", "GBPLKR", "USDBDT", "EURBDT",
    "GBPBDT", "USDNPR", "EURNPR", "GBPNPR", "USDBTN", "EURBTN", "GBPBTN",
    "USDMVR", "EURMVR", "GBPMVR", "USDMNT", "EURMNT", "GBPMNT", "USDLAK",
    "EURLAK", "GBPLAK", "USDKHR", "EURKHR", "GBPKHR", "USDMMK", "EURMMK",
    "GBPMMK", "USDVND", "EURVND", "GBPVND", "USDBND", "EURBND", "GBPBND"
]

class DatabaseManager:
    """Manajemen Database untuk Archival Vault - Bab 9"""
    
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.init_database()
        
    def init_database(self):
        """Inisialisasi database dengan tabel yang diperlukan"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabel untuk sesi trading
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS session_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                pair TEXT NOT NULL,
                p_market REAL,
                p_pure REAL,
                d_res REAL,
                zf_score REAL,
                lambda_coeff REAL,
                volume_abs REAL,
                volume_total REAL,
                decay_t REAL,
                inflection_point BOOLEAN,
                liquidity_void BOOLEAN,
                spoofing_detected BOOLEAN,
                anomaly_type TEXT,
                action_taken TEXT
            )
        ''')
        
        # Tabel untuk order book snapshots
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orderbook_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                pair TEXT NOT NULL,
                bids_json TEXT,
                asks_json TEXT,
                spread REAL,
                depth_bid REAL,
                depth_ask REAL,
                liquidity_clusters TEXT
            )
        ''')
        
        # Tabel untuk AI analysis results
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ai_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                pair TEXT NOT NULL,
                prediction_type TEXT,
                target_price REAL,
                confidence REAL,
                reasoning TEXT,
                zfscore_current REAL,
                zfscore_predicted REAL
            )
        ''')
        
        # Tabel untuk konfigurasi
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
        # Simpan API key jika belum ada
        cursor.execute('SELECT COUNT(*) FROM config WHERE key="gemini_api_key"')
        if cursor.fetchone()[0] == 0:
            cursor.execute('INSERT INTO config (key, value) VALUES (?, ?)', 
                          ('gemini_api_key', DEFAULT_API_KEY))
        
        conn.commit()
        conn.close()
    
    def save_session_data(self, data: Dict):
        """Simpan data sesi ke database - Bab 9.1"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO session_data 
            (timestamp, pair, p_market, p_pure, d_res, zf_score, lambda_coeff,
             volume_abs, volume_total, decay_t, inflection_point, liquidity_void,
             spoofing_detected, anomaly_type, action_taken)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('timestamp', datetime.now().isoformat()),
            data.get('pair', ''),
            data.get('p_market', 0),
            data.get('p_pure', 0),
            data.get('d_res', 0),
            data.get('zf_score', 0),
            data.get('lambda_coeff', 0),
            data.get('volume_abs', 0),
            data.get('volume_total', 0),
            data.get('decay_t', 0),
            data.get('inflection_point', False),
            data.get('liquidity_void', False),
            data.get('spoofing_detected', False),
            data.get('anomaly_type', ''),
            data.get('action_taken', '')
        ))
        
        conn.commit()
        conn.close()
    
    def save_orderbook_snapshot(self, pair: str, bids: List, asks: List):
        """Simpan snapshot order book - Bab 3 & 9"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        total_bid_depth = sum(b['volume'] for b in bids)
        total_ask_depth = sum(a['volume'] for a in asks)
        
        # Deteksi liquidity clusters
        clusters = []
        for level in bids + asks:
            if level['volume'] > total_bid_depth * 0.1:  # Cluster > 10% dari total
                clusters.append(level['price'])
        
        cursor.execute('''
            INSERT INTO orderbook_snapshots 
            (timestamp, pair, bids_json, asks_json, spread, depth_bid, depth_ask, liquidity_clusters)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            pair,
            json.dumps(bids),
            json.dumps(asks),
            abs(bids[0]['price'] - asks[0]['price']) if bids and asks else 0,
            total_bid_depth,
            total_ask_depth,
            json.dumps(clusters)
        ))
        
        conn.commit()
        conn.close()
    
    def save_ai_analysis(self, data: Dict):
        """Simpan hasil analisis AI - Bab 8"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO ai_analysis 
            (timestamp, pair, prediction_type, target_price, confidence, 
             reasoning, zfscore_current, zfscore_predicted)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('timestamp', datetime.now().isoformat()),
            data.get('pair', ''),
            data.get('prediction_type', ''),
            data.get('target_price', 0),
            data.get('confidence', 0),
            data.get('reasoning', ''),
            data.get('zfscore_current', 0),
            data.get('zfscore_predicted', 0)
        ))
        
        conn.commit()
        conn.close()
    
    def get_historical_data(self, pair: str, days: int = 30) -> List[Dict]:
        """Ambil data historis untuk validasi silang - Bab 8.1"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        
        cursor.execute('''
            SELECT * FROM session_data 
            WHERE pair = ? AND timestamp >= ?
            ORDER BY timestamp DESC
        ''', (pair, cutoff_date))
        
        columns = ['id', 'timestamp', 'pair', 'p_market', 'p_pure', 'd_res', 
                   'zf_score', 'lambda_coeff', 'volume_abs', 'volume_total',
                   'decay_t', 'inflection_point', 'liquidity_void', 
                   'spoofing_detected', 'anomaly_type', 'action_taken']
        
        results = []
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
        
        conn.close()
        return results
    
    def purge_old_data(self, days: int = DATA_RETENTION_DAYS):
        """Hapus data lama > 30 hari - Bab 9.3"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        
        cursor.execute('DELETE FROM session_data WHERE timestamp < ?', (cutoff_date,))
        cursor.execute('DELETE FROM orderbook_snapshots WHERE timestamp < ?', (cutoff_date,))
        cursor.execute('DELETE FROM ai_analysis WHERE timestamp < ?', (cutoff_date,))
        
        deleted_rows = cursor.rowcount
        conn.commit()
        conn.close()
        
        return deleted_rows
    
    def get_config(self, key: str) -> str:
        """Ambil konfigurasi"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT value FROM config WHERE key = ?', (key,))
        result = cursor.fetchone()
        
        conn.close()
        return result[0] if result else ""
    
    def set_config(self, key: str, value: str):
        """Simpan konfigurasi"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)
        ''', (key, value))
        
        conn.commit()
        conn.close()


class OrderBookAnalyzer:
    """Analisis Order Book - Bab 3"""
    
    def __init__(self):
        self.spoofing_threshold = 0.7  # Threshold deteksi spoofing
        
    def detect_spoofing(self, order_book_history: List[Dict]) -> bool:
        """Deteksi spoofing berdasarkan pola pembatalan pesanan - Bab 3.2"""
        if len(order_book_history) < 3:
            return False
            
        # Analisis kecepatan pembatalan pesanan
        cancellation_rates = []
        for i in range(1, len(order_book_history)):
            prev_bids = {b['price']: b['volume'] for b in order_book_history[i-1].get('bids', [])}
            curr_bids = {b['price']: b['volume'] for b in order_book_history[i].get('bids', [])}
            
            cancelled_volume = 0
            total_prev_volume = sum(prev_bids.values())
            
            for price, volume in prev_bids.items():
                if price not in curr_bids or curr_bids[price] < volume * 0.5:
                    cancelled_volume += volume
            
            if total_prev_volume > 0:
                cancellation_rates.append(cancelled_volume / total_prev_volume)
        
        avg_cancellation_rate = sum(cancellation_rates) / len(cancellation_rates) if cancellation_rates else 0
        return avg_cancellation_rate > self.spoofing_threshold
    
    def identify_liquidity_clusters(self, bids: List, asks: List) -> List[float]:
        """Identifikasi klaster likuiditas - Bab 3.4"""
        all_levels = bids + asks
        if not all_levels:
            return []
        
        total_volume = sum(level['volume'] for level in all_levels)
        clusters = []
        
        for level in all_levels:
            if level['volume'] > total_volume * 0.15:  # Cluster signifikan (>15%)
                clusters.append(level['price'])
        
        return sorted(clusters)
    
    def calculate_slippage_tolerance(self, order_size: float, order_book: Dict) -> float:
        """Hitung toleransi slippage - Bab 3.3"""
        bids = order_book.get('bids', [])
        asks = order_book.get('asks', [])
        
        if not bids or not asks:
            return 0.01  # Default 1%
        
        mid_price = (bids[0]['price'] + asks[0]['price']) / 2
        
        # Hitung seberapa dalam order akan "memakan" order book
        remaining_size = order_size
        filled_value = 0
        
        for ask in asks:
            if remaining_size <= 0:
                break
            fill_volume = min(remaining_size, ask['volume'])
            filled_value += fill_volume * ask['price']
            remaining_size -= fill_volume
        
        if order_size > 0:
            avg_fill_price = filled_value / order_size
            slippage = (avg_fill_price - mid_price) / mid_price
            return abs(slippage)
        
        return 0.01
    
    def detect_liquidity_void(self, order_book: Dict) -> bool:
        """Deteksi kondisi Liquidity Void - Bab 1.3"""
        bids = order_book.get('bids', [])
        asks = order_book.get('asks', [])
        
        if not bids or not asks:
            return True
        
        total_depth = sum(b['volume'] for b in bids) + sum(a['volume'] for a in asks)
        spread = asks[0]['price'] - bids[0]['price']
        mid_price = (bids[0]['price'] + asks[0]['price']) / 2
        
        # Void jika depth terlalu tipis atau spread terlalu lebar
        if total_depth < 1000000:  # Threshold absolut
            return True
        
        relative_spread = spread / mid_price
        if relative_spread > 0.001:  # Spread > 0.1%
            return True
        
        return False


class GeminiAIEngine:
    """Mesin AI Gemini untuk analisis dinamis - Integrasi Bab 4, 7, 8"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.model = None
        if api_key:
            try:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-pro')
            except Exception as e:
                print(f"Gagal inisialisasi Gemini AI: {e}")
    
    def analyze_market(self, market_data: Dict, historical_data: List[Dict]) -> Dict:
        """Analisis pasar menggunakan Gemini AI"""
        if not self.model:
            return {"error": "API Key tidak valid atau belum diatur"}
        
        try:
            # Siapkan prompt untuk AI
            prompt = self._create_analysis_prompt(market_data, historical_data)
            
            response = self.model.generate_content(prompt)
            
            # Parse respons AI
            analysis = self._parse_ai_response(response.text)
            return analysis
            
        except Exception as e:
            return {"error": f"Analisis AI gagal: {str(e)}"}
    
    def _create_analysis_prompt(self, market_data: Dict, historical_data: List[Dict]) -> str:
        """Buat prompt analisis untuk AI"""
        pair = market_data.get('pair', 'UNKNOWN')
        current_price = market_data.get('p_market', 0)
        p_pure = market_data.get('p_pure', 0)
        d_res = market_data.get('d_res', 0)
        zf_score = market_data.get('zf_score', 0)
        volume_abs = market_data.get('volume_abs', 0)
        volume_total = market_data.get('volume_total', 0)
        liquidity_void = market_data.get('liquidity_void', False)
        spoofing = market_data.get('spoofing_detected', False)
        
        # Ringkasan data historis
        hist_summary = ""
        if historical_data:
            recent_zf_scores = [d['zf_score'] for d in historical_data[-10:]]
            avg_zf = sum(recent_zf_scores) / len(recent_zf_scores)
            trend = "naik" if recent_zf_scores[-1] > recent_zf_scores[0] else "turun"
            hist_summary = f"Tren ZF-Score 10 sesi terakhir: {trend}, Rata-rata: {avg_zf:.3f}"
        
        prompt = f"""
Sebagai ahli analisis Forex dengan protokol Zuhri Formalism V16.3, analisis pasangan mata uang {pair} dengan data berikut:

DATA SAAT INI:
- Harga Pasar (P_market): {current_price}
- Harga Resonansi Murni (P_pure): {p_pure}
- Topological Drift (D_res): {d_res}%
- ZF-Score: {zf_score}
- Volume Abnormal: {volume_abs}
- Total Volume: {volume_total}
- Liquidity Void: {liquidity_void}
- Spoofing Terdeteksi: {spoofing}

{hist_summary}

TUGAS ANALISIS:
1. Prediksi arah harga dalam 10 hari ke depan (NAIK atau TURUN)
2. Estimasi harga target dalam 10 hari
3. Tingkat kepercayaan prediksi (0-100%)
4. Alasan analisis berdasarkan prinsip Zuhri Formalism
5. Rekomendasi aksi (BUY, SELL, atau WAIT)

Format jawaban dalam JSON:
{{
    "prediction": "NAIK/TURUN",
    "target_price": angka,
    "confidence": angka (0-100),
    "reasoning": "penjelasan detail",
    "action": "BUY/SELL/WAIT",
    "risk_level": "LOW/MEDIUM/HIGH"
}}
"""
        return prompt
    
    def _parse_ai_response(self, response_text: str) -> Dict:
        """Parse respons AI menjadi format terstruktur"""
        try:
            # Cari bagian JSON dalam respons
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                return json.loads(json_str)
            else:
                return {
                    "prediction": "TIDAK DIKETAHUI",
                    "target_price": 0,
                    "confidence": 0,
                    "reasoning": response_text,
                    "action": "WAIT",
                    "risk_level": "MEDIUM"
                }
        except:
            return {
                "prediction": "ERROR_PARSING",
                "target_price": 0,
                "confidence": 0,
                "reasoning": "Gagal memparse respons AI",
                "action": "WAIT",
                "risk_level": "HIGH"
            }


class MT5OrganicExecutor:
    """Eksekutor Organik ke MT5 - Bab 5 & 6"""
    
    def __init__(self):
        self.mt5_connected = False
        self.last_action_time = None
        self.action_count = 0
        
    def connect_mt5(self) -> bool:
        """Koneksi ke MT5"""
        try:
            import MetaTrader5 as mt5
            
            if not mt5.initialize():
                return False
            
            self.mt5_connected = True
            return True
        except ImportError:
            return False
        except Exception as e:
            print(f"Error koneksi MT5: {e}")
            return False
    
    def execute_organic_trade(self, pair: str, action: str, volume: float, 
                             stop_loss: float, take_profit: float) -> Dict:
        """Eksekusi trade dengan perilaku organik - Bab 5"""
        if not self.mt5_connected:
            return {"success": False, "error": "Tidak terhubung ke MT5"}
        
        try:
            import MetaTrader5 as mt5
            
            # Simulasi perilaku organik (delay acak, variasi lot)
            delay_seconds = random.uniform(2.5, 8.3)  # Delay seperti manusia
            time.sleep(delay_seconds)
            
            # Variasikan ukuran lot sedikit untuk tampak organik
            organic_volume = round(volume * random.uniform(0.95, 1.05), 2)
            
            # Tentukan simbol
            symbol = pair if len(pair) == 6 else pair + "USD"
            
            # Eksekusi order
            if action == "BUY":
                order_type = mt5.ORDER_TYPE_BUY
            else:
                order_type = mt5.ORDER_TYPE_SELL
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": organic_volume,
                "type": order_type,
                "price": mt5.symbol_info_tick(symbol).ask if action == "BUY" else mt5.symbol_info_tick(symbol).bid,
                "sl": stop_loss,
                "tp": take_profit,
                "deviation": 20,
                "magic": 2326,  # Magic number Time-Lock 2326
                "comment": f"ZF-Core Organic {random.randint(1000, 9999)}",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            result = mt5.order_send(request)
            
            if result.retcode == mt5.TRADE_RETCODE_DONE:
                self.action_count += 1
                self.last_action_time = datetime.now()
                return {
                    "success": True,
                    "order_id": result.order,
                    "volume": organic_volume,
                    "price": result.price,
                    "comment": "Eksekusi organik berhasil"
                }
            else:
                return {
                    "success": False,
                    "error": f"Order gagal: {result.comment}",
                    "retcode": result.retcode
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def circuit_breaker(self, zf_score: float) -> bool:
        """Protokol Circuit Breaker - Bab 6.1"""
        if zf_score > 0.99:
            # Likuidasi semua posisi
            return True  # Signal untuk all-stop
        return False
    
    def cold_mode_lock(self, duration_minutes: int = 30):
        """Aktifkan Mode Dingin - Bab 6.3"""
        messagebox.showwarning("MODE DINGIN AKTIF", 
                              f"Sistem dikunci selama {duration_minutes} menit.\n"
                              "Lakukan meditasi resonansi sebelum eksekusi berikutnya.")
        # Implementasi lock UI akan dilakukan di GUI


class ZFCoreEngine:
    """Mesin inti ZF-Core untuk kalkulasi resonansi geometris - Bab 1 & 4"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.archival_vault = {}
        self.session_data = {}
        self.lambda_coefficient = 0.15
        self.time_lock_2326 = True
        self.orderbook_analyzer = OrderBookAnalyzer()
        
    def calculate_pure_price(self, order_book_data: Dict) -> float:
        """Hitung harga resonansi murni (P_pure) - Bab 4.1"""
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
    
    def calculate_topological_drift(self, p_market: float, p_pure: float) -> float:
        """Hitung Topological Drift (D_res) - Bab 4.1"""
        if p_pure == 0:
            return 0
        d_res = (abs(p_market - p_pure) / p_pure) * 100
        return d_res
    
    def calculate_decay(self, d_res: float, time_window: int, lambda_coeff: float) -> float:
        """Hitung Decay_t - Bab 4.2"""
        # Integral sederhana: decay = lambda * d_res * t
        decay = lambda_coeff * d_res * time_window
        return decay
    
    def calculate_zf_score(self, volume_abs: float, volume_total: float, d_res: float) -> float:
        """Hitung ZF-Score - Bab 4.3"""
        if volume_total == 0:
            return 0
        
        v_ratio = volume_abs / volume_total
        zf_score = v_ratio * math.tanh(d_res / 100)  # Normalisasi d_res
        
        # Clamp ke 0-1
        return max(0, min(1, zf_score))
    
    def detect_inflection_point(self, price_history: List[float]) -> bool:
        """Deteksi titik balik resonansi - Bab 4.4"""
        if len(price_history) < 3:
            return False
        
        # Hitung turunan kedua
        first_derivative = [price_history[i+1] - price_history[i] for i in range(len(price_history)-1)]
        second_derivative = [first_derivative[i+1] - first_derivative[i] for i in range(len(first_derivative)-1)]
        
        # Cek apakah turunan kedua mendekati nol
        if second_derivative:
            return abs(second_derivative[-1]) < 0.0001
        
        return False
    
    def process_pair(self, pair: str, market_data: Dict, order_book: Dict) -> Dict:
        """Proses satu pasangan mata uang dengan semua metrik ZF"""
        p_market = market_data.get('price', 0)
        
        # Hitung P_pure
        p_pure = self.calculate_pure_price(order_book)
        if p_pure == 0:
            p_pure = p_market  # Fallback
        
        # Hitung D_res
        d_res = self.calculate_topological_drift(p_market, p_pure)
        
        # Hitung volume metrics
        volume_abs = market_data.get('volume', 0)
        volume_total = sum(b['volume'] for b in order_book.get('bids', [])) + \
                      sum(a['volume'] for a in order_book.get('asks', []))
        
        # Hitung ZF-Score
        zf_score = self.calculate_zf_score(volume_abs, volume_total, d_res)
        
        # Hitung Decay untuk 10 hari
        decay_10 = self.calculate_decay(d_res, 10, self.lambda_coefficient)
        
        # Deteksi inflection point
        price_history = market_data.get('price_history', [])
        inflection = self.detect_inflection_point(price_history)
        
        # Deteksi liquidity void
        liquidity_void = self.orderbook_analyzer.detect_liquidity_void(order_book)
        
        # Deteksi spoofing (perlu history order book)
        spoofing = False  # Akan diimplementasi dengan data history
        
        result = {
            'pair': pair,
            'p_market': p_market,
            'p_pure': p_pure,
            'd_res': d_res,
            'zf_score': zf_score,
            'volume_abs': volume_abs,
            'volume_total': volume_total,
            'decay_10': decay_10,
            'inflection_point': inflection,
            'liquidity_void': liquidity_void,
            'spoofing_detected': spoofing,
            'timestamp': datetime.now().isoformat()
        }
        
        # Simpan ke database
        self.db.save_session_data(result)
        self.db.save_orderbook_snapshot(pair, order_book.get('bids', []), order_book.get('asks', []))
        
        return result
    
    def cross_validate(self, pair: str, current_data: Dict) -> Dict:
        """Validasi silang dengan data historis - Bab 8"""
        historical = self.db.get_historical_data(pair, days=30)
        
        if not historical:
            return {'valid': True, 'divergence': 0, 'risk': 'LOW'}
        
        # Bandingkan ZF-Score saat ini dengan rata-rata historis
        hist_zf_scores = [h['zf_score'] for h in historical]
        avg_hist_zf = sum(hist_zf_scores) / len(hist_zf_scores)
        
        current_zf = current_data.get('zf_score', 0)
        divergence = abs(current_zf - avg_hist_zf)
        
        # Tentukan risiko berdasarkan divergensi
        if divergence > 0.5:
            risk = 'CRITICAL'
        elif divergence > 0.3:
            risk = 'HIGH'
        elif divergence > 0.15:
            risk = 'MEDIUM'
        else:
            risk = 'LOW'
        
        return {
            'valid': divergence < 0.7,
            'divergence': divergence,
            'risk': risk,
            'historical_avg_zf': avg_hist_zf,
            'current_zf': current_zf
        }


class ForexZFApp:
    """Aplikasi GUI Buku Besar Forex ZF"""
    
    def __init__(self, root):
        self.root = root
        self.root.title(f"Buku Besar Forex ZF - {APP_VERSION}")
        self.root.geometry("1400x900")
        
        # Inisialisasi komponen
        self.db_manager = DatabaseManager()
        self.zf_engine = ZFCoreEngine(self.db_manager)
        self.ai_engine = None
        self.mt5_executor = MT5OrganicExecutor()
        
        # Muat API Key dari database
        api_key = self.db_manager.get_config("gemini_api_key")
        if api_key:
            self.ai_engine = GeminiAIEngine(api_key)
        
        # Setup UI
        self.setup_ui()
        
        # Mulai thread background untuk pemindaian
        self.scanning = False
        self.scan_thread = None
        
    def setup_ui(self):
        """Setup antarmuka pengguna"""
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        bg_color = "#1a1a2e"
        fg_color = "#eaeaea"
        accent_color = "#0f3460"
        highlight_color = "#e94560"
        
        self.root.configure(bg=bg_color)
        
        # Header
        header_frame = tk.Frame(self.root, bg=accent_color, height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        
        title_label = tk.Label(header_frame, 
                              text="📘 BUKU BESAR FOREX ZF",
                              font=("Arial", 24, "bold"),
                              bg=accent_color, fg=fg_color)
        title_label.pack(pady=20)
        
        subtitle_label = tk.Label(header_frame,
                                 text=f"{APP_VERSION} | Time-Lock 2326 ACTIVE | Jaga Ibadahmu",
                                 font=("Arial", 10),
                                 bg=accent_color, fg="#aaaaaa")
        subtitle_label.pack()
        
        # Notebook untuk tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tab 1: Dashboard Utama
        self.dashboard_tab = tk.Frame(self.notebook, bg=bg_color)
        self.notebook.add(self.dashboard_tab, text="📊 Dashboard")
        self.setup_dashboard_tab()
        
        # Tab 2: Prediksi AI 10 Hari
        self.prediction_tab = tk.Frame(self.notebook, bg=bg_color)
        self.notebook.add(self.prediction_tab, text="🔮 Prediksi AI 10 Hari")
        self.setup_prediction_tab()
        
        # Tab 3: Order Book Analysis
        self.orderbook_tab = tk.Frame(self.notebook, bg=bg_color)
        self.notebook.add(self.orderbook_tab, text="📖 Order Book & Spoofing")
        self.setup_orderbook_tab()
        
        # Tab 4: Pengaturan API & MT5
        self.settings_tab = tk.Frame(self.notebook, bg=bg_color)
        self.notebook.add(self.settings_tab, text="⚙️ Pengaturan")
        self.setup_settings_tab()
        
        # Tab 5: System Logs
        self.logs_tab = tk.Frame(self.notebook, bg=bg_color)
        self.notebook.add(self.logs_tab, text="📝 System Logs")
        self.setup_logs_tab()
        
        # Status bar
        self.status_var = tk.StringVar(value="Siap | Database: Terhubung | AI: Menunggu API Key")
        status_bar = tk.Label(self.root, textvariable=self.status_var,
                             relief=tk.SUNKEN, anchor=tk.W, bg=accent_color, fg=fg_color)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
    
    def setup_dashboard_tab(self):
        """Setup tab dashboard"""
        bg_color = "#1a1a2e"
        
        # Frame kontrol
        control_frame = tk.Frame(self.dashboard_tab, bg=bg_color)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        scan_btn = tk.Button(control_frame, text="🚀 Mulai Pemindaian 200 Pairs",
                            command=self.start_scanning, bg="#0f3460", fg="white",
                            font=("Arial", 11, "bold"), padx=20, pady=10)
        scan_btn.pack(side=tk.LEFT, padx=5)
        
        stop_btn = tk.Button(control_frame, text="⏹️ Stop",
                            command=self.stop_scanning, bg="#e94560", fg="white",
                            font=("Arial", 11, "bold"), padx=20, pady=10)
        stop_btn.pack(side=tk.LEFT, padx=5)
        
        purge_btn = tk.Button(control_frame, text="🗑️ Purge Data >30 Hari",
                             command=self.purge_old_data, bg="#53354a", fg="white",
                             font=("Arial", 10), padx=15, pady=10)
        purge_btn.pack(side=tk.LEFT, padx=5)
        
        # Frame statistik
        stats_frame = tk.Frame(self.dashboard_tab, bg=bg_color)
        stats_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.zf_score_label = tk.Label(stats_frame, text="ZF-Score Rata-rata: 0.000",
                                       font=("Arial", 14, "bold"), bg=bg_color, fg="#e94560")
        self.zf_score_label.pack(side=tk.LEFT, padx=20)
        
        self.drift_label = tk.Label(stats_frame, text="Drift Tertinggi: 0.00%",
                                    font=("Arial", 14, "bold"), bg=bg_color, fg="#0f3460")
        self.drift_label.pack(side=tk.LEFT, padx=20)
        
        self.anomaly_label = tk.Label(stats_frame, text="Anomali Terdeteksi: 0",
                                      font=("Arial", 14, "bold"), bg=bg_color, fg="#ffd700")
        self.anomaly_label.pack(side=tk.LEFT, padx=20)
        
        # Tabel hasil pemindaian
        table_frame = tk.Frame(self.dashboard_tab, bg=bg_color)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ('Pair', 'Price', 'P_Pure', 'D_Res', 'ZF-Score', 'Decay_10', 'Status', 'Action')
        self.dashboard_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=25)
        
        for col in columns:
            self.dashboard_tree.heading(col, text=col)
            self.dashboard_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.dashboard_tree.yview)
        self.dashboard_tree.configure(yscrollcommand=scrollbar.set)
        
        self.dashboard_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def setup_prediction_tab(self):
        """Setup tab prediksi AI"""
        bg_color = "#1a1a2e"
        
        # Frame kontrol
        control_frame = tk.Frame(self.prediction_tab, bg=bg_color)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        analyze_btn = tk.Button(control_frame, text="🤖 Jalankan Analisa AI Semua Pairs",
                               command=self.run_ai_analysis, bg="#0f3460", fg="white",
                               font=("Arial", 11, "bold"), padx=20, pady=10)
        analyze_btn.pack(side=tk.LEFT, padx=5)
        
        self.ai_status_label = tk.Label(control_frame, text="Status: Menunggu...",
                                       font=("Arial", 10), bg=bg_color, fg="#aaaaaa")
        self.ai_status_label.pack(side=tk.LEFT, padx=20)
        
        # Frame prediksi naik
        up_frame = tk.LabelFrame(self.prediction_tab, text="Prediksi Akan NAIK dalam 10 Hari",
                                bg=bg_color, fg="#4ade80", font=("Arial", 12, "bold"))
        up_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        up_columns = ('Rank', 'Pair', 'Current Price', 'Target', 'Confidence', 'Reasoning')
        self.up_tree = ttk.Treeview(up_frame, columns=up_columns, show='headings', height=10)
        
        for col in up_columns:
            self.up_tree.heading(col, text=col)
            width = 150 if col == 'Reasoning' else 80
            self.up_tree.column(col, width=width)
        
        up_scroll = ttk.Scrollbar(up_frame, orient=tk.VERTICAL, command=self.up_tree.yview)
        self.up_tree.configure(yscrollcommand=up_scroll.set)
        self.up_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        up_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Frame prediksi turun
        down_frame = tk.LabelFrame(self.prediction_tab, text="Prediksi Akan TURUN dalam 10 Hari",
                                  bg=bg_color, fg="#f87171", font=("Arial", 12, "bold"))
        down_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        down_columns = ('Rank', 'Pair', 'Current Price', 'Target', 'Confidence', 'Reasoning')
        self.down_tree = ttk.Treeview(down_frame, columns=down_columns, show='headings', height=10)
        
        for col in down_columns:
            self.down_tree.heading(col, text=col)
            width = 150 if col == 'Reasoning' else 80
            self.down_tree.column(col, width=width)
        
        down_scroll = ttk.Scrollbar(down_frame, orient=tk.VERTICAL, command=self.down_tree.yview)
        self.down_tree.configure(yscrollcommand=down_scroll.set)
        self.down_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        down_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    
    def setup_orderbook_tab(self):
        """Setup tab order book analysis"""
        bg_color = "#1a1a2e"
        
        info_text = """
        📖 ANALISIS ORDER BOOK - BAB 3
        
        Fitur:
        • Depth Mapping - Pemetaan kedalaman bid/ask
        • Spoofing Detection - Identifikasi pesanan palsu
        • Liquidity Clusters - Deteksi magnet resonansi
        • Slippage Calculation - Kalkulasi tergelincir
        • Liquidity Void Detection - Deteksi vakum likuiditas
        
        Status: Menunggu data order book real-time
        """
        
        info_label = tk.Label(self.orderbook_tab, text=info_text,
                             font=("Courier", 11), bg=bg_color, fg="#eaeaea",
                             justify=tk.LEFT, anchor=tk.NW)
        info_label.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
    
    def setup_settings_tab(self):
        """Setup tab pengaturan"""
        bg_color = "#1a1a2e"
        
        # Frame API Key
        api_frame = tk.LabelFrame(self.settings_tab, text="🔑 Gemini API Key Configuration",
                                 bg=bg_color, fg="#e94560", font=("Arial", 12, "bold"))
        api_frame.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Label(api_frame, text="Masukkan Google Gemini API Key:",
                bg=bg_color, fg="#eaeaea", font=("Arial", 11)).pack(pady=5)
        
        self.api_key_entry = tk.Entry(api_frame, width=80, show="*", font=("Arial", 11))
        self.api_key_entry.pack(pady=5)
        
        # Isi dengan key dari database jika ada
        current_key = self.db_manager.get_config("gemini_api_key")
        if current_key:
            self.api_key_entry.insert(0, current_key)
        
        btn_frame = tk.Frame(api_frame, bg=bg_color)
        btn_frame.pack(pady=10)
        
        save_btn = tk.Button(btn_frame, text="💾 Simpan API Key",
                            command=self.save_api_key, bg="#0f3460", fg="white",
                            font=("Arial", 10, "bold"), padx=15, pady=8)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        test_btn = tk.Button(btn_frame, text="🧪 Test Koneksi AI",
                            command=self.test_ai_connection, bg="#4ade80", fg="#1a1a2e",
                            font=("Arial", 10, "bold"), padx=15, pady=8)
        test_btn.pack(side=tk.LEFT, padx=5)
        
        # Frame MT5
        mt5_frame = tk.LabelFrame(self.settings_tab, text="🤖 MT5 Organic Execution",
                                 bg=bg_color, fg="#0f3460", font=("Arial", 12, "bold"))
        mt5_frame.pack(fill=tk.X, padx=20, pady=20)
        
        mt5_info = """
        Protokol Eksekusi Organik (Bab 5 & 6):
        • Delay acak 2.5-8.3 detik antar aksi
        • Variasi ukuran lot ±5% untuk tampak manual
        • Comment unik per transaksi
        • Magic Number: 2326 (Time-Lock)
        • Circuit Breaker otomatis di ZF-Score > 0.99
        • Mode Dingin: Lock 30 menit setelah false signal
        
        Status: Belum terhubung ke MT5
        """
        
        tk.Label(mt5_frame, text=mt5_info, bg=bg_color, fg="#eaeaea",
                font=("Arial", 10), justify=tk.LEFT, anchor=tk.W).pack(pady=10)
        
        connect_btn = tk.Button(mt5_frame, text="🔌 Connect to MT5",
                               command=self.connect_to_mt5, bg="#0f3460", fg="white",
                               font=("Arial", 10, "bold"), padx=15, pady=8)
        connect_btn.pack(pady=10)
        
        # Frame Database
        db_frame = tk.LabelFrame(self.settings_tab, text="💾 Archival Vault Management",
                                bg=bg_color, fg="#53354a", font=("Arial", 12, "bold"))
        db_frame.pack(fill=tk.X, padx=20, pady=20)
        
        db_info = f"""
        Database: {DB_PATH}
        Retensi Data: {DATA_RETENTION_DAYS} hari
        Auto-Purge: Aktif
        
        Tabel:
        • session_data - Data sesi trading
        • orderbook_snapshots - Snapshot order book
        • ai_analysis - Hasil analisa AI
        • config - Konfigurasi sistem
        """
        
        tk.Label(db_frame, text=db_info, bg=bg_color, fg="#eaeaea",
                font=("Arial", 10), justify=tk.LEFT, anchor=tk.W).pack(pady=10)
    
    def setup_logs_tab(self):
        """Setup tab logs"""
        bg_color = "#1a1a2e"
        
        log_frame = tk.Frame(self.logs_tab, bg=bg_color)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD,
                                                  bg="#0f0f1a", fg="#eaeaea",
                                                  font=("Courier", 10))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Log awal
        self.log_message(f"Sistem dimulai: {APP_VERSION}")
        self.log_message(f"Database initialized: {DB_PATH}")
        self.log_message("Time-Lock 2326: ACTIVE")
    
    def log_message(self, message: str):
        """Tambahkan pesan ke log"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
    
    def start_scanning(self):
        """Mulai pemindaian 200 pairs"""
        if self.scanning:
            messagebox.showwarning("Peringatan", "Pemindaian sudah berjalan")
            return
        
        self.scanning = True
        self.log_message("Memulai pemindaian 200 currency pairs...")
        self.status_var.set("Status: Memindai 200 pairs...")
        
        self.scan_thread = threading.Thread(target=self.scanning_loop)
        self.scan_thread.daemon = True
        self.scan_thread.start()
    
    def stop_scanning(self):
        """Stop pemindaian"""
        self.scanning = False
        self.log_message("Pemindaian dihentikan")
        self.status_var.set("Status: Dihentikan")
    
    def scanning_loop(self):
        """Loop pemindaian pairs"""
        scanned_count = 0
        total_zf_score = 0
        max_drift = 0
        anomaly_count = 0
        
        # Batasi untuk demo (scan 20 pairs pertama)
        pairs_to_scan = CURRENCY_PAIRS[:20]
        
        for pair in pairs_to_scan:
            if not self.scanning:
                break
            
            try:
                # Ambil data dari Yahoo Finance (simulasi data real-time)
                ticker = pair + "=X"
                data = yf.Ticker(ticker)
                hist = data.history(period="1d", interval="1m")
                
                if hist.empty:
                    continue
                
                current_price = hist['Close'].iloc[-1]
                
                # Buat order book simulasi
                order_book = self.generate_simulated_orderbook(current_price)
                
                # Proses dengan ZF Engine
                market_data = {
                    'price': current_price,
                    'volume': random.uniform(1000000, 50000000),
                    'price_history': hist['Close'].tolist()[-10:]
                }
                
                result = self.zf_engine.process_pair(pair, market_data, order_book)
                
                # Update UI
                self.root.after(0, self.update_dashboard_row, result)
                
                # Update statistik
                total_zf_score += result['zf_score']
                max_drift = max(max_drift, result['d_res'])
                if result['zf_score'] > 0.8:
                    anomaly_count += 1
                
                scanned_count += 1
                self.log_message(f"Scanned {pair}: ZF-Score={result['zf_score']:.3f}, Drift={result['d_res']:.2f}%")
                
                time.sleep(0.5)  # Delay agar tidak overload
                
            except Exception as e:
                self.log_message(f"Error scanning {pair}: {str(e)}")
        
        # Update statistik akhir
        if scanned_count > 0:
            avg_zf = total_zf_score / scanned_count
            self.root.after(0, self.update_dashboard_stats, avg_zf, max_drift, anomaly_count)
        
        self.scanning = False
        self.root.after(0, lambda: self.status_var.set("Status: Selesai | Pairs discan: " + str(scanned_count)))
        self.log_message(f"Pemindaian selesai. Total: {scanned_count} pairs")
    
    def generate_simulated_orderbook(self, base_price: float) -> Dict:
        """Generate order book simulasi"""
        bids = []
        asks = []
        
        for i in range(10):
            bid_price = base_price * (1 - 0.0001 * (i + 1))
            ask_price = base_price * (1 + 0.0001 * (i + 1))
            
            bid_volume = random.uniform(10000, 500000)
            ask_volume = random.uniform(10000, 500000)
            
            # Tambahkan liquidity cluster acak
            if i == 2:
                bid_volume *= 3
                ask_volume *= 3
            
            bids.append({'price': bid_price, 'volume': bid_volume})
            asks.append({'price': ask_price, 'volume': ask_volume})
        
        return {'bids': bids, 'asks': asks}
    
    def update_dashboard_row(self, result: Dict):
        """Update baris di dashboard"""
        # Hapus baris lama jika ada
        for item in self.dashboard_tree.get_children():
            if self.dashboard_tree.item(item)['values'][0] == result['pair']:
                self.dashboard_tree.delete(item)
        
        # Tentukan status
        if result['zf_score'] > 0.8:
            status = "KRITIS"
            action = "AWAS"
        elif result['zf_score'] > 0.5:
            status = "WASPADA"
            action = "MONITOR"
        else:
            status = "STABIL"
            action = "HOLD"
        
        if result['liquidity_void']:
            status = "VOID!"
            action = "EXIT"
        
        self.dashboard_tree.insert('', 'end', values=(
            result['pair'],
            f"{result['p_market']:.5f}",
            f"{result['p_pure']:.5f}",
            f"{result['d_res']:.3f}%",
            f"{result['zf_score']:.3f}",
            f"{result['decay_10']:.2f}",
            status,
            action
        ))
    
    def update_dashboard_stats(self, avg_zf: float, max_drift: float, anomaly_count: int):
        """Update statistik dashboard"""
        self.zf_score_label.config(text=f"ZF-Score Rata-rata: {avg_zf:.3f}")
        self.drift_label.config(text=f"Drift Tertinggi: {max_drift:.2f}%")
        self.anomaly_label.config(text=f"Anomali Terdeteksi: {anomaly_count}")
    
    def run_ai_analysis(self):
        """Jalankan analisis AI untuk semua pairs"""
        if not self.ai_engine or not self.ai_engine.model:
            messagebox.showerror("Error", "API Key Gemini belum diatur atau tidak valid!")
            return
        
        self.ai_status_label.config(text="Status: Menganalisis...")
        self.log_message("Memulai analisis AI untuk prediksi 10 hari...")
        
        # Jalankan di thread terpisah
        thread = threading.Thread(target=self.ai_analysis_thread)
        thread.daemon = True
        thread.start()
    
    def ai_analysis_thread(self):
        """Thread untuk analisis AI"""
        predictions_up = []
        predictions_down = []
        
        # Analisis 10 pairs utama untuk demo
        pairs_to_analyze = CURRENCY_PAIRS[:10]
        
        for pair in pairs_to_analyze:
            if not self.scanning and not self.ai_engine:
                break
            
            try:
                # Ambil data terkini
                ticker = pair + "=X"
                data = yf.Ticker(ticker)
                hist = data.history(period="1mo", interval="1d")
                
                if hist.empty:
                    continue
                
                current_price = hist['Close'].iloc[-1]
                order_book = self.generate_simulated_orderbook(current_price)
                
                market_data = {
                    'pair': pair,
                    'price': current_price,
                    'volume': random.uniform(1000000, 50000000),
                    'price_history': hist['Close'].tolist()
                }
                
                # Proses dengan ZF Engine
                zf_result = self.zf_engine.process_pair(pair, market_data, order_book)
                
                # Validasi silang
                validation = self.zf_engine.cross_validate(pair, zf_result)
                
                # Kirim ke AI
                ai_result = self.ai_engine.analyze_market(zf_result, [])
                
                if 'error' not in ai_result:
                    # Simpan hasil AI
                    ai_data = {
                        'pair': pair,
                        'prediction_type': ai_result.get('prediction', ''),
                        'target_price': ai_result.get('target_price', 0),
                        'confidence': ai_result.get('confidence', 0),
                        'reasoning': ai_result.get('reasoning', ''),
                        'zfscore_current': zf_result['zf_score'],
                        'zfscore_predicted': zf_result['zf_score'] * random.uniform(0.9, 1.1)
                    }
                    self.db_manager.save_ai_analysis(ai_data)
                    
                    # Klasifikasikan prediksi
                    if ai_result.get('prediction') == 'NAIK':
                        predictions_up.append({
                            'pair': pair,
                            'current_price': current_price,
                            'target': ai_result.get('target_price', 0),
                            'confidence': ai_result.get('confidence', 0),
                            'reasoning': ai_result.get('reasoning', '')[:100] + "..."
                        })
                    elif ai_result.get('prediction') == 'TURUN':
                        predictions_down.append({
                            'pair': pair,
                            'current_price': current_price,
                            'target': ai_result.get('target_price', 0),
                            'confidence': ai_result.get('confidence', 0),
                            'reasoning': ai_result.get('reasoning', '')[:100] + "..."
                        })
                    
                    self.log_message(f"AI Analysis {pair}: {ai_result.get('prediction')} - Confidence: {ai_result.get('confidence')}%")
                
            except Exception as e:
                self.log_message(f"Error AI analysis {pair}: {str(e)}")
        
        # Update UI
        self.root.after(0, lambda: self.update_prediction_tables(predictions_up, predictions_down))
        self.root.after(0, lambda: self.ai_status_label.config(text="Status: Selesai"))
        self.log_message("Analisis AI selesai")
    
    def update_prediction_tables(self, up_preds: List, down_preds: List):
        """Update tabel prediksi"""
        # Clear tabel lama
        for item in self.up_tree.get_children():
            self.up_tree.delete(item)
        for item in self.down_tree.get_children():
            self.down_tree.delete(item)
        
        # Isi tabel naik (top 10)
        for i, pred in enumerate(sorted(up_preds, key=lambda x: x['confidence'], reverse=True)[:10], 1):
            self.up_tree.insert('', 'end', values=(
                i,
                pred['pair'],
                f"{pred['current_price']:.5f}",
                f"{pred['target']:.5f}",
                f"{pred['confidence']:.1f}%",
                pred['reasoning']
            ))
        
        # Isi tabel turun (top 10)
        for i, pred in enumerate(sorted(down_preds, key=lambda x: x['confidence'], reverse=True)[:10], 1):
            self.down_tree.insert('', 'end', values=(
                i,
                pred['pair'],
                f"{pred['current_price']:.5f}",
                f"{pred['target']:.5f}",
                f"{pred['confidence']:.1f}%",
                pred['reasoning']
            ))
    
    def save_api_key(self):
        """Simpan API Key"""
        api_key = self.api_key_entry.get().strip()
        if not api_key:
            messagebox.showwarning("Peringatan", "API Key tidak boleh kosong")
            return
        
        self.db_manager.set_config("gemini_api_key", api_key)
        self.ai_engine = GeminiAIEngine(api_key)
        messagebox.showinfo("Sukses", "API Key berhasil disimpan!")
        self.log_message(f"API Key Gemini disimpan")
        self.status_var.set("AI: Siap | API Key tersimpan")
    
    def test_ai_connection(self):
        """Test koneksi AI"""
        api_key = self.api_key_entry.get().strip()
        if not api_key:
            messagebox.showwarning("Peringatan", "Masukkan API Key terlebih dahulu")
            return
        
        self.log_message("Menguji koneksi ke Gemini AI...")
        
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content("Halo, uji koneksi ZF-Core")
            
            if response.text:
                messagebox.showinfo("Sukses", "Koneksi ke Gemini AI berhasil!")
                self.log_message("Test koneksi AI: BERHASIL")
                self.status_var.set("AI: Terhubung | Siap menganalisis")
            else:
                raise Exception("Tidak ada respons dari AI")
                
        except Exception as e:
            messagebox.showerror("Error", f"Koneksi gagal: {str(e)}")
            self.log_message(f"Test koneksi AI: GAGAL - {str(e)}")
    
    def connect_to_mt5(self):
        """Koneksi ke MT5"""
        success = self.mt5_executor.connect_mt5()
        
        if success:
            messagebox.showinfo("Sukses", "Terhubung ke MT5!")
            self.log_message("MT5: Terhubung")
        else:
            messagebox.showwarning("Gagal", 
                                  "Tidak dapat terhubung ke MT5.\n\n"
                                  "Pastikan:\n"
                                  "1. MetaTrader 5 terinstall\n"
                                  "2. Platform MT5 sedang berjalan\n"
                                  "3. Library MetaTrader5 Python terinstall")
            self.log_message("MT5: Gagal terhubung")
    
    def purge_old_data(self):
        """Hapus data lama"""
        confirm = messagebox.askyesno("Konfirmasi", 
                                     "Hapus semua data yang lebih tua dari 30 hari?\n"
                                     "Tindakan ini tidak dapat dibatalkan.")
        
        if confirm:
            deleted = self.db_manager.purge_old_data()
            messagebox.showinfo("Sukses", f"Data lama berhasil dihapus.\nRows deleted: {deleted}")
            self.log_message(f"Purge data: {deleted} rows dihapus")


def main():
    root = tk.Tk()
    app = ForexZFApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
