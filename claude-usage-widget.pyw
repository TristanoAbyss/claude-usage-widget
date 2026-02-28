"""
Claude Code Usage Tracker Widget v7.0
- Session-to-session tracking with change indicators
- Dual-color progress bars showing session change
- Daily/weekly reset point displays
- Subscription usage prediction
- Enhanced UI with all v6 features
"""

import tkinter as tk
from tkinter import ttk
import json
from datetime import datetime, timedelta
from pathlib import Path


class Tooltip:
    """Tooltip popup for hover info"""
    def __init__(self, widget, text, bg="#1a1a2e", fg="#ffffff"):
        self.widget = widget
        self.text = text
        self.bg = bg
        self.fg = fg
        self.tooltip = None
        widget.bind('<Enter>', self.show)
        widget.bind('<Leave>', self.hide)

    def show(self, event=None):
        x, y, _, _ = self.widget.bbox("insert") if hasattr(self.widget, 'bbox') else (0, 0, 0, 0)
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25

        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        self.tooltip.attributes('-topmost', True)

        frame = tk.Frame(self.tooltip, bg=self.bg, relief='solid', bd=1)
        frame.pack()

        label = tk.Label(frame, text=self.text, bg=self.bg, fg=self.fg,
                        font=("Segoe UI", 9), padx=8, pady=5, justify='left')
        label.pack()

    def hide(self, event=None):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

    def update_text(self, new_text):
        """Update tooltip text"""
        self.text = new_text


class ClaudeUsageWidget:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Claude Usage")
        self.root.attributes('-topmost', True)
        self.root.overrideredirect(True)

        # Window state
        self.expanded = True
        self.min_width = 300
        self.min_height = 200

        # Position
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        self.window_width = 380
        self.window_height = 680
        x = screen_width - self.window_width - 20
        y = screen_height - self.window_height - 60
        self.root.geometry(f"{self.window_width}x{self.window_height}+{x}+{y}")

        # Colors - refined palette
        self.bg_dark = "#0a0a14"
        self.bg_card = "#12121f"
        self.bg_hover = "#1a1a2e"
        self.accent = "#8b5cf6"  # Purple
        self.accent2 = "#ec4899"  # Pink
        self.success = "#10b981"  # Green
        self.warning = "#f59e0b"  # Orange
        self.danger = "#ef4444"  # Red
        self.text = "#ffffff"
        self.text_muted = "#6b7280"
        self.border = "#1f1f3a"

        # Session change color - cyan/teal for visibility
        self.session_change = "#06b6d4"

        self.root.configure(bg=self.bg_dark)

        # Stats file
        self.stats_file = Path.home() / ".claude" / "stats-cache.json"

        # Session tracking file (stores last session's values)
        self.session_file = Path.home() / ".claude" / "widget-session.json"

        # Limits (Max plan estimates)
        self.daily_limit = 500000
        self.weekly_limit = 2500000

        # Monthly subscription tokens (Max plan ~$100/month estimate)
        self.monthly_limit = 10000000  # 10M tokens/month estimate

        # Load session data
        self.load_session()

        # Load and build
        self.load_data()
        self.build_ui()

        # Resize tracking
        self.resize_edge = None

        # Start refresh
        self.refresh_loop()

    def load_session(self):
        """Load previous session data for comparison"""
        self.prev_daily = 0
        self.prev_weekly = 0
        self.session_start_time = datetime.now().isoformat()

        if self.session_file.exists():
            try:
                with open(self.session_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.prev_daily = data.get('daily_tokens', 0)
                self.prev_weekly = data.get('weekly_tokens', 0)
                self.session_start_time = data.get('session_start', datetime.now().isoformat())
            except:
                pass

    def save_session(self):
        """Save current session data"""
        try:
            data = {
                'daily_tokens': self.today_tokens,
                'weekly_tokens': self.last_7_days_tokens,
                'session_start': self.session_start_time,
                'saved_at': datetime.now().isoformat()
            }
            with open(self.session_file, 'w', encoding='utf-8') as f:
                json.dump(data, f)
        except:
            pass

    def load_data(self):
        """Load usage data"""
        self.today_tokens = 0
        self.today_messages = 0
        self.today_tools = 0
        self.last_7_days_tokens = 0
        self.total_input = 0
        self.total_output = 0
        self.total_sessions = 0
        self.total_messages = 0
        self.cache_read = 0
        self.daily_data = []
        self.last_computed = "N/A"

        if not self.stats_file.exists():
            return

        try:
            with open(self.stats_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.last_computed = data.get('lastComputedDate', 'N/A')
            today = datetime.now().strftime("%Y-%m-%d")

            # Daily tokens
            daily_tokens = data.get('dailyModelTokens', [])
            self.daily_data = sorted(daily_tokens, key=lambda x: x.get('date', ''), reverse=True)

            for day in self.daily_data:
                if day.get('date') == today:
                    self.today_tokens = sum(day.get('tokensByModel', {}).values())
                    break

            if self.today_tokens == 0 and self.daily_data:
                self.today_tokens = sum(self.daily_data[0].get('tokensByModel', {}).values())

            # Last 7 days
            cutoff = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
            for day in daily_tokens:
                if day.get('date', '') >= cutoff:
                    self.last_7_days_tokens += sum(day.get('tokensByModel', {}).values())

            # Activity
            daily_activity = data.get('dailyActivity', [])
            for day in sorted(daily_activity, key=lambda x: x.get('date', ''), reverse=True):
                if day.get('date') == today:
                    self.today_messages = day.get('messageCount', 0)
                    self.today_tools = day.get('toolCallCount', 0)
                    break
                elif self.today_messages == 0:
                    self.today_messages = day.get('messageCount', 0)
                    self.today_tools = day.get('toolCallCount', 0)

            # Totals
            self.total_sessions = data.get('totalSessions', 0)
            self.total_messages = data.get('totalMessages', 0)

            model_usage = data.get('modelUsage', {})
            for usage in model_usage.values():
                self.total_input += usage.get('inputTokens', 0)
                self.total_output += usage.get('outputTokens', 0)
                self.cache_read += usage.get('cacheReadInputTokens', 0)

        except Exception as e:
            print(f"Error: {e}")

        # Calculate session changes
        self.daily_change = self.today_tokens - self.prev_daily
        self.weekly_change = self.last_7_days_tokens - self.prev_weekly

        # Save updated session data
        self.save_session()

    def build_ui(self):
        """Build the UI"""
        # Main container
        self.main = tk.Frame(self.root, bg=self.bg_dark)
        self.main.pack(fill='both', expand=True)

        # Title bar
        self.title_bar = tk.Frame(self.main, bg=self.bg_card, height=36)
        self.title_bar.pack(fill='x')
        self.title_bar.pack_propagate(False)

        # Logo/title
        title_frame = tk.Frame(self.title_bar, bg=self.bg_card)
        title_frame.pack(side='left', padx=10)

        tk.Label(title_frame, text="◆", font=("Segoe UI", 14),
                fg=self.accent, bg=self.bg_card).pack(side='left')
        tk.Label(title_frame, text="Claude", font=("Segoe UI", 11, "bold"),
                fg=self.text, bg=self.bg_card).pack(side='left', padx=(5, 0))

        # Buttons frame
        btn_frame = tk.Frame(self.title_bar, bg=self.bg_card)
        btn_frame.pack(side='right')

        # Close
        self.close_btn = tk.Label(btn_frame, text="×", font=("Segoe UI", 16),
                                 fg=self.text_muted, bg=self.bg_card, cursor="hand2", padx=10)
        self.close_btn.pack(side='right')
        self.close_btn.bind('<Button-1>', lambda e: self.root.destroy())
        self.close_btn.bind('<Enter>', lambda e: self.close_btn.config(fg=self.danger))
        self.close_btn.bind('<Leave>', lambda e: self.close_btn.config(fg=self.text_muted))

        # Minimize
        self.min_btn = tk.Label(btn_frame, text="–", font=("Segoe UI", 14),
                               fg=self.text_muted, bg=self.bg_card, cursor="hand2", padx=8)
        self.min_btn.pack(side='right')
        self.min_btn.bind('<Button-1>', lambda e: self.toggle_expand())
        self.min_btn.bind('<Enter>', lambda e: self.min_btn.config(fg=self.text))
        self.min_btn.bind('<Leave>', lambda e: self.min_btn.config(fg=self.text_muted))

        # Refresh
        self.refresh_btn = tk.Label(btn_frame, text="⟳", font=("Segoe UI", 12),
                                   fg=self.text_muted, bg=self.bg_card, cursor="hand2", padx=8)
        self.refresh_btn.pack(side='right')
        self.refresh_btn.bind('<Button-1>', lambda e: self.manual_refresh())
        self.refresh_btn.bind('<Enter>', lambda e: self.refresh_btn.config(fg=self.success))
        self.refresh_btn.bind('<Leave>', lambda e: self.refresh_btn.config(fg=self.text_muted))

        # Make draggable
        for widget in [self.title_bar, title_frame]:
            widget.bind('<Button-1>', self.start_drag)
            widget.bind('<B1-Motion>', self.drag)

        # Content area
        self.content = tk.Frame(self.main, bg=self.bg_dark, padx=12, pady=8)
        self.content.pack(fill='both', expand=True)

        self.build_content()

        # Resize grip
        grip = tk.Frame(self.main, bg=self.border, width=12, height=12, cursor="size_nw_se")
        grip.place(relx=1.0, rely=1.0, anchor='se')
        grip.bind('<Button-1>', self.start_resize)
        grip.bind('<B1-Motion>', self.do_resize)

    def build_content(self):
        """Build content area"""
        # Clear existing
        for w in self.content.winfo_children():
            w.destroy()

        if not self.expanded:
            self.add_compact_view()
            return

        # Today's usage - main card
        self.add_main_card()

        # Weekly usage card
        self.add_weekly_card()

        # Reset times
        self.add_reset_info()

        # Subscription prediction
        self.add_subscription_prediction()

        # Stats grid
        self.add_stats_grid()

        # Mini chart
        self.add_mini_chart()

        # Footer
        self.add_footer()

    def add_compact_view(self):
        """Compact single-line view"""
        frame = tk.Frame(self.content, bg=self.bg_card, padx=15, pady=10)
        frame.pack(fill='x')

        tk.Label(frame, text="Today:", font=("Segoe UI", 10),
                fg=self.text_muted, bg=self.bg_card).pack(side='left')
        tk.Label(frame, text=self.format_tokens(self.today_tokens),
                font=("Segoe UI", 12, "bold"), fg=self.success, bg=self.bg_card).pack(side='left', padx=10)

        # Show session change
        if self.daily_change > 0:
            tk.Label(frame, text=f"+{self.format_tokens(self.daily_change)}",
                    font=("Segoe UI", 10, "bold"), fg=self.session_change, bg=self.bg_card).pack(side='left')

    def add_main_card(self):
        """Main usage card with dual-color progress bar"""
        card = tk.Frame(self.content, bg=self.bg_card, padx=15, pady=12)
        card.pack(fill='x', pady=(0, 8))

        # Header with date
        header = tk.Frame(card, bg=self.bg_card)
        header.pack(fill='x')

        today_str = datetime.now().strftime("%B %d, %Y")
        tk.Label(header, text=f"Today's Usage • {today_str}", font=("Segoe UI", 9),
                fg=self.text_muted, bg=self.bg_card).pack(side='left')

        pct = min(self.today_tokens / self.daily_limit, 1.0) if self.daily_limit else 0
        tk.Label(header, text=f"{pct*100:.1f}%", font=("Segoe UI", 9, "bold"),
                fg=self.success if pct < 0.8 else self.warning, bg=self.bg_card).pack(side='right')

        # Big number
        token_label = tk.Label(card, text=self.format_tokens(self.today_tokens),
                font=("Segoe UI", 28, "bold"), fg=self.text, bg=self.bg_card, cursor="hand2")
        token_label.pack(anchor='w', pady=(5, 0))
        token_label.bind('<Enter>', lambda e: token_label.config(fg=self.accent))
        token_label.bind('<Leave>', lambda e: token_label.config(fg=self.text))

        remaining = max(0, self.daily_limit - self.today_tokens)
        Tooltip(token_label, f"Today's Usage Details:\n"
                            f"━━━━━━━━━━━━━━━━━━━━\n"
                            f"Tokens Used: {self.today_tokens:,}\n"
                            f"This Session: +{self.daily_change:,}\n"
                            f"Remaining: ~{remaining:,}\n"
                            f"Daily Limit: ~{self.daily_limit:,}")
        token_label.bind('<Button-1>', lambda e: self.copy_to_clipboard(f"Today: {self.today_tokens:,} tokens (+{self.daily_change:,} this session)"))

        # Session change indicator
        change_frame = tk.Frame(card, bg=self.bg_card)
        change_frame.pack(anchor='w')

        tk.Label(change_frame, text=f"{self.today_tokens:,} tokens",
                font=("Segoe UI", 9), fg=self.text_muted, bg=self.bg_card).pack(side='left')

        if self.daily_change > 0:
            tk.Label(change_frame, text=f"  (+{self.daily_change:,} this session)",
                    font=("Segoe UI", 9, "bold"), fg=self.session_change, bg=self.bg_card).pack(side='left')

        # Dual-color progress bar (previous + change)
        bar_frame = tk.Frame(card, bg=self.bg_card)
        bar_frame.pack(fill='x', pady=(8, 0))

        bar_bg = tk.Frame(bar_frame, bg=self.border, height=10)
        bar_bg.pack(fill='x')

        # Previous session portion
        prev_pct = min(self.prev_daily / self.daily_limit, 1.0) if self.daily_limit else 0
        color = self.success if pct < 0.5 else (self.warning if pct < 0.8 else self.danger)

        if prev_pct > 0:
            bar_prev = tk.Frame(bar_bg, bg=color, height=10)
            bar_prev.place(relwidth=prev_pct, relheight=1.0, x=0, y=0)

        # Session change portion (different color)
        if self.daily_change > 0:
            change_pct = min(self.daily_change / self.daily_limit, 1.0 - prev_pct)
            bar_change = tk.Frame(bar_bg, bg=self.session_change, height=10)
            bar_change.place(relwidth=change_pct, relheight=1.0, relx=prev_pct)

        # Legend
        legend = tk.Frame(card, bg=self.bg_card)
        legend.pack(fill='x', pady=(5, 0))

        tk.Frame(legend, bg=color, width=10, height=10).pack(side='left')
        tk.Label(legend, text=" Previous", font=("Segoe UI", 7), fg=self.text_muted, bg=self.bg_card).pack(side='left')

        tk.Frame(legend, bg=self.session_change, width=10, height=10).pack(side='left', padx=(10, 0))
        tk.Label(legend, text=" This Session", font=("Segoe UI", 7), fg=self.text_muted, bg=self.bg_card).pack(side='left')

        # Sub stats
        sub = tk.Frame(card, bg=self.bg_card)
        sub.pack(fill='x', pady=(12, 0))

        stats_data = [
            ("Messages", self.format_num(self.today_messages), self.text),
            ("Tool Calls", self.format_num(self.today_tools), self.accent),
        ]

        for label, value, color in stats_data:
            col = tk.Frame(sub, bg=self.bg_card)
            col.pack(side='left', expand=True)
            tk.Label(col, text=value, font=("Segoe UI", 16, "bold"),
                    fg=color, bg=self.bg_card).pack()
            tk.Label(col, text=label, font=("Segoe UI", 8),
                    fg=self.text_muted, bg=self.bg_card).pack()

    def add_weekly_card(self):
        """Weekly card with dual progress bar"""
        week = tk.Frame(self.content, bg=self.bg_card, padx=12, pady=10)
        week.pack(fill='x', pady=(0, 8))

        week_pct = min(self.last_7_days_tokens / self.weekly_limit, 1.0) if self.weekly_limit else 0
        week_color = self.success if week_pct < 0.5 else (self.warning if week_pct < 0.8 else self.danger)

        week_header = tk.Frame(week, bg=self.bg_card)
        week_header.pack(fill='x')

        tk.Label(week_header, text="Last 7 Days", font=("Segoe UI", 10, "bold"),
                fg=self.text, bg=self.bg_card).pack(side='left')
        tk.Label(week_header, text=f"{week_pct*100:.1f}%", font=("Segoe UI", 10, "bold"),
                fg=week_color, bg=self.bg_card).pack(side='right')

        week_nums = tk.Frame(week, bg=self.bg_card)
        week_nums.pack(fill='x')

        tk.Label(week_nums, text=self.format_tokens(self.last_7_days_tokens),
                font=("Segoe UI", 14, "bold"), fg=self.accent2, bg=self.bg_card).pack(side='left')

        if self.weekly_change > 0:
            tk.Label(week_nums, text=f"  (+{self.format_tokens(self.weekly_change)} session)",
                    font=("Segoe UI", 9, "bold"), fg=self.session_change, bg=self.bg_card).pack(side='left')

        # Dual progress bar
        week_bar_bg = tk.Frame(week, bg=self.border, height=6)
        week_bar_bg.pack(fill='x', pady=(8, 0))

        prev_week_pct = min(self.prev_weekly / self.weekly_limit, 1.0) if self.weekly_limit else 0

        if prev_week_pct > 0:
            week_bar_prev = tk.Frame(week_bar_bg, bg=week_color, height=6)
            week_bar_prev.place(relwidth=prev_week_pct, relheight=1.0)

        if self.weekly_change > 0:
            change_pct = min(self.weekly_change / self.weekly_limit, 1.0 - prev_week_pct)
            week_bar_change = tk.Frame(week_bar_bg, bg=self.session_change, height=6)
            week_bar_change.place(relwidth=change_pct, relheight=1.0, relx=prev_week_pct)

    def add_reset_info(self):
        """Show when counters reset"""
        reset_frame = tk.Frame(self.content, bg=self.bg_card, padx=12, pady=8)
        reset_frame.pack(fill='x', pady=(0, 8))

        now = datetime.now()

        # Daily reset (midnight)
        midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        hours_until_daily = (midnight - now).total_seconds() / 3600

        # Weekly reset (Sunday midnight or Monday)
        days_until_sunday = (6 - now.weekday()) % 7
        if days_until_sunday == 0 and now.hour >= 0:
            days_until_sunday = 7
        weekly_reset = (now + timedelta(days=days_until_sunday)).replace(hour=0, minute=0, second=0, microsecond=0)
        hours_until_weekly = (weekly_reset - now).total_seconds() / 3600

        tk.Label(reset_frame, text="Reset Schedule", font=("Segoe UI", 9, "bold"),
                fg=self.text_muted, bg=self.bg_card).pack(anchor='w')

        reset_grid = tk.Frame(reset_frame, bg=self.bg_card)
        reset_grid.pack(fill='x', pady=(5, 0))

        # Daily reset
        daily_reset = tk.Frame(reset_grid, bg=self.bg_card)
        daily_reset.pack(side='left', expand=True)
        tk.Label(daily_reset, text="Daily", font=("Segoe UI", 8), fg=self.text_muted, bg=self.bg_card).pack()
        tk.Label(daily_reset, text=f"{hours_until_daily:.1f}h", font=("Segoe UI", 10, "bold"),
                fg=self.accent, bg=self.bg_card).pack()

        # Weekly reset
        weekly_reset_frame = tk.Frame(reset_grid, bg=self.bg_card)
        weekly_reset_frame.pack(side='left', expand=True)
        tk.Label(weekly_reset_frame, text="Weekly", font=("Segoe UI", 8), fg=self.text_muted, bg=self.bg_card).pack()

        if hours_until_weekly > 24:
            weekly_text = f"{hours_until_weekly/24:.1f}d"
        else:
            weekly_text = f"{hours_until_weekly:.1f}h"
        tk.Label(weekly_reset_frame, text=weekly_text, font=("Segoe UI", 10, "bold"),
                fg=self.accent2, bg=self.bg_card).pack()

    def add_subscription_prediction(self):
        """Predict subscription usage/end"""
        pred = tk.Frame(self.content, bg=self.bg_card, padx=12, pady=10)
        pred.pack(fill='x', pady=(0, 8))

        tk.Label(pred, text="Subscription Forecast", font=("Segoe UI", 9, "bold"),
                fg=self.text_muted, bg=self.bg_card).pack(anchor='w')

        # Calculate monthly usage prediction
        if len(self.daily_data) >= 3:
            # Use last 7 days average
            avg_daily = self.last_7_days_tokens / min(len(self.daily_data), 7)

            # Days left in month
            now = datetime.now()
            days_in_month = 30
            days_passed = now.day
            days_remaining = days_in_month - days_passed

            # Current month projection
            current_month_total = self.total_input + self.total_output  # Rough estimate
            projected_month_end = current_month_total + (avg_daily * days_remaining)

            # Usage percentage
            month_pct = min((current_month_total / self.monthly_limit) * 100, 100)
            projected_pct = min((projected_month_end / self.monthly_limit) * 100, 150)

            pred_grid = tk.Frame(pred, bg=self.bg_card)
            pred_grid.pack(fill='x', pady=(5, 0))

            # Current usage
            curr = tk.Frame(pred_grid, bg=self.bg_card)
            curr.pack(side='left', expand=True)
            tk.Label(curr, text="Current", font=("Segoe UI", 8), fg=self.text_muted, bg=self.bg_card).pack()
            tk.Label(curr, text=f"{month_pct:.0f}%", font=("Segoe UI", 12, "bold"),
                    fg=self.success if month_pct < 80 else self.warning, bg=self.bg_card).pack()

            # Projected
            proj = tk.Frame(pred_grid, bg=self.bg_card)
            proj.pack(side='left', expand=True)
            tk.Label(proj, text="Projected", font=("Segoe UI", 8), fg=self.text_muted, bg=self.bg_card).pack()
            proj_color = self.success if projected_pct < 80 else (self.warning if projected_pct < 100 else self.danger)
            tk.Label(proj, text=f"{projected_pct:.0f}%", font=("Segoe UI", 12, "bold"),
                    fg=proj_color, bg=self.bg_card).pack()

            # Days until limit (if at current rate)
            if avg_daily > 0:
                tokens_remaining = self.monthly_limit - current_month_total
                days_until_limit = tokens_remaining / avg_daily

                days_frame = tk.Frame(pred_grid, bg=self.bg_card)
                days_frame.pack(side='left', expand=True)
                tk.Label(days_frame, text="Days Left", font=("Segoe UI", 8), fg=self.text_muted, bg=self.bg_card).pack()

                if days_until_limit > 0:
                    days_color = self.success if days_until_limit > 10 else (self.warning if days_until_limit > 5 else self.danger)
                    tk.Label(days_frame, text=f"{days_until_limit:.0f}", font=("Segoe UI", 12, "bold"),
                            fg=days_color, bg=self.bg_card).pack()
                else:
                    tk.Label(days_frame, text="∞", font=("Segoe UI", 12, "bold"),
                            fg=self.success, bg=self.bg_card).pack()

            # Projected end date
            if projected_pct > 100:
                overage_tokens = projected_month_end - self.monthly_limit
                days_before_limit = (self.monthly_limit - current_month_total) / avg_daily if avg_daily > 0 else 999
                limit_date = now + timedelta(days=days_before_limit)

                warning = tk.Label(pred, text=f"⚠ May hit limit by {limit_date.strftime('%b %d')}",
                        font=("Segoe UI", 8), fg=self.warning, bg=self.bg_card)
                warning.pack(anchor='w', pady=(5, 0))
        else:
            tk.Label(pred, text="Need more data for predictions",
                    font=("Segoe UI", 8), fg=self.text_muted, bg=self.bg_card).pack(anchor='w')

    def add_stats_grid(self):
        """Stats in grid layout"""
        # Section header
        tk.Label(self.content, text="All-Time Statistics", font=("Segoe UI", 9),
                fg=self.text_muted, bg=self.bg_dark).pack(anchor='w', pady=(5, 3))

        # Grid
        grid = tk.Frame(self.content, bg=self.bg_dark)
        grid.pack(fill='x', pady=(0, 8))

        stats = [
            ("Sessions", str(self.total_sessions)),
            ("Messages", self.format_num(self.total_messages)),
            ("Input", self.format_tokens(self.total_input)),
            ("Output", self.format_tokens(self.total_output)),
        ]

        for i, (label, value) in enumerate(stats):
            cell = tk.Frame(grid, bg=self.bg_card, padx=10, pady=8)
            cell.grid(row=i//2, column=i%2, sticky='nsew', padx=2, pady=2)

            tk.Label(cell, text=label, font=("Segoe UI", 8),
                    fg=self.text_muted, bg=self.bg_card).pack(anchor='w')
            tk.Label(cell, text=value, font=("Segoe UI", 12, "bold"),
                    fg=self.text, bg=self.bg_card).pack(anchor='w')

        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

    def add_mini_chart(self):
        """Mini bar chart with day labels"""
        frame = tk.Frame(self.content, bg=self.bg_dark)
        frame.pack(fill='x', pady=(0, 8))

        tk.Label(frame, text="7-Day Activity (tokens per day)", font=("Segoe UI", 9),
                fg=self.text_muted, bg=self.bg_dark).pack(anchor='w')

        chart = tk.Frame(frame, bg=self.bg_dark, height=55)
        chart.pack(fill='x', pady=5)
        chart.pack_propagate(False)

        if self.daily_data:
            recent = self.daily_data[:7]
            max_val = max(sum(d.get('tokensByModel', {}).values()) for d in recent) or 1
            today = datetime.now().strftime("%Y-%m-%d")

            for day in reversed(recent):
                tokens = sum(day.get('tokensByModel', {}).values())
                pct = tokens / max_val
                date_str = day.get('date', '')

                col = tk.Frame(chart, bg=self.bg_dark)
                col.pack(side='left', expand=True, fill='both', padx=1)

                # Bar
                bar_h = int(32 * pct) + 2
                is_today = date_str == today
                bar_color = self.session_change if is_today else self.accent
                bar = tk.Frame(col, bg=bar_color, height=bar_h, width=20)
                bar.pack(side='bottom')

                # Day label (Mon, Tue, etc)
                try:
                    day_date = datetime.strptime(date_str, "%Y-%m-%d")
                    day_name = day_date.strftime("%a")[:2]  # Mo, Tu, We, etc
                except:
                    day_name = "?"
                label_color = self.text if is_today else self.text_muted
                tk.Label(col, text=day_name, font=("Segoe UI", 7), fg=label_color, bg=self.bg_dark).pack(side='bottom')

    def add_footer(self):
        """Footer with timestamp"""
        self.footer = tk.Label(self.content,
                              text=f"Updated: {datetime.now().strftime('%H:%M:%S')} | Session: {datetime.fromisoformat(self.session_start_time).strftime('%H:%M')}",
                              font=("Segoe UI", 8), fg=self.text_muted, bg=self.bg_dark)
        self.footer.pack(anchor='w', pady=(5, 0))

    def format_tokens(self, n):
        if n >= 1_000_000_000: return f"{n/1_000_000_000:.1f}B"
        if n >= 1_000_000: return f"{n/1_000_000:.1f}M"
        if n >= 1_000: return f"{n/1_000:.1f}K"
        return str(int(n))

    def format_num(self, n):
        if n >= 1_000_000: return f"{n/1_000_000:.1f}M"
        if n >= 1_000: return f"{n/1_000:.1f}K"
        return str(int(n))

    def copy_to_clipboard(self, text):
        """Copy text to clipboard and show feedback"""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.flash_feedback("Copied!")

    def flash_feedback(self, message):
        """Show brief feedback popup"""
        popup = tk.Toplevel(self.root)
        popup.wm_overrideredirect(True)
        popup.attributes('-topmost', True)

        x = self.root.winfo_x() + self.root.winfo_width() // 2 - 40
        y = self.root.winfo_y() + self.root.winfo_height() // 2 - 15
        popup.wm_geometry(f"+{x}+{y}")

        frame = tk.Frame(popup, bg=self.success, padx=15, pady=8)
        frame.pack()
        tk.Label(frame, text=message, bg=self.success, fg="#fff",
                font=("Segoe UI", 10, "bold")).pack()

        popup.after(800, popup.destroy)

    def toggle_expand(self):
        """Toggle compact/expanded view"""
        self.expanded = not self.expanded
        if self.expanded:
            self.root.geometry(f"{self.window_width}x{self.window_height}")
        else:
            self.root.geometry(f"{self.window_width}x80")
        self.build_content()

    def manual_refresh(self):
        """Manual refresh with visual feedback"""
        self.refresh_btn.config(fg=self.success)
        self.refresh_data()
        self.root.after(300, lambda: self.refresh_btn.config(fg=self.text_muted))

    def refresh_data(self):
        """Refresh data and UI"""
        self.load_data()
        self.build_content()

    def refresh_loop(self):
        """Auto refresh"""
        self.refresh_data()
        self.root.after(15000, self.refresh_loop)

    def start_drag(self, e):
        self.drag_x = e.x
        self.drag_y = e.y

    def drag(self, e):
        x = self.root.winfo_x() + e.x - self.drag_x
        y = self.root.winfo_y() + e.y - self.drag_y
        self.root.geometry(f"+{x}+{y}")

    def start_resize(self, e):
        self.resize_x = e.x_root
        self.resize_y = e.y_root
        self.resize_w = self.root.winfo_width()
        self.resize_h = self.root.winfo_height()

    def do_resize(self, e):
        w = max(self.min_width, self.resize_w + e.x_root - self.resize_x)
        h = max(self.min_height, self.resize_h + e.y_root - self.resize_y)
        self.root.geometry(f"{w}x{h}")
        self.window_width = w
        self.window_height = h

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    ClaudeUsageWidget().run()
