import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import random
import string
import json
import os
from datetime import datetime, timedelta
import sys

class ZombieCheck:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ZombieCheck - Anti-Mindless-Browsing App 🧟‍♂️")
        self.root.geometry("400x500")
        self.root.configure(bg="#1a1a1a")
        
        # App state
        self.is_active = False
        self.monitoring_thread = None
        self.challenge_window = None
        self.last_activity = time.time()
        self.mouse_movements = 0
        self.key_presses = 0
        self.zombie_incidents = 0
        
        # Settings
        self.settings = {
            'sensitivity': 'medium',
            'idle_threshold': 180,  # 3 minutes
            'scroll_threshold': 120,  # 2 minutes
            'nightmare_mode': False,
            'gaming_mode': False
        }
        
        # Stats
        self.stats = {
            'total_interventions': 0,
            'today_interventions': 0,
            'longest_streak': 0,
            'current_streak': 0,
            'avg_response_time': 0
        }
        
        self.load_stats()
        self.create_main_interface()
        self.bind_activity_tracking()
        
    def create_main_interface(self):
        # Title
        title_frame = tk.Frame(self.root, bg="#1a1a1a")
        title_frame.pack(pady=20)
        
        title_label = tk.Label(
            title_frame, 
            text="🧟‍♂️ ZombieCheck ⚡", 
            font=("Arial", 24, "bold"),
            fg="#00ff00",
            bg="#1a1a1a"
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="The Anti-Mindless-Browsing App",
            font=("Arial", 12),
            fg="#888888",
            bg="#1a1a1a"
        )
        subtitle_label.pack()
        
        # Status Frame
        status_frame = tk.Frame(self.root, bg="#2a2a2a", relief="raised", bd=2)
        status_frame.pack(pady=20, padx=20, fill="x")
        
        self.status_label = tk.Label(
            status_frame,
            text="🔴 INACTIVE",
            font=("Arial", 16, "bold"),
            fg="#ff4444",
            bg="#2a2a2a"
        )
        self.status_label.pack(pady=10)
        
        # Control Buttons
        control_frame = tk.Frame(self.root, bg="#1a1a1a")
        control_frame.pack(pady=10)
        
        self.toggle_btn = tk.Button(
            control_frame,
            text="START MONITORING",
            font=("Arial", 14, "bold"),
            bg="#00aa00",
            fg="white",
            command=self.toggle_monitoring,
            width=15,
            height=2
        )
        self.toggle_btn.pack(pady=5)
        
        test_btn = tk.Button(
            control_frame,
            text="Test Challenge",
            font=("Arial", 10),
            bg="#aa6600",
            fg="white",
            command=self.trigger_test_challenge,
            width=15
        )
        test_btn.pack(pady=5)
        
        # Stats Frame
        stats_frame = tk.Frame(self.root, bg="#2a2a2a", relief="raised", bd=2)
        stats_frame.pack(pady=10, padx=20, fill="x")
        
        stats_title = tk.Label(
            stats_frame,
            text="📊 Today's Stats",
            font=("Arial", 14, "bold"),
            fg="#ffffff",
            bg="#2a2a2a"
        )
        stats_title.pack(pady=(10, 5))
        
        self.stats_text = tk.Text(
            stats_frame,
            height=8,
            width=40,
            font=("Courier", 10),
            bg="#1a1a1a",
            fg="#00ff00",
            state="disabled"
        )
        self.stats_text.pack(pady=10)
        
        # Settings Frame
        settings_frame = tk.Frame(self.root, bg="#2a2a2a", relief="raised", bd=2)
        settings_frame.pack(pady=10, padx=20, fill="x")
        
        settings_title = tk.Label(
            settings_frame,
            text="⚙️ Settings",
            font=("Arial", 14, "bold"),
            fg="#ffffff",
            bg="#2a2a2a"
        )
        settings_title.pack(pady=(10, 5))
        
        # Sensitivity setting
        sens_frame = tk.Frame(settings_frame, bg="#2a2a2a")
        sens_frame.pack(pady=5)
        
        tk.Label(sens_frame, text="Sensitivity:", bg="#2a2a2a", fg="white").pack(side="left")
        
        self.sensitivity_var = tk.StringVar(value=self.settings['sensitivity'])
        sens_menu = ttk.Combobox(
            sens_frame, 
            textvariable=self.sensitivity_var,
            values=['low', 'medium', 'high'],
            state="readonly",
            width=10
        )
        sens_menu.pack(side="right", padx=10)
        sens_menu.bind('<<ComboboxSelected>>', self.update_sensitivity)
        
        # Checkboxes
        self.nightmare_var = tk.BooleanVar(value=self.settings['nightmare_mode'])
        nightmare_cb = tk.Checkbutton(
            settings_frame,
            text="Nightmare Mode (Harder codes)",
            variable=self.nightmare_var,
            bg="#2a2a2a",
            fg="white",
            selectcolor="#2a2a2a",
            command=self.update_nightmare_mode
        )
        nightmare_cb.pack(pady=2)
        
        self.gaming_var = tk.BooleanVar(value=self.settings['gaming_mode'])
        gaming_cb = tk.Checkbutton(
            settings_frame,
            text="Gaming Mode (Less interruptions)",
            variable=self.gaming_var,
            bg="#2a2a2a",
            fg="white",
            selectcolor="#2a2a2a",
            command=self.update_gaming_mode
        )
        gaming_cb.pack(pady=2)
        
        self.update_stats_display()
        
    def bind_activity_tracking(self):
        """Bind events to track user activity"""
        self.root.bind('<Motion>', self.on_activity)
        self.root.bind('<KeyPress>', self.on_activity)
        self.root.bind('<Button-1>', self.on_activity)
        self.root.focus_set()
        
    def on_activity(self, event=None):
        """Track user activity"""
        self.last_activity = time.time()
        if event and event.type == '6':  # KeyPress
            self.key_presses += 1
        elif event and event.type == '6':  # Motion
            self.mouse_movements += 1
            
    def toggle_monitoring(self):
        """Start/stop the monitoring system"""
        if self.is_active:
            self.stop_monitoring()
        else:
            self.start_monitoring()
            
    def start_monitoring(self):
        """Start the zombie detection system"""
        self.is_active = True
        self.status_label.config(text="🟢 ACTIVE - Watching for zombies...", fg="#00ff00")
        self.toggle_btn.config(text="STOP MONITORING", bg="#aa0000")
        
        # Start monitoring thread
        self.monitoring_thread = threading.Thread(target=self.monitor_behavior, daemon=True)
        self.monitoring_thread.start()
        
    def stop_monitoring(self):
        """Stop the monitoring system"""
        self.is_active = False
        self.status_label.config(text="🔴 INACTIVE", fg="#ff4444")
        self.toggle_btn.config(text="START MONITORING", bg="#00aa00")
        
    def monitor_behavior(self):
        """Main monitoring loop - runs in separate thread"""
        while self.is_active:
            time.sleep(5)  # Check every 5 seconds
            
            if not self.is_active:
                break
                
            current_time = time.time()
            idle_time = current_time - self.last_activity
            
            # Determine if user is zombified
            threshold = self.get_threshold()
            
            if idle_time > threshold:
                self.trigger_challenge("Idle detected")
            elif self.detect_mindless_behavior():
                self.trigger_challenge("Mindless behavior detected")
                
    def get_threshold(self):
        """Get idle threshold based on settings"""
        base_threshold = {
            'low': 300,      # 5 minutes
            'medium': 180,   # 3 minutes  
            'high': 120      # 2 minutes
        }
        
        threshold = base_threshold[self.settings['sensitivity']]
        
        if self.settings['gaming_mode']:
            threshold *= 2  # Double threshold in gaming mode
            
        return threshold
        
    def detect_mindless_behavior(self):
        """Detect patterns of mindless behavior"""
        # Simple heuristic: lots of mouse movement but few key presses
        if self.mouse_movements > 50 and self.key_presses < 5:
            return True
        return False
        
    def trigger_challenge(self, reason=""):
        """Trigger the zombie challenge popup"""
        if self.challenge_window and self.challenge_window.winfo_exists():
            return  # Challenge already active
            
        self.zombie_incidents += 1
        self.stats['total_interventions'] += 1
        self.stats['today_interventions'] += 1
        
        # Generate challenge code
        code_length = 8
        if self.settings['nightmare_mode']:
            code_length += min(self.zombie_incidents * 2, 8)
            
        challenge_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=code_length))
        
        self.show_challenge_window(challenge_code, reason)
        
    def trigger_test_challenge(self):
        """Trigger a test challenge manually"""
        self.trigger_challenge("Test Challenge")
        
    def show_challenge_window(self, code, reason):
        """Show the challenge popup window"""
        self.challenge_window = tk.Toplevel(self.root)
        self.challenge_window.title("🚨 ZOMBIE DETECTED!")
        self.challenge_window.geometry("500x300")
        self.challenge_window.configure(bg="#aa0000")
        self.challenge_window.attributes('-topmost', True)
        self.challenge_window.grab_set()  # Make it modal
        self.challenge_window.protocol("WM_DELETE_WINDOW", lambda: None)  # Prevent closing
        
        # Center the window
        self.challenge_window.geometry("+{}+{}".format(
            self.root.winfo_rootx() + 50,
            self.root.winfo_rooty() + 50
        ))
        
        # Warning message
        warning_label = tk.Label(
            self.challenge_window,
            text="🧟‍♂️ ZOMBIE DETECTED! 🚨",
            font=("Arial", 20, "bold"),
            fg="white",
            bg="#aa0000"
        )
        warning_label.pack(pady=20)
        
        reason_label = tk.Label(
            self.challenge_window,
            text=f"Reason: {reason}",
            font=("Arial", 12),
            fg="white",
            bg="#aa0000"
        )
        reason_label.pack(pady=5)
        
        # Challenge code display
        code_frame = tk.Frame(self.challenge_window, bg="#ffffff", relief="raised", bd=3)
        code_frame.pack(pady=20)
        
        tk.Label(
            code_frame,
            text="Type this code to prove you're alive:",
            font=("Arial", 14),
            bg="white"
        ).pack(pady=10)
        
        code_label = tk.Label(
            code_frame,
            text=code,
            font=("Courier", 24, "bold"),
            fg="#aa0000",
            bg="white"
        )
        code_label.pack(pady=10)
        
        # Input field
        input_frame = tk.Frame(self.challenge_window, bg="#aa0000")
        input_frame.pack(pady=10)
        
        self.challenge_entry = tk.Entry(
            input_frame,
            font=("Courier", 18),
            width=len(code) + 2,
            justify="center"
        )
        self.challenge_entry.pack(pady=5)
        self.challenge_entry.focus_set()
        
        # Bind Enter key
        self.challenge_entry.bind('<Return>', lambda e: self.check_challenge_answer(code))
        
        submit_btn = tk.Button(
            input_frame,
            text="SUBMIT",
            font=("Arial", 14, "bold"),
            bg="#00aa00",
            fg="white",
            command=lambda: self.check_challenge_answer(code)
        )
        submit_btn.pack(pady=10)
        
        # Timer
        self.timer_label = tk.Label(
            self.challenge_window,
            text="Time remaining: 30s",
            font=("Arial", 12, "bold"),
            fg="white",
            bg="#aa0000"
        )
        self.timer_label.pack()
        
        self.start_challenge_timer(30)
        
    def start_challenge_timer(self, seconds):
        """Start the challenge timer"""
        if seconds > 0 and self.challenge_window and self.challenge_window.winfo_exists():
            self.timer_label.config(text=f"Time remaining: {seconds}s")
            self.challenge_window.after(1000, lambda: self.start_challenge_timer(seconds - 1))
        elif self.challenge_window and self.challenge_window.winfo_exists():
            self.escalate_challenge()
            
    def check_challenge_answer(self, correct_code):
        """Check if the entered code is correct"""
        entered_code = self.challenge_entry.get().upper().strip()
        
        if entered_code == correct_code:
            self.challenge_success()
        else:
            self.challenge_failure()
            
    def challenge_success(self):
        """Handle successful challenge completion"""
        self.stats['current_streak'] += 1
        if self.stats['current_streak'] > self.stats['longest_streak']:
            self.stats['longest_streak'] = self.stats['current_streak']
            
        # Show success message
        messagebox.showinfo("Success!", "Consciousness verified! 🎉\nStay sharp and focused!")
        
        # Close challenge window
        if self.challenge_window:
            self.challenge_window.destroy()
            self.challenge_window = None
            
        # Reset activity tracking
        self.last_activity = time.time()
        self.mouse_movements = 0
        self.key_presses = 0
        
        self.update_stats_display()
        self.save_stats()
        
    def challenge_failure(self):
        """Handle challenge failure"""
        self.stats['current_streak'] = 0
        messagebox.showwarning("Wrong Code!", "Incorrect code! Try again.")
        self.challenge_entry.delete(0, tk.END)
        self.challenge_entry.focus_set()
        
    def escalate_challenge(self):
        """Escalate challenge when time runs out"""
        messagebox.showwarning("Time's Up!", "Time expired! Challenge escalated.")
        # Generate harder code
        if self.challenge_window:
            self.challenge_window.destroy()
            
        # Trigger new challenge with increased difficulty
        self.trigger_challenge("Timeout escalation")
        
    def update_sensitivity(self, event=None):
        """Update sensitivity setting"""
        self.settings['sensitivity'] = self.sensitivity_var.get()
        
    def update_nightmare_mode(self):
        """Update nightmare mode setting"""
        self.settings['nightmare_mode'] = self.nightmare_var.get()
        
    def update_gaming_mode(self):
        """Update gaming mode setting"""
        self.settings['gaming_mode'] = self.gaming_var.get()
        
    def update_stats_display(self):
        """Update the stats display"""
        self.stats_text.config(state="normal")
        self.stats_text.delete(1.0, tk.END)
        
        stats_text = f"""
Zombie Incidents Prevented: {self.stats['today_interventions']}
Total Interventions: {self.stats['total_interventions']}
Current Focus Streak: {self.stats['current_streak']}
Longest Streak: {self.stats['longest_streak']}
Average Response Time: {self.stats['avg_response_time']:.1f}s

Status: {"🟢 Monitoring Active" if self.is_active else "🔴 Monitoring Inactive"}
Sensitivity: {self.settings['sensitivity'].title()}
Gaming Mode: {"On" if self.settings['gaming_mode'] else "Off"}
Nightmare Mode: {"On" if self.settings['nightmare_mode'] else "Off"}
        """
        
        self.stats_text.insert(1.0, stats_text.strip())
        self.stats_text.config(state="disabled")
        
    def load_stats(self):
        """Load stats from file"""
        try:
            if os.path.exists('zombie_stats.json'):
                with open('zombie_stats.json', 'r') as f:
                    data = json.load(f)
                    self.stats.update(data.get('stats', {}))
                    self.settings.update(data.get('settings', {}))
        except Exception as e:
            print(f"Error loading stats: {e}")
            
    def save_stats(self):
        """Save stats to file"""
        try:
            data = {
                'stats': self.stats,
                'settings': self.settings,
                'last_updated': datetime.now().isoformat()
            }
            with open('zombie_stats.json', 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving stats: {e}")
            
    def run(self):
        """Start the application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
        
    def on_closing(self):
        """Handle application closing"""
        if self.is_active:
            self.stop_monitoring()
        self.save_stats()
        self.root.destroy()

if __name__ == "__main__":
    app = ZombieCheck()
    app.run()