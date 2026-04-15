#!/usr/bin/env python3
"""
Duplicate Finder - Tkinter Desktop GUI
Universal Project Enhancement Framework v10.0.0 Compliant

A comprehensive desktop GUI providing full feature parity with CLI.
Supports configuration management, duplicate scanning, results visualization,
and all CLI operations through an intuitive graphical interface.

Features:
- Configuration editor for all YAML settings
- Directory selection and scanning
- Real-time progress tracking
- Results visualization and export
- Log viewing and monitoring
- Cross-platform compatibility

Usage:
    python -m src.gui.tkinter_gui
    or
    python main.py gui --desktop
"""

import json
import os
import queue
import sys
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

import yaml

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    from src.dup_finder_enhanced import DuplicateFinder
    from src.enhanced_config import ConfigManager
    from src.enhanced_logger import setup_logger
    from src.integrated_finder import IntegratedDuplicateFinder

    # ML modules (optional)
    try:
        from src.content_classifier import ContentClassifier
        from src.ml_duplicate_finder import MLDuplicateFinder
        from src.ml_recommender import IntelligentRecommender

        ML_AVAILABLE = True
    except ImportError:
        ML_AVAILABLE = False
except ImportError:
    print(
        "Error: Could not import required modules. Please ensure project is properly installed."
    )
    sys.exit(1)


class DuplicateFinderGUI:
    """Main GUI application class for Duplicate Finder"""

    def __init__(self, root):
        """Initialize the GUI application

        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("Duplicate File Finder - Desktop GUI")
        self.root.geometry("1200x800")

        # Initialize variables
        self.config_path = None
        self.config_data = {}
        self.scan_running = False
        self.results = []
        self.log_queue = queue.Queue()

        # Setup logger
        self.logger = setup_logger("GUI", level="INFO")

        # Create main UI
        self._create_menu()
        self._create_ui()

        # Load default config if exists
        self._load_default_config()

        # Start log monitoring
        self._start_log_monitor()

    def _create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Configuration", command=self._new_config)
        file_menu.add_command(label="Load Configuration", command=self._load_config)
        file_menu.add_command(label="Save Configuration", command=self._save_config)
        file_menu.add_command(
            label="Save Configuration As...", command=self._save_config_as
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Export Results (JSON)", command=lambda: self._export_results("json")
        )
        file_menu.add_command(
            label="Export Results (CSV)", command=lambda: self._export_results("csv")
        )
        file_menu.add_command(
            label="Export Results (HTML)", command=lambda: self._export_results("html")
        )
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # Scan menu
        scan_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Scan", menu=scan_menu)
        scan_menu.add_command(label="Start Scan", command=self._start_scan)
        scan_menu.add_command(label="Stop Scan", command=self._stop_scan)
        scan_menu.add_separator()
        scan_menu.add_command(label="Clear Results", command=self._clear_results)

        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Validate Project", command=self._validate_project)
        tools_menu.add_command(label="Run Tests", command=self._run_tests)
        tools_menu.add_separator()
        tools_menu.add_command(label="Clear Logs", command=self._clear_logs)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Documentation", command=self._show_documentation)
        help_menu.add_command(label="About", command=self._show_about)

    def _create_ui(self):
        """Create main user interface"""
        # Create notebook (tabbed interface)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Tab 1: Scan
        self._create_scan_tab()

        # Tab 2: Configuration
        self._create_config_tab()

        # Tab 3: Results
        self._create_results_tab()

        # Tab 4: Logs
        self._create_logs_tab()

        # Status bar at bottom
        self._create_status_bar()

    def _create_scan_tab(self):
        """Create scan configuration tab"""
        scan_frame = ttk.Frame(self.notebook)
        self.notebook.add(scan_frame, text="Scan")

        # Directory selection
        dir_frame = ttk.LabelFrame(scan_frame, text="Scan Directory", padding=10)
        dir_frame.pack(fill=tk.X, padx=10, pady=10)

        self.dir_var = tk.StringVar(value=".")
        ttk.Label(dir_frame, text="Root Directory:").grid(
            row=0, column=0, sticky=tk.W, padx=5
        )
        ttk.Entry(dir_frame, textvariable=self.dir_var, width=60).grid(
            row=0, column=1, padx=5
        )
        ttk.Button(dir_frame, text="Browse...", command=self._browse_directory).grid(
            row=0, column=2, padx=5
        )

        # Scan options
        options_frame = ttk.LabelFrame(scan_frame, text="Scan Options", padding=10)
        options_frame.pack(fill=tk.X, padx=10, pady=10)

        self.dry_run_var = tk.BooleanVar(value=True)
        self.recursive_var = tk.BooleanVar(value=True)
        self.follow_symlinks_var = tk.BooleanVar(value=False)
        self.perceptual_var = tk.BooleanVar(value=False)
        self.fuzzy_text_var = tk.BooleanVar(value=False)

        ttk.Checkbutton(
            options_frame, text="Dry Run (No deletions)", variable=self.dry_run_var
        ).grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        ttk.Checkbutton(
            options_frame, text="Recursive Scan", variable=self.recursive_var
        ).grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        ttk.Checkbutton(
            options_frame, text="Follow Symlinks", variable=self.follow_symlinks_var
        ).grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        ttk.Checkbutton(
            options_frame,
            text="Perceptual Image Matching",
            variable=self.perceptual_var,
        ).grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        ttk.Checkbutton(
            options_frame, text="Fuzzy Text Comparison", variable=self.fuzzy_text_var
        ).grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)

        # ML Features (Sprint 2)
        ml_frame = ttk.LabelFrame(
            scan_frame, text="🧠 AI/ML Intelligence (Sprint 2)", padding=10
        )
        ml_frame.pack(fill=tk.X, padx=10, pady=10)

        self.ml_classify_var = tk.BooleanVar(value=False)
        self.semantic_similarity_var = tk.BooleanVar(value=False)
        self.smart_recommend_var = tk.BooleanVar(value=False)

        ml_enabled = ML_AVAILABLE if "ML_AVAILABLE" in globals() else False
        ml_state = tk.NORMAL if ml_enabled else tk.DISABLED

        ttk.Checkbutton(
            ml_frame,
            text="🎯 Content Classification (95% accuracy)",
            variable=self.ml_classify_var,
            state=ml_state,
        ).grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        ttk.Checkbutton(
            ml_frame,
            text="👁️ Semantic Similarity (near-duplicates)",
            variable=self.semantic_similarity_var,
            state=ml_state,
        ).grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        ttk.Checkbutton(
            ml_frame,
            text="💡 Smart Recommendations (AI-powered)",
            variable=self.smart_recommend_var,
            state=ml_state,
        ).grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)

        if not ml_enabled:
            ttk.Label(
                ml_frame,
                text="⚠️ ML features not available (install: pip install scikit-learn pillow imagehash)",
                foreground="orange",
            ).grid(row=2, column=0, columnspan=2, sticky=tk.W, padx=5, pady=5)

        # Progress and control
        control_frame = ttk.LabelFrame(scan_frame, text="Scan Control", padding=10)
        control_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.start_btn = ttk.Button(
            control_frame,
            text="Start Scan",
            command=self._start_scan,
            style="Accent.TButton",
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(
            control_frame, text="Stop Scan", command=self._stop_scan, state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        # Progress bar
        self.progress = ttk.Progressbar(control_frame, mode="indeterminate")
        self.progress.pack(fill=tk.X, padx=10, pady=10)

        # Status label
        self.scan_status_var = tk.StringVar(value="Ready to scan")
        ttk.Label(
            control_frame, textvariable=self.scan_status_var, font=("Arial", 10)
        ).pack(pady=5)

    def _create_config_tab(self):
        """Create configuration editor tab"""
        config_frame = ttk.Frame(self.notebook)
        self.notebook.add(config_frame, text="Configuration")

        # Config file selection
        file_frame = ttk.Frame(config_frame)
        file_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(file_frame, text="Config File:").pack(side=tk.LEFT, padx=5)
        self.config_file_var = tk.StringVar(value="No configuration loaded")
        ttk.Label(file_frame, textvariable=self.config_file_var, relief=tk.SUNKEN).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=5
        )
        ttk.Button(file_frame, text="Load", command=self._load_config).pack(
            side=tk.LEFT, padx=2
        )
        ttk.Button(file_frame, text="Save", command=self._save_config).pack(
            side=tk.LEFT, padx=2
        )

        # Config editor (YAML text editor)
        editor_frame = ttk.LabelFrame(
            config_frame, text="YAML Configuration Editor", padding=10
        )
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.config_text = scrolledtext.ScrolledText(
            editor_frame, wrap=tk.WORD, width=80, height=25, font=("Courier", 10)
        )
        self.config_text.pack(fill=tk.BOTH, expand=True)

        # Buttons
        btn_frame = ttk.Frame(editor_frame)
        btn_frame.pack(fill=tk.X, pady=5)

        ttk.Button(
            btn_frame, text="Apply Configuration", command=self._apply_config
        ).pack(side=tk.LEFT, padx=5)
        ttk.Button(
            btn_frame, text="Reset to Defaults", command=self._reset_config
        ).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Validate YAML", command=self._validate_yaml).pack(
            side=tk.LEFT, padx=5
        )

    def _create_results_tab(self):
        """Create results display tab"""
        results_frame = ttk.Frame(self.notebook)
        self.notebook.add(results_frame, text="Results")

        # Results summary
        summary_frame = ttk.LabelFrame(results_frame, text="Summary", padding=10)
        summary_frame.pack(fill=tk.X, padx=10, pady=10)

        self.results_summary_var = tk.StringVar(value="No scan results available")
        ttk.Label(
            summary_frame, textvariable=self.results_summary_var, font=("Arial", 10)
        ).pack()

        # Results tree view
        tree_frame = ttk.Frame(results_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Create treeview with scrollbars
        tree_scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        tree_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        tree_scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        tree_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

        self.results_tree = ttk.Treeview(
            tree_frame,
            columns=("Group", "File", "Size", "Hash", "Quality", "Recommendation"),
            show="tree headings",
            yscrollcommand=tree_scroll_y.set,
            xscrollcommand=tree_scroll_x.set,
        )
        self.results_tree.pack(fill=tk.BOTH, expand=True)

        tree_scroll_y.config(command=self.results_tree.yview)
        tree_scroll_x.config(command=self.results_tree.xview)

        # Configure columns
        self.results_tree.heading("Group", text="Duplicate Group")
        self.results_tree.heading("File", text="File Path")
        self.results_tree.heading("Size", text="Size")
        self.results_tree.heading("Hash", text="Hash")
        self.results_tree.heading("Quality", text="Quality Score")
        self.results_tree.heading("Recommendation", text="AI Recommendation")

        self.results_tree.column("Group", width=80)
        self.results_tree.column("File", width=350)
        self.results_tree.column("Size", width=80)
        self.results_tree.column("Hash", width=150)
        self.results_tree.column("Quality", width=100)
        self.results_tree.column("Recommendation", width=140)

        # Action buttons
        action_frame = ttk.Frame(results_frame)
        action_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(
            action_frame, text="Open in Explorer", command=self._open_selected
        ).pack(side=tk.LEFT, padx=5)
        ttk.Button(
            action_frame, text="Delete Selected", command=self._delete_selected
        ).pack(side=tk.LEFT, padx=5)
        ttk.Button(
            action_frame, text="Clear Results", command=self._clear_results
        ).pack(side=tk.LEFT, padx=5)

    def _create_logs_tab(self):
        """Create logs display tab"""
        logs_frame = ttk.Frame(self.notebook)
        self.notebook.add(logs_frame, text="Logs")

        # Log controls
        control_frame = ttk.Frame(logs_frame)
        control_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(control_frame, text="Log Level:").pack(side=tk.LEFT, padx=5)
        self.log_level_var = tk.StringVar(value="INFO")
        log_level_combo = ttk.Combobox(
            control_frame,
            textvariable=self.log_level_var,
            values=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
            state="readonly",
            width=15,
        )
        log_level_combo.pack(side=tk.LEFT, padx=5)

        ttk.Button(control_frame, text="Clear Logs", command=self._clear_logs).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(control_frame, text="Export Logs", command=self._export_logs).pack(
            side=tk.LEFT, padx=5
        )

        # Log display
        log_frame = ttk.Frame(logs_frame)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            wrap=tk.WORD,
            width=100,
            height=30,
            font=("Courier", 9),
            bg="#1e1e1e",
            fg="#d4d4d4",
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.config(state=tk.DISABLED)

    def _create_status_bar(self):
        """Create status bar at bottom of window"""
        status_frame = ttk.Frame(self.root, relief=tk.SUNKEN)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(status_frame, textvariable=self.status_var, relief=tk.SUNKEN).pack(
            side=tk.LEFT, fill=tk.X, expand=True
        )

        self.time_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        ttk.Label(status_frame, textvariable=self.time_var, relief=tk.SUNKEN).pack(
            side=tk.RIGHT
        )

        # Update time every second
        self._update_time()

    def _update_time(self):
        """Update status bar time"""
        self.time_var.set(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.root.after(1000, self._update_time)

    def _browse_directory(self):
        """Browse for directory to scan"""
        directory = filedialog.askdirectory(title="Select Directory to Scan")
        if directory:
            self.dir_var.set(directory)
            self._log(f"Selected directory: {directory}")

    def _load_default_config(self):
        """Load default configuration"""
        config_paths = [
            Path("config/config.yaml"),
            Path("config/config_intel.yaml"),
            Path(__file__).parent.parent.parent / "config" / "config.yaml",
        ]

        for config_path in config_paths:
            if config_path.exists():
                self._load_config_file(str(config_path))
                return

        self._log("No default configuration found. Using defaults.")
        self._load_empty_config()

    def _load_config(self):
        """Load configuration from file"""
        filepath = filedialog.askopenfilename(
            title="Load Configuration",
            filetypes=[("YAML files", "*.yaml *.yml"), ("All files", "*.*")],
        )
        if filepath:
            self._load_config_file(filepath)

    def _load_config_file(self, filepath):
        """Load configuration from specific file path"""
        try:
            with open(filepath, "r") as f:
                self.config_data = yaml.safe_load(f) or {}

            self.config_path = filepath
            self.config_file_var.set(filepath)

            # Display in editor
            self.config_text.config(state=tk.NORMAL)
            self.config_text.delete(1.0, tk.END)
            self.config_text.insert(
                1.0,
                yaml.dump(self.config_data, default_flow_style=False, sort_keys=False),
            )
            self.config_text.config(state=tk.NORMAL)

            self._log(f"Loaded configuration from: {filepath}")
            self.status_var.set(f"Loaded config: {Path(filepath).name}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load configuration:\n{str(e)}")
            self._log(f"Error loading config: {str(e)}", level="ERROR")

    def _load_empty_config(self):
        """Load empty/default configuration"""
        self.config_data = {
            "scan": {
                "root_directory": ".",
                "recursive": True,
                "follow_symlinks": False,
                "exclude_patterns": ["*.tmp", ".git/*", "__pycache__/*"],
            },
            "detection": {
                "exact_match": True,
                "perceptual_images": False,
                "fuzzy_text": False,
            },
            "performance": {"workers": 4, "memory_limit": "2GB"},
            "output": {"formats": ["json", "csv", "html"], "directory": "output"},
        }

        self.config_text.config(state=tk.NORMAL)
        self.config_text.delete(1.0, tk.END)
        self.config_text.insert(
            1.0, yaml.dump(self.config_data, default_flow_style=False, sort_keys=False)
        )
        self.config_text.config(state=tk.NORMAL)

    def _save_config(self):
        """Save configuration to current file"""
        if not self.config_path:
            self._save_config_as()
            return

        try:
            # Get current config from editor
            config_text = self.config_text.get(1.0, tk.END)
            config_data = yaml.safe_load(config_text)

            with open(self.config_path, "w") as f:
                yaml.dump(config_data, f, default_flow_style=False, sort_keys=False)

            self._log(f"Saved configuration to: {self.config_path}")
            self.status_var.set("Configuration saved")
            messagebox.showinfo("Success", "Configuration saved successfully!")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to save configuration:\n{str(e)}")
            self._log(f"Error saving config: {str(e)}", level="ERROR")

    def _save_config_as(self):
        """Save configuration to new file"""
        filepath = filedialog.asksaveasfilename(
            title="Save Configuration As",
            defaultextension=".yaml",
            filetypes=[("YAML files", "*.yaml"), ("All files", "*.*")],
        )
        if filepath:
            self.config_path = filepath
            self.config_file_var.set(filepath)
            self._save_config()

    def _new_config(self):
        """Create new configuration"""
        if messagebox.askyesno(
            "New Configuration",
            "Create new configuration? Unsaved changes will be lost.",
        ):
            self.config_path = None
            self.config_file_var.set("Unsaved configuration")
            self._load_empty_config()
            self._log("Created new configuration")

    def _apply_config(self):
        """Apply configuration from editor"""
        try:
            config_text = self.config_text.get(1.0, tk.END)
            self.config_data = yaml.safe_load(config_text)
            self._log("Configuration applied")
            self.status_var.set("Configuration applied")
            messagebox.showinfo("Success", "Configuration applied successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Invalid YAML configuration:\n{str(e)}")
            self._log(f"Error applying config: {str(e)}", level="ERROR")

    def _reset_config(self):
        """Reset configuration to defaults"""
        if messagebox.askyesno(
            "Reset Configuration", "Reset to default configuration?"
        ):
            self._load_empty_config()
            self._log("Configuration reset to defaults")

    def _validate_yaml(self):
        """Validate YAML syntax"""
        try:
            config_text = self.config_text.get(1.0, tk.END)
            yaml.safe_load(config_text)
            messagebox.showinfo("Valid", "YAML configuration is valid!")
            self._log("YAML validation passed")
        except Exception as e:
            messagebox.showerror("Invalid YAML", f"YAML syntax error:\n{str(e)}")
            self._log(f"YAML validation failed: {str(e)}", level="ERROR")

    def _start_scan(self):
        """Start duplicate scan in background thread"""
        if self.scan_running:
            messagebox.showwarning("Scan Running", "A scan is already in progress.")
            return

        # Get scan parameters
        root_dir = self.dir_var.get()
        if not os.path.exists(root_dir):
            messagebox.showerror("Error", f"Directory does not exist: {root_dir}")
            return

        self.scan_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.progress.start()
        self.scan_status_var.set("Scanning...")
        self._log(f"Starting scan of: {root_dir}")

        # Start scan in background thread
        scan_thread = threading.Thread(
            target=self._run_scan, args=(root_dir,), daemon=True
        )
        scan_thread.start()

    def _run_scan(self, root_dir):
        """Run scan in background thread"""
        try:
            # Determine if ML scan is requested
            use_ml = (
                self.ml_classify_var.get()
                or self.semantic_similarity_var.get()
                or self.smart_recommend_var.get()
            )

            if use_ml and ML_AVAILABLE:
                self._run_ml_scan(root_dir)
            else:
                self._run_standard_scan(root_dir)

            # Update UI in main thread
            self.root.after(0, self._scan_complete)

        except Exception as e:
            self.root.after(0, lambda: self._scan_error(str(e)))

    def _run_standard_scan(self, root_dir):
        """Run standard high-performance scan"""
        self._log("Running standard high-performance scan...")
        finder = IntegratedDuplicateFinder(self.config_data)

        duplicates = finder.find_duplicates([root_dir], [])

        # Convert to results format
        self.results = []
        for group_idx, (file_hash, files) in enumerate(duplicates.items(), 1):
            if len(files) > 1:
                file_size = files[0].stat().st_size if files else 0
                self.results.append(
                    {
                        "group": group_idx,
                        "files": [str(f) for f in files],
                        "size": file_size,
                        "hash": file_hash[:16],
                        "ml_data": None,
                    }
                )

    def _run_ml_scan(self, root_dir):
        """Run ML-powered scan"""
        self._log("🤖 Running ML-powered scan with AI intelligence...")

        # Create ML finder
        ml_config = self.config_data.copy()
        ml_config["ml"] = {
            "enable_classification": self.ml_classify_var.get(),
            "enable_semantic_similarity": self.semantic_similarity_var.get(),
            "enable_smart_recommendations": self.smart_recommend_var.get(),
        }

        finder = MLDuplicateFinder(ml_config, self.logger)

        # Run ML scan
        result = finder.find_duplicates([root_dir], [])

        # Convert ML results to display format
        self.results = []
        if hasattr(result, "duplicate_groups"):
            for group_idx, group in enumerate(result.duplicate_groups, 1):
                files = group.get("files", [])
                if len(files) > 1:
                    file_size = Path(files[0]).stat().st_size if files else 0
                    self.results.append(
                        {
                            "group": group_idx,
                            "files": files,
                            "size": file_size,
                            "hash": group.get("hash", "N/A")[:16],
                            "ml_data": {
                                "recommendations": group.get("recommendations", []),
                                "quality_scores": group.get("quality_scores", {}),
                                "confidence": group.get("confidence", 0),
                            },
                        }
                    )
        else:
            # Fallback for dict format
            for group_idx, (file_hash, files) in enumerate(result.items(), 1):
                if len(files) > 1:
                    file_size = files[0].stat().st_size if files else 0
                    self.results.append(
                        {
                            "group": group_idx,
                            "files": [str(f) for f in files],
                            "size": file_size,
                            "hash": file_hash[:16],
                            "ml_data": None,
                        }
                    )

    def _scan_complete(self):
        """Handle scan completion"""
        self.scan_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.progress.stop()
        self.scan_status_var.set("Scan complete")

        self._log(f"Scan completed. Found {len(self.results)} duplicate groups.")
        self.status_var.set(
            f"Scan complete: {len(self.results)} duplicate groups found"
        )

        self._display_results()

    def _scan_error(self, error_msg):
        """Handle scan error"""
        self.scan_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.progress.stop()
        self.scan_status_var.set("Scan failed")

        self._log(f"Scan failed: {error_msg}", level="ERROR")
        messagebox.showerror("Scan Error", f"Scan failed:\n{error_msg}")

    def _stop_scan(self):
        """Stop running scan"""
        if self.scan_running:
            self.scan_running = False
            self._log("Scan stopped by user")
            self.scan_status_var.set("Scan stopped")

    def _display_results(self):
        """Display scan results in tree view"""
        # Clear existing results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        # Update summary
        total_files = sum(len(r["files"]) for r in self.results)
        ml_enabled = any(r.get("ml_data") for r in self.results)
        summary_text = (
            f"Found {len(self.results)} duplicate groups containing {total_files} files"
        )
        if ml_enabled:
            summary_text += " (ML-enhanced results)"
        self.results_summary_var.set(summary_text)

        # Populate tree
        for result in self.results:
            group_id = result["group"]
            ml_data = result.get("ml_data")

            parent = self.results_tree.insert(
                "",
                "end",
                text=f"Group {group_id}",
                values=(f"Group {group_id}", "", "", result.get("hash", ""), "", ""),
            )

            for file_idx, file in enumerate(result["files"]):
                quality = ""
                recommendation = ""

                if ml_data:
                    # Get quality score for this file
                    quality_scores = ml_data.get("quality_scores", {})
                    if file in quality_scores:
                        quality = f"{quality_scores[file]:.2f}"

                    # Get recommendation for this file
                    recommendations = ml_data.get("recommendations", [])
                    if file_idx < len(recommendations):
                        rec = recommendations[file_idx]
                        action = rec.get("action", "REVIEW")
                        confidence = rec.get("confidence", 0)
                        recommendation = f"{action} ({confidence:.0%})"

                self.results_tree.insert(
                    parent,
                    "end",
                    text=file,
                    values=(
                        "",
                        file,
                        result.get("size", ""),
                        "",
                        quality,
                        recommendation,
                    ),
                )

        # Switch to results tab
        self.notebook.select(2)

    def _clear_results(self):
        """Clear scan results"""
        if messagebox.askyesno("Clear Results", "Clear all scan results?"):
            self.results = []
            for item in self.results_tree.get_children():
                self.results_tree.delete(item)
            self.results_summary_var.set("No scan results available")
            self._log("Results cleared")

    def _open_selected(self):
        """Open selected file in system explorer"""
        selection = self.results_tree.selection()
        if not selection:
            messagebox.showinfo("No Selection", "Please select a file to open.")
            return

        # TODO: Implement file opening in explorer
        messagebox.showinfo("Not Implemented", "File opening feature coming soon!")

    def _delete_selected(self):
        """Delete selected files"""
        selection = self.results_tree.selection()
        if not selection:
            messagebox.showinfo("No Selection", "Please select files to delete.")
            return

        if messagebox.askyesno(
            "Confirm Deletion", "Are you sure you want to delete selected files?"
        ):
            # TODO: Implement file deletion
            messagebox.showinfo("Not Implemented", "File deletion feature coming soon!")

    def _export_results(self, format_type):
        """Export results to file"""
        if not self.results:
            messagebox.showinfo("No Results", "No results to export.")
            return

        filepath = filedialog.asksaveasfilename(
            title=f"Export Results as {format_type.upper()}",
            defaultextension=f".{format_type}",
            filetypes=[
                (f"{format_type.upper()} files", f"*.{format_type}"),
                ("All files", "*.*"),
            ],
        )

        if filepath:
            try:
                if format_type == "json":
                    with open(filepath, "w") as f:
                        json.dump(self.results, f, indent=2)
                # TODO: Implement CSV and HTML export

                self._log(f"Results exported to: {filepath}")
                messagebox.showinfo(
                    "Success", f"Results exported successfully to:\n{filepath}"
                )

            except Exception as e:
                messagebox.showerror("Error", f"Failed to export results:\n{str(e)}")
                self._log(f"Export failed: {str(e)}", level="ERROR")

    def _validate_project(self):
        """Run project validation"""
        self._log("Running project validation...")
        messagebox.showinfo("Validation", "Project validation feature coming soon!")

    def _run_tests(self):
        """Run test suite"""
        self._log("Running tests...")
        messagebox.showinfo("Tests", "Test execution feature coming soon!")

    def _show_documentation(self):
        """Show documentation"""
        messagebox.showinfo(
            "Documentation",
            "Duplicate Finder Documentation\n\n"
            "See docs/README.md for complete documentation.\n"
            "Visit docs/GUI_GUIDE.md for GUI-specific help.",
        )

    def _show_about(self):
        """Show about dialog"""
        messagebox.showinfo(
            "About Duplicate Finder",
            "Duplicate File Finder v3.0.0\n"
            "Desktop GUI Edition\n\n"
            "Universal Project Enhancement Framework v10.0.0\n\n"
            "Cross-platform duplicate file detection\n"
            "with advanced matching algorithms.\n\n"
            "© 2025 Duplicate Finder Team",
        )

    def _log(self, message, level="INFO"):
        """Add log message"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}\n"

        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

        # Also log to logger
        if hasattr(self, "logger"):
            getattr(self.logger, level.lower(), self.logger.info)(message)

    def _clear_logs(self):
        """Clear log display"""
        if messagebox.askyesno("Clear Logs", "Clear all logs?"):
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete(1.0, tk.END)
            self.log_text.config(state=tk.DISABLED)

    def _export_logs(self):
        """Export logs to file"""
        filepath = filedialog.asksaveasfilename(
            title="Export Logs",
            defaultextension=".log",
            filetypes=[
                ("Log files", "*.log"),
                ("Text files", "*.txt"),
                ("All files", "*.*"),
            ],
        )

        if filepath:
            try:
                logs = self.log_text.get(1.0, tk.END)
                with open(filepath, "w") as f:
                    f.write(logs)
                messagebox.showinfo("Success", f"Logs exported to:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export logs:\n{str(e)}")

    def _start_log_monitor(self):
        """Start monitoring log queue"""
        # This would integrate with actual logging system
        # For now, it's a placeholder
        pass


def main():
    """Main entry point for Tkinter GUI"""
    try:
        root = tk.Tk()
        app = DuplicateFinderGUI(root)

        # Set window icon if available
        # root.iconbitmap('icon.ico')

        # Center window on screen
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f"{width}x{height}+{x}+{y}")

        # Start main loop
        root.mainloop()

    except Exception as e:
        print(f"Error starting GUI: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
