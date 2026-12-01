import os
import json
import base64
import zipfile
import tempfile
import webbrowser
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import requests

# ==============================================================================
# RMA Soft - GitHub Otomatik Proje, Sürüm, Dosya & Global Arama Yöneticisi (v4.2)
# Web: www.rmasoft.com
# ==============================================================================

CONFIG_FILENAME = "rma_github_config.json"
USER_CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".rma_github_publisher")
CONFIG_FILE = os.path.join(USER_CONFIG_DIR, CONFIG_FILENAME)
LEGACY_LOCAL_CONFIG = os.path.abspath(CONFIG_FILENAME)

DEFAULT_IGNORE_DIRS = {".git", ".rma_github_publisher"}
DEFAULT_IGNORE_EXTS = {".tmp", ".bak"}

BINARY_EXTENSIONS = {
    ".exe", ".dll", ".zip", ".rar", ".7z", ".tar", ".gz", ".png", ".jpg",
    ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".pdf", ".mp3", ".mp4",
    ".wav", ".avi", ".mkv", ".apk", ".msi", ".dmg", ".bin", ".dat", ".db",
    ".sqlite", ".sqlite3", ".woff", ".woff2", ".ttf", ".eot"
}


class RMAGitHubPublisher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("RMA Soft - GitHub Proje, Sürüm, Dosya & Keşfet Yöneticisi | www.rmasoft.com")
        self.geometry("1220x860")
        self.minsize(1100, 800)
        self.configure(bg="#181825")

        # Durum değişkenleri
        self.selected_folder = tk.StringVar()
        self.github_token = tk.StringVar()
        self.github_username = tk.StringVar()
        self.repo_name = tk.StringVar()
        self.repo_desc = tk.StringVar()
        self.is_private = tk.BooleanVar(value=False)
        self.create_new_repo = tk.BooleanVar(value=False)

        # Ek Özellik Değişkenleri
        self.auto_readme_var = tk.BooleanVar(value=True)
        self.create_release_var = tk.BooleanVar(value=True)
        self.auto_zip_asset_var = tk.BooleanVar(value=True)
        self.extra_asset_path = tk.StringVar()

        self.release_tag = tk.StringVar(value="v1.0.0")
        self.release_title = tk.StringVar(value="İlk Kararlı Sürüm (v1.0.0)")
        self.commit_message = tk.StringVar(value="Tüm proje ve alt klasör dosyaları yüklendi")
        self.last_published_url = ""

        # Global Arama Değişkenleri
        self.global_search_query = tk.StringVar()
        self.global_search_sort = tk.StringVar(value="stars")
        self.global_search_results = {}

        # Dosya ve Depo listesi verileri
        self.file_items = {}
        self.subfolder_count = 0
        self.repos_list = []
        self.repos_full_data = {}
        self.current_releases_data = {}
        self.remote_repo_tree_items = {}
        self.selected_repo_branch = "main"

        self._setup_styles()
        self._build_ui()
        self._load_config()

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        bg_dark = "#181825"
        bg_panel = "#1e1e2e"
        bg_card = "#26263a"
        fg_text = "#cdd6f4"
        fg_muted = "#9399b2"
        accent = "#89b4fa"
        accent_green = "#a6e3a1"
        accent_red = "#f38ba8"
        accent_yellow = "#f9e2af"

        style.configure("TFrame", background=bg_dark)
        style.configure("Panel.TFrame", background=bg_panel)
        style.configure("Card.TFrame", background=bg_card)

        style.configure("TLabel", background=bg_dark, foreground=fg_text, font=("Segoe UI", 10))
        style.configure("Panel.TLabel", background=bg_panel, foreground=fg_text, font=("Segoe UI", 9))
        style.configure("Hint.TLabel", background=bg_panel, foreground=fg_muted, font=("Segoe UI", 8, "italic"))
        style.configure("Header.TLabel", background=bg_dark, foreground=accent, font=("Segoe UI", 14, "bold"))
        style.configure("StepTitle.TLabel", background=bg_panel, foreground=accent, font=("Segoe UI", 10, "bold"))

        style.configure("TCheckbutton", background=bg_panel, foreground=fg_text, font=("Segoe UI", 9))
        style.map("TCheckbutton", background=[("active", bg_panel)])

        style.configure("TButton", font=("Segoe UI", 9), padding=5)
        style.configure("Accent.TButton", background=accent, foreground="#11111b", font=("Segoe UI", 9, "bold"), padding=6)
        style.map("Accent.TButton", background=[("active", "#b4befe")])

        style.configure("Success.TButton", background=accent_green, foreground="#11111b", font=("Segoe UI", 11, "bold"), padding=10)
        style.map("Success.TButton", background=[("active", "#94e2d5")])

        style.configure("Download.TButton", background=accent_yellow, foreground="#11111b", font=("Segoe UI", 9, "bold"), padding=6)
        style.map("Download.TButton", background=[("active", "#fae3b0")])

        style.configure("Danger.TButton", background=accent_red, foreground="#11111b", font=("Segoe UI", 9, "bold"), padding=6)
        style.map("Danger.TButton", background=[("active", "#eba0ac")])

        style.configure("TNotebook", background=bg_dark, borderwidth=0)
        style.configure("TNotebook.Tab", background="#313244", foreground=fg_text, padding=(14, 7), font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", accent)], foreground=[("selected", "#11111b")])

        style.configure(
            "Treeview",
            background="#11111b",
            foreground=fg_text,
            fieldbackground="#11111b",
            rowheight=26,
            font=("Consolas", 9)
        )
        style.configure("Treeview.Heading", background="#313244", foreground=fg_text, font=("Segoe UI", 9, "bold"))

    def _build_ui(self):
        # ---------------- ÜST BAŞLIK ÇUBUĞU ----------------
        top_bar = ttk.Frame(self, padding=(16, 10, 16, 6))
        top_bar.pack(fill="x")

        title_box = ttk.Frame(top_bar)
        title_box.pack(side="left")
        ttk.Label(title_box, text="RMA GitHub Proje, Sürüm & Global Depo Yöneticisi", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            title_box,
            text="Projelerinizi yükleyin, depo içindeki dosya/klasörleri önizleyin veya silin, ZIP indirin ve GitHub'da arama yapın.",
            foreground="#a6adc8",
            font=("Segoe UI", 9)
        ).pack(anchor="w")

        right_top = ttk.Frame(top_bar)
        right_top.pack(side="right")
        self.btn_open_web = ttk.Button(
            right_top,
            text="🌐 Son Yayını Tarayıcıda Aç",
            state="disabled",
            command=self._open_published_url
        )
        self.btn_open_web.pack(side="top", anchor="e", pady=(0, 2))
        ttk.Label(right_top, text="www.rmasoft.com", foreground="#89b4fa", font=("Segoe UI", 9, "bold")).pack(anchor="e")

        # ---------------- ORTAK HESAP BAĞLANTI ÇUBUĞU ----------------
        auth_bar = ttk.Frame(self, style="Panel.TFrame", padding=(12, 8))
        auth_bar.pack(fill="x", padx=16, pady=(2, 8))

        ttk.Label(auth_bar, text="GitHub Token:", style="StepTitle.TLabel").pack(side="left", padx=(0, 8))
        self.entry_token = ttk.Entry(auth_bar, textvariable=self.github_token, show="*", width=40)
        self.entry_token.pack(side="left", padx=(0, 6))
        ttk.Button(auth_bar, text="Göster/Gizle", command=self._toggle_token_visibility).pack(side="left", padx=(0, 6))
        ttk.Button(auth_bar, text="Bağlan ve Kaydet", style="Accent.TButton", command=self._verify_and_save_token).pack(side="left", padx=(0, 6))
        ttk.Button(auth_bar, text="Token'ı Sil", style="Danger.TButton", command=self._clear_saved_token).pack(side="left", padx=(0, 10))

        self.lbl_user_status = ttk.Label(auth_bar, text="● Bağlı Değil", style="Panel.TLabel", foreground="#f38ba8")
        self.lbl_user_status.pack(side="right")

        # ---------------- SEKMELİ ANA ALAN ----------------
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 4))

        self.tab_publish = ttk.Frame(self.notebook)
        self.tab_manage = ttk.Frame(self.notebook)
        self.tab_search = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_publish, text="  🚀 Proje Yükle ve Yayınla  ")
        self.notebook.add(self.tab_manage, text="  🗂️ GitHub Paylaşımlarım & Silme  ")
        self.notebook.add(self.tab_search, text="  🔍 GitHub Global Arama & İndir  ")

        self._build_publish_tab()
        self._build_manage_tab()
        self._build_search_tab()

        # ---------------- ALT İLERLEME VE CANLI İŞLEM GÜNLÜĞÜ ----------------
        bottom_panel = ttk.Frame(self, padding=(16, 4, 16, 12))
        bottom_panel.pack(fill="x")

        self.progress = ttk.Progressbar(bottom_panel, mode="determinate")
        self.progress.pack(fill="x", pady=(0, 6))

        self.txt_log = tk.Text(
            bottom_panel,
            height=4,
            bg="#11111b",
            fg="#a6adc8",
            font=("Consolas", 9),
            relief="flat",
            state="disabled",
            padx=8,
            pady=4
        )
        self.txt_log.pack(fill="x")
        self._log(f"Program hazır. Token güvenli kullanıcı dizininde saklanır: {CONFIG_FILE}")

    # ==========================================================================
    # SEKME 1: PROJE YÜKLEME VE YAYINLAMA ARAYÜZÜ
    # ==========================================================================
    def _build_publish_tab(self):
        main_container = ttk.Frame(self.tab_publish, padding=(0, 8, 0, 0))
        main_container.pack(fill="both", expand=True)

        left_col = ttk.Frame(main_container)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 8))

        right_col = ttk.Frame(main_container, width=440)
        right_col.pack(side="right", fill="both", padx=(8, 0))
        right_col.pack_propagate(False)

        # ADIM 1: Klasör Seçimi
        step1_panel = ttk.Frame(left_col, style="Panel.TFrame", padding=12)
        step1_panel.pack(fill="x", pady=(0, 10))

        ttk.Label(step1_panel, text="ADIM 1: Bilgisayarınızdan Ana Proje Klasörünü Seçin", style="StepTitle.TLabel").pack(anchor="w")
        ttk.Label(
            step1_panel,
            text="Ana klasör ve içindeki TÜM alt klasörler (css, js, img, includes vb.) eksiksiz taranır.",
            style="Hint.TLabel"
        ).pack(anchor="w", pady=(2, 6))

        f_row = ttk.Frame(step1_panel, style="Panel.TFrame")
        f_row.pack(fill="x")
        ttk.Entry(f_row, textvariable=self.selected_folder, state="readonly").pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(f_row, text="📁 Proje Klasörü Seç...", style="Accent.TButton", command=self._select_folder).pack(side="right")

        # ADIM 2: Dosya Seçim Tablosu
        step2_panel = ttk.Frame(left_col, style="Panel.TFrame", padding=12)
        step2_panel.pack(fill="both", expand=True)

        header_f = ttk.Frame(step2_panel, style="Panel.TFrame")
        header_f.pack(fill="x", pady=(0, 4))
        ttk.Label(header_f, text="ADIM 2: Yüklenecek Dosya ve Alt Klasör İçeriği", style="StepTitle.TLabel").pack(side="left")
        self.lbl_file_count = ttk.Label(header_f, text="0 dosya seçili (0 B)", style="Panel.TLabel", foreground="#a6e3a1")
        self.lbl_file_count.pack(side="right")

        btn_bar = ttk.Frame(step2_panel, style="Panel.TFrame")
        btn_bar.pack(fill="x", pady=(2, 6))
        ttk.Button(btn_bar, text="✔ Tümünü Seç", command=lambda: self._toggle_all_files(True)).pack(side="left", padx=(0, 5))
        ttk.Button(btn_bar, text="✖ Seçimi Temizle", command=lambda: self._toggle_all_files(False)).pack(side="left", padx=(0, 5))
        ttk.Button(btn_bar, text="🔄 Listeyi Yenile", command=self._scan_folder).pack(side="left")
        ttk.Label(btn_bar, text="İpucu: Satıra çift tıklayarak seçimi değiştirebilirsiniz", style="Hint.TLabel").pack(side="right")

        tree_frame = ttk.Frame(step2_panel, style="Panel.TFrame")
        tree_frame.pack(fill="both", expand=True)

        columns = ("secim", "klasor", "dosya", "boyut")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("secim", text="Durum")
        self.tree.heading("klasor", text="Klasör Konumu")
        self.tree.heading("dosya", text="Dosya Adı")
        self.tree.heading("boyut", text="Boyut")

        self.tree.column("secim", width=85, anchor="center")
        self.tree.column("klasor", width=190, anchor="w")
        self.tree.column("dosya", width=210, anchor="w")
        self.tree.column("boyut", width=80, anchor="e")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", self._on_tree_double_click)
        self.tree.bind("<space>", self._on_tree_double_click)

        # SAĞ SÜTUN - ADIM 3: Depo (Repository) Ayarları
        step3_panel = ttk.Frame(right_col, style="Panel.TFrame", padding=12)
        step3_panel.pack(fill="x", pady=(0, 10))

        ttk.Label(step3_panel, text="ADIM 3: Proje Deposu (Repository) Ayarları", style="StepTitle.TLabel").pack(anchor="w")
        ttk.Label(
            step3_panel,
            text="Mevcut bir projenizi güncelleyebilir veya sıfırdan yeni bir depo açabilirsiniz.",
            style="Hint.TLabel"
        ).pack(anchor="w", pady=(2, 6))

        repo_mode_row = ttk.Frame(step3_panel, style="Panel.TFrame")
        repo_mode_row.pack(fill="x", pady=(0, 4))
        ttk.Checkbutton(
            repo_mode_row,
            text="Yeni Depo (Repository) Oluştur",
            variable=self.create_new_repo,
            command=self._toggle_repo_mode
        ).pack(side="left")

        self.chk_private = ttk.Checkbutton(
            repo_mode_row,
            text="Gizli Depo (Sadece Ben Göreyim)",
            variable=self.is_private,
            state="disabled"
        )
        self.chk_private.pack(side="right")

        ttk.Label(step3_panel, text="Depo Adı (Türkçe karakter ve boşluk kullanmayın):", style="Panel.TLabel").pack(anchor="w")
        self.combo_repo = ttk.Combobox(step3_panel, textvariable=self.repo_name)
        self.combo_repo.pack(fill="x", pady=(2, 6))

        ttk.Label(step3_panel, text="Kısa Proje Açıklaması (İsteğe bağlı):", style="Panel.TLabel").pack(anchor="w")
        ttk.Entry(step3_panel, textvariable=self.repo_desc).pack(fill="x", pady=(2, 6))

        ttk.Checkbutton(
            step3_panel,
            text="Proje tanıtımı için otomatik README.md dosyası oluştur ve ekle",
            variable=self.auto_readme_var
        ).pack(anchor="w")

        # ADIM 4: Sürüm (Release) ve İndirilebilir Paket Ayarları
        step4_panel = ttk.Frame(right_col, style="Panel.TFrame", padding=12)
        step4_panel.pack(fill="both", expand=True, pady=(0, 10))

        ttk.Label(step4_panel, text="ADIM 4: Sürüm (Release) ve Paketleme", style="StepTitle.TLabel").pack(anchor="w")
        ttk.Checkbutton(
            step4_panel,
            text="GitHub Sürümü (Release) Yayınla",
            variable=self.create_release_var
        ).pack(anchor="w", pady=(4, 6))

        tag_row = ttk.Frame(step4_panel, style="Panel.TFrame")
        tag_row.pack(fill="x", pady=(0, 6))

        ttk.Label(tag_row, text="Sürüm No:", style="Panel.TLabel").pack(side="left", padx=(0, 6))
        ttk.Entry(tag_row, textvariable=self.release_tag, width=12).pack(side="left", padx=(0, 6))
        ttk.Button(tag_row, text="+Yama (0.0.1)", command=lambda: self._bump_version("patch")).pack(side="left", padx=(0, 4))
        ttk.Button(tag_row, text="+Özellik (0.1.0)", command=lambda: self._bump_version("minor")).pack(side="left")

        ttk.Label(step4_panel, text="Sürüm Başlığı:", style="Panel.TLabel").pack(anchor="w")
        ttk.Entry(step4_panel, textvariable=self.release_title).pack(fill="x", pady=(2, 6))

        ttk.Checkbutton(
            step4_panel,
            text="Tüm alt klasörlerle birlikte otomatik ZIP yapıp sürüme ekle",
            variable=self.auto_zip_asset_var
        ).pack(anchor="w", pady=(0, 4))

        asset_row = ttk.Frame(step4_panel, style="Panel.TFrame")
        asset_row.pack(fill="x", pady=(0, 6))
        ttk.Entry(asset_row, textvariable=self.extra_asset_path, state="readonly").pack(side="left", fill="x", expand=True, padx=(0, 4))
        ttk.Button(asset_row, text="Hazır EXE/ZIP Seç...", command=self._select_extra_asset).pack(side="left", padx=(0, 2))
        ttk.Button(asset_row, text="✖", width=3, command=lambda: self.extra_asset_path.set("")).pack(side="right")

        ttk.Label(step4_panel, text="Bu Sürümde Neler Yeni? (Sürüm Notları):", style="Panel.TLabel").pack(anchor="w", pady=(2, 2))
        self.txt_release_notes = tk.Text(
            step4_panel,
            height=4,
            bg="#11111b",
            fg="#cdd6f4",
            insertbackground="white",
            font=("Segoe UI", 9),
            relief="flat",
            padx=8,
            pady=6
        )
        self.txt_release_notes.insert("1.0", "• İlk kararlı sürüm yayınlandı.\n• Tüm proje dosyaları ve alt klasörler eklendi.")
        self.txt_release_notes.pack(fill="both", expand=True)

        self.btn_publish = ttk.Button(
            right_col,
            text="🚀 Tüm Dosya ve Alt Klasörleri GitHub'a Yükle",
            style="Success.TButton",
            command=self._start_publish_thread
        )
        self.btn_publish.pack(fill="x")

    # ==========================================================================
    # SEKME 2: GITHUB PAYLAŞIMLARIM, DOSYA ÖNİZLEME, SİLME VE ZIP İNDİRME
    # ==========================================================================
    def _build_manage_tab(self):
        manage_container = ttk.Frame(self.tab_manage, padding=(0, 8, 0, 0))
        manage_container.pack(fill="both", expand=True)

        # Sol Panel: Depo Listesi
        repo_list_panel = ttk.Frame(manage_container, style="Panel.TFrame", padding=12)
        repo_list_panel.pack(side="left", fill="both", expand=True, padx=(0, 8))

        top_m = ttk.Frame(repo_list_panel, style="Panel.TFrame")
        top_m.pack(fill="x", pady=(0, 6))
        ttk.Label(top_m, text="GitHub Hesabınızdaki Tüm Projeler (Repositories)", style="StepTitle.TLabel").pack(side="left")
        self.lbl_repo_total = ttk.Label(top_m, text="0 proje", style="Panel.TLabel", foreground="#a6e3a1")
        self.lbl_repo_total.pack(side="right")

        bar_m = ttk.Frame(repo_list_panel, style="Panel.TFrame")
        bar_m.pack(fill="x", pady=(0, 6))
        ttk.Button(bar_m, text="🔄 Yenile", style="Accent.TButton", command=self._refresh_repositories_list).pack(side="left", padx=(0, 5))
        ttk.Button(bar_m, text="📥 ZIP İndir", style="Download.TButton", command=self._download_selected_own_repo_zip).pack(side="left", padx=(0, 5))
        ttk.Button(bar_m, text="🌐 Tarayıcıda Aç", command=self._open_selected_repo_in_browser).pack(side="left", padx=(0, 5))
        ttk.Button(bar_m, text="🗑️ Projeyi Tamamen Sil", style="Danger.TButton", command=self._delete_selected_repo).pack(side="right")

        tree_m_frame = ttk.Frame(repo_list_panel, style="Panel.TFrame")
        tree_m_frame.pack(fill="both", expand=True)

        cols_m = ("ad", "gorunurluk", "guncelleme", "aciklama")
        self.tree_repos = ttk.Treeview(tree_m_frame, columns=cols_m, show="headings", selectmode="browse")
        self.tree_repos.heading("ad", text="Proje (Repo) Adı")
        self.tree_repos.heading("gorunurluk", text="Durum")
        self.tree_repos.heading("guncelleme", text="Son Güncelleme")
        self.tree_repos.heading("aciklama", text="Açıklama")

        self.tree_repos.column("ad", width=180, anchor="w")
        self.tree_repos.column("gorunurluk", width=95, anchor="center")
        self.tree_repos.column("guncelleme", width=120, anchor="center")
        self.tree_repos.column("aciklama", width=220, anchor="w")

        sb_m = ttk.Scrollbar(tree_m_frame, orient="vertical", command=self.tree_repos.yview)
        self.tree_repos.configure(yscrollcommand=sb_m.set)
        self.tree_repos.pack(side="left", fill="both", expand=True)
        sb_m.pack(side="right", fill="y")

        self.tree_repos.bind("<<TreeviewSelect>>", self._on_repo_selected_in_manager)

        # Sağ Panel: Seçili Projenin İçeriği
        right_manage_panel = ttk.Frame(manage_container, style="Panel.TFrame", padding=10, width=490)
        right_manage_panel.pack(side="right", fill="both", padx=(8, 0))
        right_manage_panel.pack_propagate(False)

        self.lbl_selected_repo_header = ttk.Label(
            right_manage_panel,
            text="Seçili Proje İçeriği: (Soldan bir proje seçin)",
            style="StepTitle.TLabel"
        )
        self.lbl_selected_repo_header.pack(anchor="w", pady=(0, 6))

        sub_nb = ttk.Notebook(right_manage_panel)
        sub_nb.pack(fill="both", expand=True)

        tab_files = ttk.Frame(sub_nb, style="Panel.TFrame", padding=8)
        tab_rels = ttk.Frame(sub_nb, style="Panel.TFrame", padding=8)
        sub_nb.add(tab_files, text=" 📁 Depo İçi Dosya & Klasörler ")
        sub_nb.add(tab_rels, text=" 🏷️ Sürümler (Releases) ")

        # --- Alt Sekme A: Depo İçi Dosya Önizleme ve Klasör/Dosya Silme ---
        f_top_row = ttk.Frame(tab_files, style="Panel.TFrame")
        f_top_row.pack(fill="x", pady=(0, 6))
        ttk.Label(
            f_top_row,
            text="Çift tıkla: Önizle",
            style="Hint.TLabel"
        ).pack(side="left")

        ttk.Button(
            f_top_row,
            text="🗑️ Seçili Öğeyi Sil",
            style="Danger.TButton",
            command=self._delete_selected_remote_item
        ).pack(side="right")

        ttk.Button(
            f_top_row,
            text="👁️ Dosyayı Önizle",
            style="Accent.TButton",
            command=self._preview_selected_remote_file
        ).pack(side="right", padx=(0, 6))

        tree_rf_frame = ttk.Frame(tab_files, style="Panel.TFrame")
        tree_rf_frame.pack(fill="both", expand=True)

        cols_rf = ("tur", "yol", "boyut")
        self.tree_remote_files = ttk.Treeview(tree_rf_frame, columns=cols_rf, show="headings", selectmode="browse")
        self.tree_remote_files.heading("tur", text="Tür")
        self.tree_remote_files.heading("yol", text="Dosya veya Klasör Yolu")
        self.tree_remote_files.heading("boyut", text="Boyut")

        self.tree_remote_files.column("tur", width=75, anchor="center")
        self.tree_remote_files.column("yol", width=290, anchor="w")
        self.tree_remote_files.column("boyut", width=75, anchor="e")

        sb_rf = ttk.Scrollbar(tree_rf_frame, orient="vertical", command=self.tree_remote_files.yview)
        self.tree_remote_files.configure(yscrollcommand=sb_rf.set)
        self.tree_remote_files.pack(side="left", fill="both", expand=True)
        sb_rf.pack(side="right", fill="y")

        self.tree_remote_files.bind("<Double-1>", self._on_remote_file_double_click)

        # --- Alt Sekme B: Sürüm (Release) Silme ---
        r_top_row = ttk.Frame(tab_rels, style="Panel.TFrame")
        r_top_row.pack(fill="x", pady=(0, 6))
        ttk.Label(r_top_row, text="Yayınlanan sürümler (ZIP/EXE dahil):", style="Hint.TLabel").pack(side="left")
        ttk.Button(
            r_top_row,
            text="🗑️ Seçili Sürümü Sil",
            style="Danger.TButton",
            command=self._delete_selected_release
        ).pack(side="right")

        tree_r_frame = ttk.Frame(tab_rels, style="Panel.TFrame")
        tree_r_frame.pack(fill="both", expand=True)

        cols_r = ("etiket", "baslik", "tarih")
        self.tree_releases = ttk.Treeview(tree_r_frame, columns=cols_r, show="headings", selectmode="browse")
        self.tree_releases.heading("etiket", text="Sürüm")
        self.tree_releases.heading("baslik", text="Sürüm Başlığı")
        self.tree_releases.heading("tarih", text="Tarih")

        self.tree_releases.column("etiket", width=85, anchor="center")
        self.tree_releases.column("baslik", width=245, anchor="w")
        self.tree_releases.column("tarih", width=95, anchor="center")

        sb_r = ttk.Scrollbar(tree_r_frame, orient="vertical", command=self.tree_releases.yview)
        self.tree_releases.configure(yscrollcommand=sb_r.set)
        self.tree_releases.pack(side="left", fill="both", expand=True)
        sb_r.pack(side="right", fill="y")

    # ==========================================================================
    # SEKME 3: GITHUB GLOBAL ARAMA VE İNDİRME ARAYÜZÜ
    # ==========================================================================
    def _build_search_tab(self):
        search_container = ttk.Frame(self.tab_search, padding=(0, 8, 0, 0))
        search_container.pack(fill="both", expand=True)

        search_top = ttk.Frame(search_container, style="Panel.TFrame", padding=12)
        search_top.pack(fill="x", pady=(0, 10))

        ttk.Label(search_top, text="GitHub Genelinde Proje / Kod Deposu Ara", style="StepTitle.TLabel").pack(anchor="w")
        ttk.Label(
            search_top,
            text="Tüm GitHub üzerindeki açık kaynak projeleri arayabilir, inceleyebilir ve tek tıkla bilgisayarınıza ZIP olarak indirebilirsiniz.",
            style="Hint.TLabel"
        ).pack(anchor="w", pady=(2, 8))

        s_row = ttk.Frame(search_top, style="Panel.TFrame")
        s_row.pack(fill="x")

        ttk.Label(s_row, text="Aranacak Kelime:", style="Panel.TLabel").pack(side="left", padx=(0, 6))
        entry_search = ttk.Entry(s_row, textvariable=self.global_search_query, width=42)
        entry_search.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry_search.bind("<Return>", lambda e: self._start_global_search())

        ttk.Label(s_row, text="Sıralama:", style="Panel.TLabel").pack(side="left", padx=(0, 4))
        combo_sort = ttk.Combobox(
            s_row,
            textvariable=self.global_search_sort,
            values=["stars", "updated", "forks"],
            state="readonly",
            width=12
        )
        combo_sort.pack(side="left", padx=(0, 8))

        self.btn_global_search = ttk.Button(
            s_row,
            text="🔍 GitHub'da Ara",
            style="Accent.TButton",
            command=self._start_global_search
        )
        self.btn_global_search.pack(side="left", padx=(0, 6))

        ttk.Button(
            s_row,
            text="📥 Seçili Projeyi ZIP İndir",
            style="Download.TButton",
            command=self._download_selected_global_repo_zip
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            s_row,
            text="🌐 Tarayıcıda Aç",
            command=self._open_selected_global_repo
        ).pack(side="right")

        results_panel = ttk.Frame(search_container, style="Panel.TFrame", padding=12)
        results_panel.pack(fill="both", expand=True)

        r_head = ttk.Frame(results_panel, style="Panel.TFrame")
        r_head.pack(fill="x", pady=(0, 6))
        ttk.Label(r_head, text="Arama Sonuçları (En İyi 50 Eşleşme)", style="StepTitle.TLabel").pack(side="left")
        self.lbl_search_count = ttk.Label(r_head, text="Henüz arama yapılmadı", style="Panel.TLabel", foreground="#a6e3a1")
        self.lbl_search_count.pack(side="right")

        tree_s_frame = ttk.Frame(results_panel, style="Panel.TFrame")
        tree_s_frame.pack(fill="both", expand=True)

        cols_s = ("tam_ad", "yildiz", "dil", "guncelleme", "aciklama")
        self.tree_global = ttk.Treeview(tree_s_frame, columns=cols_s, show="headings", selectmode="browse")
        self.tree_global.heading("tam_ad", text="Geliştirici / Proje Adı")
        self.tree_global.heading("yildiz", text="⭐ Yıldız")
        self.tree_global.heading("dil", text="Dil")
        self.tree_global.heading("guncelleme", text="Son Güncelleme")
        self.tree_global.heading("aciklama", text="Proje Açıklaması")

        self.tree_global.column("tam_ad", width=240, anchor="w")
        self.tree_global.column("yildiz", width=85, anchor="center")
        self.tree_global.column("dil", width=110, anchor="center")
        self.tree_global.column("guncelleme", width=115, anchor="center")
        self.tree_global.column("aciklama", width=480, anchor="w")

        sb_s = ttk.Scrollbar(tree_s_frame, orient="vertical", command=self.tree_global.yview)
        self.tree_global.configure(yscrollcommand=sb_s.set)
        self.tree_global.pack(side="left", fill="both", expand=True)
        sb_s.pack(side="right", fill="y")

        self.tree_global.bind("<Double-1>", lambda e: self._open_selected_global_repo())

    # ==========================================================================
    # YARDIMCI ARAYÜZ FONKSİYONLARI
    # ==========================================================================
    def _log(self, text):
        self.txt_log.config(state="normal")
        self.txt_log.insert("end", f"> {text}\n")
        self.txt_log.see("end")
        self.txt_log.config(state="disabled")

    def _toggle_token_visibility(self):
        current = self.entry_token.cget("show")
        self.entry_token.config(show="" if current == "*" else "*")

    def _open_published_url(self):
        if self.last_published_url:
            webbrowser.open(self.last_published_url)

    def _select_extra_asset(self):
        file_path = filedialog.askopenfilename(
            title="Sürüm İçine Eklenecek Hazır Kurulum/EXE/ZIP Dosyasını Seçin",
            filetypes=[("Uygulama ve Arşiv Dosyaları", "*.exe *.zip *.rar *.msi *.apk *.dmg"), ("Tüm Dosyalar", "*.*")]
        )
        if file_path:
            self.extra_asset_path.set(file_path)
            self._log(f"Ek sürüm dosyası seçildi: {os.path.basename(file_path)}")

    def _bump_version(self, mode):
        raw = self.release_tag.get().strip().lstrip("vV")
        parts = raw.split(".")
        try:
            nums = [int(p) for p in parts]
            while len(nums) < 3:
                nums.append(0)
            if mode == "patch":
                nums[2] += 1
            elif mode == "minor":
                nums[1] += 1
                nums[2] = 0
            new_tag = f"v{nums[0]}.{nums[1]}.{nums[2]}"
            self.release_tag.set(new_tag)
            self.release_title.set(f"Sürüm {new_tag}")
        except ValueError:
            self.release_tag.set("v1.0.1")
            self.release_title.set("Sürüm v1.0.1")

    @staticmethod
    def _slugify_repo_name(name):
        tr_map = str.maketrans("çğıöşüÇĞİÖŞÜ ", "cgiosucgiosu-")
        cleaned = name.translate(tr_map).lower()
        return "".join(c for c in cleaned if c.isalnum() or c in ("-", "_", "."))

    # ==========================================================================
    # YAPILANDIRMA (WINDOWS KULLANICI DİZİNİ) VE GITHUB BAĞLANTI İŞLEMLERİ
    # ==========================================================================
    def _ensure_user_config_dir(self):
        os.makedirs(USER_CONFIG_DIR, exist_ok=True)
        # Eğer proje klasöründe eski config dosyası varsa kullanıcı dizinine taşı ve yerel kopyayı sil
        if os.path.exists(LEGACY_LOCAL_CONFIG) and LEGACY_LOCAL_CONFIG != os.path.abspath(CONFIG_FILE):
            try:
                if not os.path.exists(CONFIG_FILE):
                    with open(LEGACY_LOCAL_CONFIG, "r", encoding="utf-8") as src:
                        legacy_data = json.load(src)
                    with open(CONFIG_FILE, "w", encoding="utf-8") as dst:
                        json.dump(legacy_data, dst, indent=2)
                os.remove(LEGACY_LOCAL_CONFIG)
                self._log("Güvenlik: Proje klasöründeki eski token dosyası Windows kullanıcı dizinine taşındı.")
            except Exception as e:
                self._log(f"Eski ayar dosyası taşınırken uyarı: {e}")

    def _load_config(self):
        self._ensure_user_config_dir()
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.github_token.set(data.get("token", ""))
                    if self.github_token.get():
                        self._verify_and_save_token(silent=True)
            except Exception:
                pass

    def _save_config(self):
        try:
            self._ensure_user_config_dir()
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({"token": self.github_token.get().strip()}, f, indent=2)
        except Exception as e:
            self._log(f"Ayarlar kaydedilemedi: {e}")

    def _clear_saved_token(self):
        if not messagebox.askyesno(
            "Token'ı Temizle",
            f"Bilgisayarınızda kayıtlı GitHub Token bilgisini ({CONFIG_FILE}) silmek istediğinize emin misiniz?"
        ):
            return
        self.github_token.set("")
        self.github_username.set("")
        self.lbl_user_status.config(text="● Bağlı Değil", foreground="#f38ba8")
        if os.path.exists(CONFIG_FILE):
            try:
                os.remove(CONFIG_FILE)
            except Exception as e:
                self._log(f"Dosya silinemedi: {e}")
        self._log("Kayıtlı GitHub Token bilgisayarınızdan temizlendi.")

    def _get_headers(self):
        token = self.github_token.get().strip()
        headers = {"Accept": "application/vnd.github.v3+json"}
        if token:
            headers["Authorization"] = f"token {token}"
        return headers

    def _verify_and_save_token(self, silent=False):
        token = self.github_token.get().strip()
        if not token:
            if not silent:
                messagebox.showwarning("Eksik Bilgi", "Lütfen GitHub Personal Access Token anahtarınızı girin.")
            return

        def worker():
            try:
                self.after(0, lambda: self._log("GitHub hesabına bağlanılıyor..."))
                resp = requests.get("https://api.github.com/user", headers=self._get_headers(), timeout=10)
                if resp.status_code == 200:
                    user_data = resp.json()
                    username = user_data.get("login", "")
                    self.github_username.set(username)
                    self._save_config()

                    repos_resp = requests.get(
                        "https://api.github.com/user/repos?per_page=100&sort=updated&affiliation=owner",
                        headers=self._get_headers(),
                        timeout=12
                    )
                    repos_json = repos_resp.json() if repos_resp.status_code == 200 else []
                    self.after(0, lambda: self._on_auth_success(username, repos_json))
                else:
                    self.after(0, lambda: self._on_auth_fail(f"Geçersiz Token (Hata Kodu: {resp.status_code})", silent))
            except Exception as e:
                self.after(0, lambda: self._on_auth_fail(str(e), silent))

        threading.Thread(target=worker, daemon=True).start()

    def _on_auth_success(self, username, repos_json):
        self.lbl_user_status.config(text=f"● Bağlandı: @{username}", foreground="#a6e3a1")
        self._populate_repos_ui(repos_json)
        self._log(f"GitHub bağlantısı başarılı (@{username}). {len(repos_json)} projeniz listelendi.")

    def _populate_repos_ui(self, repos_json):
        self.repos_full_data = {r["name"]: r for r in repos_json}
        repo_names = [r["name"] for r in repos_json]
        self.repos_list = repo_names
        self.combo_repo["values"] = repo_names
        if repo_names and not self.repo_name.get():
            self.repo_name.set(repo_names[0])

        for item in self.tree_repos.get_children():
            self.tree_repos.delete(item)
        for item in self.tree_releases.get_children():
            self.tree_releases.delete(item)
        for item in self.tree_remote_files.get_children():
            self.tree_remote_files.delete(item)

        for r in repos_json:
            name = r["name"]
            vis = "🔒 Gizli" if r.get("private") else "🌍 Herkese Açık"
            updated = (r.get("updated_at") or "")[:10]
            desc = r.get("description") or "-"
            self.tree_repos.insert("", "end", iid=name, values=(name, vis, updated, desc))

        self.lbl_repo_total.config(text=f"{len(repos_json)} proje listelendi")

    def _on_auth_fail(self, err, silent):
        self.lbl_user_status.config(text="● Bağlantı Hatası", foreground="#f38ba8")
        self._log(f"GitHub bağlantı hatası: {err}")
        if not silent:
            messagebox.showerror("Bağlantı Hatası", f"GitHub hesabına bağlanılamadı:\n{err}")

    def _toggle_repo_mode(self):
        if self.create_new_repo.get():
            self.chk_private.config(state="normal")
            if self.selected_folder.get():
                suggested = self._slugify_repo_name(os.path.basename(self.selected_folder.get()))
                self.repo_name.set(suggested)
            else:
                self.combo_repo.set("")
        else:
            self.chk_private.config(state="disabled")
            if self.repos_list:
                self.combo_repo.set(self.repos_list[0])

    # ==========================================================================
    # ORTAK ZIP İNDİRME MOTORU (HEM KENDİ REPOLARIN HEM GLOBAL REPOLAR İÇİN)
    # ==========================================================================
    def _download_repo_as_zip(self, owner, repo, branch="main"):
        save_path = filedialog.asksaveasfilename(
            title=f"'{repo}' Projesini ZIP Olarak Kaydet",
            initialfile=f"{repo}-{branch}.zip",
            defaultextension=".zip",
            filetypes=[("ZIP Arşiv Dosyası", "*.zip")]
        )
        if not save_path:
            return

        def worker():
            try:
                self.after(0, lambda: self.progress.configure(value=20))
                self.after(0, lambda: self._log(f"ZIP arşivi GitHub'dan indiriliyor: {owner}/{repo} ({branch})..."))
                zip_url = f"https://api.github.com/repos/{owner}/{repo}/zipball/{branch}"
                resp = requests.get(zip_url, headers=self._get_headers(), stream=True, timeout=60)
                if resp.status_code != 200:
                    raise Exception(f"ZIP indirilemedi (Hata {resp.status_code}): {resp.text}")

                with open(save_path, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)

                self.after(0, lambda: self.progress.configure(value=100))
                self.after(0, lambda: self._log(f"İNDİRME TAMAMLANDI: {save_path}"))
                self.after(0, lambda: messagebox.showinfo("İndirme Başarılı", f"Proje ZIP arşivi olarak kaydedildi:\n{save_path}"))
            except Exception as e:
                self.after(0, lambda: self.progress.configure(value=0))
                self.after(0, lambda: self._log(f"ZIP indirme hatası: {e}"))
                self.after(0, lambda: messagebox.showerror("İndirme Hatası", str(e)))

        threading.Thread(target=worker, daemon=True).start()

    # ==========================================================================
    # SEKME 2 İŞLEMLERİ: LİSTELEME, DOSYA ÖNİZLEME, ZIP İNDİRME VE SİLME
    # ==========================================================================
    def _refresh_repositories_list(self):
        if not self.github_token.get().strip():
            messagebox.showwarning("Uyarı", "Önce üst kısımdan GitHub Token ile bağlanın.")
            return
        self._verify_and_save_token(silent=False)

    def _open_selected_repo_in_browser(self):
        selected = self.tree_repos.focus()
        if not selected or selected not in self.repos_full_data:
            messagebox.showinfo("Bilgi", "Lütfen listeden açmak istediğiniz projeyi seçin.")
            return
        url = self.repos_full_data[selected].get("html_url")
        if url:
            webbrowser.open(url)

    def _download_selected_own_repo_zip(self):
        selected = self.tree_repos.focus()
        username = self.github_username.get().strip()
        if not selected or selected not in self.repos_full_data:
            messagebox.showinfo("Bilgi", "Lütfen listeden ZIP olarak indirmek istediğiniz projeyi seçin.")
            return
        branch = self.repos_full_data[selected].get("default_branch") or "main"
        self._download_repo_as_zip(username, selected, branch)

    def _on_repo_selected_in_manager(self, event):
        selected = self.tree_repos.focus()
        username = self.github_username.get().strip()
        if not selected or not username:
            return

        repo_meta = self.repos_full_data.get(selected, {})
        branch = repo_meta.get("default_branch") or "main"
        self.selected_repo_branch = branch
        self.lbl_selected_repo_header.config(text=f"Seçili Proje: {selected} (Dal: {branch})")

        def worker():
            try:
                rel_url = f"https://api.github.com/repos/{username}/{selected}/releases"
                rel_resp = requests.get(rel_url, headers=self._get_headers(), timeout=10)
                releases = rel_resp.json() if rel_resp.status_code == 200 else []
                self.after(0, lambda: self._populate_releases_table(releases))

                tree_url = f"https://api.github.com/repos/{username}/{selected}/git/trees/{branch}?recursive=1"
                tree_resp = requests.get(tree_url, headers=self._get_headers(), timeout=12)
                tree_items = tree_resp.json().get("tree", []) if tree_resp.status_code == 200 else []
                self.after(0, lambda: self._populate_remote_files_table(tree_items))
            except Exception as e:
                self.after(0, lambda: self._log(f"Depo içeriği okunamadı: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def _populate_remote_files_table(self, tree_items):
        for item in self.tree_remote_files.get_children():
            self.tree_remote_files.delete(item)
        self.remote_repo_tree_items.clear()

        sorted_items = sorted(tree_items, key=lambda x: (0 if x.get("type") == "tree" else 1, x.get("path", "")))

        for entry in sorted_items:
            etype = entry.get("type")
            epath = entry.get("path", "")
            esize = entry.get("size", 0)
            if etype not in ("tree", "blob") or not epath:
                continue

            iid = f"{etype}:{epath}"
            self.remote_repo_tree_items[iid] = {
                "type": etype,
                "path": epath,
                "sha": entry.get("sha", ""),
                "size": esize
            }

            if etype == "tree":
                tur_str = "📁 Klasör"
                yol_str = f"{epath}/"
                boyut_str = "Alt Klasör"
            else:
                tur_str = "📄 Dosya"
                yol_str = epath
                boyut_str = self._format_size(esize)

            self.tree_remote_files.insert("", "end", iid=iid, values=(tur_str, yol_str, boyut_str))

    # --------------------------------------------------------------------------
    # UYGULAMA İÇİ DOSYA ÖNİZLEME MOTORU
    # --------------------------------------------------------------------------
    def _on_remote_file_double_click(self, event):
        self._preview_selected_remote_file()

    def _preview_selected_remote_file(self):
        selected_repo = self.tree_repos.focus()
        selected_iid = self.tree_remote_files.focus()
        username = self.github_username.get().strip()

        if not selected_repo or not selected_iid or selected_iid not in self.remote_repo_tree_items:
            messagebox.showinfo("Seçim Gerekli", "Lütfen önizlemek istediğiniz bir dosyayı listeden seçin.")
            return

        item_info = self.remote_repo_tree_items[selected_iid]
        if item_info["type"] != "blob":
            messagebox.showinfo(
                "Klasör Seçildi",
                f"'{item_info['path']}/' bir alt klasördür.\nİçeriğini görmek için listede bu klasörün altındaki dosyalara çift tıklayın."
            )
            return

        file_path = item_info["path"]
        blob_sha = item_info["sha"]
        file_size = item_info.get("size", 0)
        ext = os.path.splitext(file_path)[1].lower()

        if file_size > 2 * 1024 * 1024:
            messagebox.showwarning(
                "Dosya Boyutu Büyük",
                f"'{file_path}' dosyası ({self._format_size(file_size)}) uygulama içi metin önizlemesi için çok büyük."
            )
            return

        def worker():
            try:
                self.after(0, lambda: self._log(f"Dosya içeriği GitHub'dan getiriliyor: {file_path}..."))
                blob_url = f"https://api.github.com/repos/{username}/{selected_repo}/git/blobs/{blob_sha}"
                resp = requests.get(blob_url, headers=self._get_headers(), timeout=15)
                if resp.status_code != 200:
                    raise Exception(f"Dosya içeriği okunamadı ({resp.status_code}): {resp.json().get('message', resp.text)}")

                data = resp.json()
                raw_bytes = base64.b64decode(data.get("content", ""))

                is_binary = ext in BINARY_EXTENSIONS or b"\x00" in raw_bytes[:2048]
                if is_binary:
                    text_content = None
                else:
                    try:
                        text_content = raw_bytes.decode("utf-8")
                    except UnicodeDecodeError:
                        text_content = raw_bytes.decode("latin-1", errors="replace")

                self.after(0, lambda: self._open_file_preview_window(selected_repo, file_path, raw_bytes, text_content))
                self.after(0, lambda: self._log(f"Önizleme açıldı: {file_path}"))
            except Exception as e:
                self.after(0, lambda: self._log(f"Önizleme hatası: {e}"))
                self.after(0, lambda: messagebox.showerror("Önizleme Hatası", str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _open_file_preview_window(self, repo_name, file_path, raw_bytes, text_content):
        win = tk.Toplevel(self)
        win.title(f"Dosya Önizleme: {file_path} — {repo_name} | www.rmasoft.com")
        win.geometry("940x680")
        win.minsize(720, 500)
        win.configure(bg="#181825")

        header = ttk.Frame(win, style="Panel.TFrame", padding=(14, 10))
        header.pack(fill="x", padx=12, pady=(12, 6))

        info_col = ttk.Frame(header, style="Panel.TFrame")
        info_col.pack(side="left", fill="x", expand=True)

        ttk.Label(
            info_col,
            text=f"📄 {repo_name} / {file_path}",
            style="StepTitle.TLabel"
        ).pack(anchor="w")

        line_count = len(text_content.splitlines()) if text_content is not None else 0
        sub_info = (
            f"Boyut: {self._format_size(len(raw_bytes))}  |  Toplam Satır: {line_count}  |  Dal: {self.selected_repo_branch}"
            if text_content is not None
            else f"Boyut: {self._format_size(len(raw_bytes))}  |  İkili (Binary / Medya) Dosya"
        )
        ttk.Label(info_col, text=sub_info, style="Hint.TLabel").pack(anchor="w", pady=(2, 0))

        btn_col = ttk.Frame(header, style="Panel.TFrame")
        btn_col.pack(side="right")

        def save_single_file():
            save_to = filedialog.asksaveasfilename(
                parent=win,
                title="Dosyayı Bilgisayara Kaydet",
                initialfile=os.path.basename(file_path)
            )
            if save_to:
                with open(save_to, "wb") as f:
                    f.write(raw_bytes)
                messagebox.showinfo("Kaydedildi", f"Dosya bilgisayara kaydedildi:\n{save_to}", parent=win)

        if text_content is not None:
            def copy_to_clipboard():
                win.clipboard_clear()
                win.clipboard_append(text_content)
                win.update()
                messagebox.showinfo("Kopyalandı", "Dosyanın tüm içeriği panoya kopyalandı.", parent=win)

            ttk.Button(btn_col, text="📋 İçeriği Kopyala", style="Accent.TButton", command=copy_to_clipboard).pack(side="left", padx=(0, 6))

        ttk.Button(btn_col, text="💾 Bilgisayara Kaydet", style="Download.TButton", command=save_single_file).pack(side="left", padx=(0, 6))
        ttk.Button(btn_col, text="Kapat", command=win.destroy).pack(side="left")

        body_frame = ttk.Frame(win, style="Panel.TFrame", padding=8)
        body_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        if text_content is None:
            msg_box = ttk.Frame(body_frame, style="Panel.TFrame")
            msg_box.pack(expand=True)
            ttk.Label(
                msg_box,
                text="Bu dosya metin tabanlı bir kaynak kodu değil (Resim, EXE, ZIP veya veritabanı dosyası).",
                style="StepTitle.TLabel"
            ).pack(pady=(0, 8))
            ttk.Label(
                msg_box,
                text="Sağ üstteki '💾 Bilgisayara Kaydet' butonunu kullanarak dosyayı bilgisayarınıza indirebilirsiniz.",
                style="Panel.TLabel"
            ).pack()
            return

        line_nums = tk.Text(
            body_frame,
            width=6,
            bg="#11111b",
            fg="#6c7086",
            font=("Consolas", 10),
            relief="flat",
            padx=6,
            pady=8,
            state="disabled",
            takefocus=0
        )
        line_nums.pack(side="left", fill="y")

        code_text = tk.Text(
            body_frame,
            bg="#181825",
            fg="#cdd6f4",
            insertbackground="white",
            selectbackground="#45475a",
            font=("Consolas", 10),
            relief="flat",
            wrap="none",
            padx=10,
            pady=8
        )

        y_scroll = ttk.Scrollbar(body_frame, orient="vertical")
        x_scroll = ttk.Scrollbar(win, orient="horizontal", command=code_text.xview)

        def on_y_scroll(*args):
            code_text.yview(*args)
            line_nums.yview(*args)

        def on_text_y_set(*args):
            y_scroll.set(*args)
            line_nums.yview_moveto(args[0])

        y_scroll.config(command=on_y_scroll)
        code_text.config(yscrollcommand=on_text_y_set, xscrollcommand=x_scroll.set)

        y_scroll.pack(side="right", fill="y")
        code_text.pack(side="left", fill="both", expand=True)
        x_scroll.pack(fill="x", padx=12, pady=(0, 10))

        lines = text_content.splitlines()
        total_lines = max(1, len(lines))
        nums_str = "\n".join(str(i) for i in range(1, total_lines + 1))

        line_nums.config(state="normal")
        line_nums.insert("1.0", nums_str)
        line_nums.config(state="disabled")

        code_text.insert("1.0", text_content)
        code_text.config(state="disabled")

    def _delete_selected_remote_item(self):
        selected_repo = self.tree_repos.focus()
        selected_iid = self.tree_remote_files.focus()
        username = self.github_username.get().strip()

        if not selected_repo or not selected_iid or selected_iid not in self.remote_repo_tree_items:
            messagebox.showinfo("Seçim Gerekli", "Lütfen silmek istediğiniz dosya veya klasörü tablodan seçin.")
            return

        item_info = self.remote_repo_tree_items[selected_iid]
        target_type = item_info["type"]
        target_path = item_info["path"]
        branch = self.selected_repo_branch

        if target_type == "tree":
            msg = (
                f"'{selected_repo}' projesindeki '{target_path}/' klasörünü ve İÇİNDEKİ TÜM DOSYALARI "
                f"GitHub'dan kalıcı olarak silmek istediğinize emin misiniz?"
            )
        else:
            msg = f"'{selected_repo}' projesindeki '{target_path}' dosyasını GitHub'dan silmek istediğinize emin misiniz?"

        if not messagebox.askyesno("Dosya / Klasör Silme Onayı", msg, icon="warning"):
            return

        def worker():
            try:
                headers = self._get_headers()
                self.after(0, lambda: self._log(f"GitHub üzerinden siliniyor: {target_path}..."))

                ref_url = f"https://api.github.com/repos/{username}/{selected_repo}/git/ref/heads/{branch}"
                r_ref = requests.get(ref_url, headers=headers, timeout=10)
                if r_ref.status_code != 200:
                    raise Exception(f"Depo dalı okunamadı: {r_ref.text}")
                parent_commit_sha = r_ref.json()["object"]["sha"]

                commit_resp = requests.get(
                    f"https://api.github.com/repos/{username}/{selected_repo}/git/commits/{parent_commit_sha}",
                    headers=headers,
                    timeout=10
                )
                base_tree_sha = commit_resp.json()["tree"]["sha"]

                files_to_remove = []
                if target_type == "blob":
                    files_to_remove.append(target_path)
                else:
                    prefix = f"{target_path}/"
                    for info in self.remote_repo_tree_items.values():
                        if info["type"] == "blob" and info["path"].startswith(prefix):
                            files_to_remove.append(info["path"])

                if not files_to_remove:
                    raise Exception("Seçilen klasör altında silinecek dosya bulunamadı.")

                delete_tree_entries = [
                    {"path": p, "mode": "100644", "type": "blob", "sha": None}
                    for p in files_to_remove
                ]

                tree_resp = requests.post(
                    f"https://api.github.com/repos/{username}/{selected_repo}/git/trees",
                    headers=headers,
                    json={"base_tree": base_tree_sha, "tree": delete_tree_entries},
                    timeout=25
                )
                if tree_resp.status_code != 201:
                    raise Exception(f"Ağaç güncellenemedi: {tree_resp.json().get('message', tree_resp.text)}")

                new_tree_sha = tree_resp.json()["sha"]
                new_commit_resp = requests.post(
                    f"https://api.github.com/repos/{username}/{selected_repo}/git/commits",
                    headers=headers,
                    json={
                        "message": f"Silindi: {target_path} (RMA GitHub Yöneticisi)",
                        "tree": new_tree_sha,
                        "parents": [parent_commit_sha]
                    },
                    timeout=20
                )
                if new_commit_resp.status_code != 201:
                    raise Exception(f"Commit oluşturulamadı: {new_commit_resp.text}")

                new_commit_sha = new_commit_resp.json()["sha"]
                patch_resp = requests.patch(
                    ref_url,
                    headers=headers,
                    json={"sha": new_commit_sha, "force": True},
                    timeout=15
                )
                if patch_resp.status_code != 200:
                    raise Exception(f"Dal güncellenemedi: {patch_resp.text}")

                self.after(0, lambda: self._log(f"BAŞARILI: '{target_path}' ({len(files_to_remove)} dosya) depodan silindi."))
                self.after(0, lambda: self._on_repo_selected_in_manager(None))
            except Exception as e:
                self.after(0, lambda: self._log(f"Silme hatası: {e}"))
                self.after(0, lambda: messagebox.showerror("Silme Hatası", str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _populate_releases_table(self, releases):
        for item in self.tree_releases.get_children():
            self.tree_releases.delete(item)
        self.current_releases_data.clear()

        for rel in releases:
            rel_id = str(rel["id"])
            self.current_releases_data[rel_id] = rel
            tag = rel.get("tag_name", "-")
            name = rel.get("name") or tag
            pub_date = (rel.get("published_at") or rel.get("created_at") or "")[:10]
            self.tree_releases.insert("", "end", iid=rel_id, values=(tag, name, pub_date))

    def _delete_selected_release(self):
        selected_repo = self.tree_repos.focus()
        selected_rel_id = self.tree_releases.focus()
        username = self.github_username.get().strip()

        if not selected_repo or not selected_rel_id:
            messagebox.showinfo("Seçim Gerekli", "Lütfen önce soldan bir proje, ardından sağdan silmek istediğiniz sürümü seçin.")
            return

        rel_info = self.current_releases_data.get(selected_rel_id, {})
        tag_name = rel_info.get("tag_name", selected_rel_id)

        confirm = messagebox.askyesno(
            "Sürüm Silme Onayı",
            f"'{selected_repo}' projesindeki '{tag_name}' sürümünü ve içindeki ZIP/EXE dosyalarını silmek istediğinize emin misiniz?"
        )
        if not confirm:
            return

        def worker():
            try:
                self.after(0, lambda: self._log(f"Sürüm siliniyor: {selected_repo} -> {tag_name}..."))
                del_url = f"https://api.github.com/repos/{username}/{selected_repo}/releases/{selected_rel_id}"
                resp = requests.delete(del_url, headers=self._get_headers(), timeout=15)
                if resp.status_code == 204:
                    requests.delete(
                        f"https://api.github.com/repos/{username}/{selected_repo}/git/refs/tags/{tag_name}",
                        headers=self._get_headers(),
                        timeout=10
                    )
                    self.after(0, lambda: self._log(f"'{tag_name}' sürümü başarıyla silindi."))
                    self.after(0, lambda: self._on_repo_selected_in_manager(None))
                else:
                    raise Exception(f"Silinemedi ({resp.status_code}): {resp.text}")
            except Exception as e:
                self.after(0, lambda: self._log(f"Sürüm silme hatası: {e}"))
                self.after(0, lambda: messagebox.showerror("Hata", str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _delete_selected_repo(self):
        selected_repo = self.tree_repos.focus()
        username = self.github_username.get().strip()

        if not selected_repo or not username:
            messagebox.showinfo("Seçim Gerekli", "Lütfen listeden silmek istediğiniz projeyi seçin.")
            return

        warn = messagebox.askyesno(
            "DİKKAT - Kalıcı Silme İşlemi",
            f"'{selected_repo}' adlı projeyi (içindeki tüm kodlar ve sürümlerle birlikte) GitHub'dan KALICI OLARAK silmek üzeresiniz!\n\n"
            f"Bu işlem geri alınamaz. Devam etmek istiyor musunuz?",
            icon="warning"
        )
        if not warn:
            return

        typed_name = simpledialog.askstring(
            "Son Güvenlik Onayı",
            f"Silme işlemini onaylamak için lütfen proje adını aynen yazın:\n\n{selected_repo}"
        )
        if typed_name != selected_repo:
            messagebox.showinfo("İptal Edildi", "Girilen proje adı eşleşmediği için silme işlemi iptal edildi.")
            return

        def worker():
            try:
                self.after(0, lambda: self._log(f"Proje GitHub'dan kalıcı olarak siliniyor: {selected_repo}..."))
                del_url = f"https://api.github.com/repos/{username}/{selected_repo}"
                resp = requests.delete(del_url, headers=self._get_headers(), timeout=15)

                if resp.status_code == 204:
                    self.after(0, lambda: self._log(f"BAŞARILI: '{selected_repo}' projesi GitHub'dan tamamen silindi."))
                    self.after(0, lambda: messagebox.showinfo("Silindi", f"'{selected_repo}' projesi GitHub hesabınızdan tamamen kaldırıldı."))
                    self.after(0, lambda: self._verify_and_save_token(silent=True))
                elif resp.status_code == 403:
                    raise Exception(
                        "Yetki Hatası (403): Mevcut GitHub Token anahtarınızda 'delete_repo' (Depo Silme) izni yok.\n\n"
                        "Çözüm: GitHub > Settings > Developer settings > Tokens (classic) bölümünden token'ınıza tıklayıp "
                        "en alttaki 'delete_repo' kutucuğunu işaretleyin ve Update token butonuna basın."
                    )
                else:
                    raise Exception(f"Proje silinemedi ({resp.status_code}): {resp.text}")
            except Exception as e:
                self.after(0, lambda: self._log(f"Proje silme hatası: {e}"))
                self.after(0, lambda: messagebox.showerror("Silme Hatası", str(e)))

        threading.Thread(target=worker, daemon=True).start()

    # ==========================================================================
    # SEKME 3 İŞLEMLERİ: GITHUB GLOBAL ARAMA VE ZIP İNDİRME
    # ==========================================================================
    def _start_global_search(self):
        query = self.global_search_query.get().strip()
        if not query:
            messagebox.showinfo("Arama Kelimesi Gerekli", "Lütfen GitHub'da aramak istediğiniz konuyu veya proje adını yazın.")
            return

        sort_by = self.global_search_sort.get()
        self.btn_global_search.config(state="disabled")

        def worker():
            try:
                self.after(0, lambda: self._log(f"GitHub genelinde aranıyor: '{query}'..."))
                url = "https://api.github.com/search/repositories"
                params = {"q": query, "sort": sort_by, "order": "desc", "per_page": 50}
                resp = requests.get(url, headers=self._get_headers(), params=params, timeout=15)

                if resp.status_code != 200:
                    raise Exception(f"Arama hatası ({resp.status_code}): {resp.json().get('message', resp.text)}")

                data = resp.json()
                total_found = data.get("total_count", 0)
                items = data.get("items", [])
                self.after(0, lambda: self._populate_global_search_results(items, total_found))
            except Exception as e:
                self.after(0, lambda: self._log(f"Global arama hatası: {e}"))
                self.after(0, lambda: messagebox.showerror("Arama Hatası", str(e)))
            finally:
                self.after(0, lambda: self.btn_global_search.config(state="normal"))

        threading.Thread(target=worker, daemon=True).start()

    def _populate_global_search_results(self, items, total_found):
        for item in self.tree_global.get_children():
            self.tree_global.delete(item)
        self.global_search_results.clear()

        for repo in items:
            full_name = repo.get("full_name", "")
            self.global_search_results[full_name] = repo
            stars = f"{repo.get('stargazers_count', 0):,}"
            lang = repo.get("language") or "-"
            updated = (repo.get("updated_at") or "")[:10]
            desc = repo.get("description") or "-"
            self.tree_global.insert("", "end", iid=full_name, values=(full_name, stars, lang, updated, desc))

        self.lbl_search_count.config(text=f"Toplam {total_found:,} sonuçtan ilk {len(items)} proje gösteriliyor")
        self._log(f"Global arama tamamlandı: {len(items)} proje listelendi.")

    def _open_selected_global_repo(self):
        selected = self.tree_global.focus()
        if not selected or selected not in self.global_search_results:
            messagebox.showinfo("Bilgi", "Lütfen açmak istediğiniz projeyi listeden seçin.")
            return
        url = self.global_search_results[selected].get("html_url")
        if url:
            webbrowser.open(url)

    def _download_selected_global_repo_zip(self):
        selected = self.tree_global.focus()
        if not selected or selected not in self.global_search_results:
            messagebox.showinfo("Bilgi", "Lütfen ZIP olarak indirmek istediğiniz projeyi listeden seçin.")
            return
        repo_info = self.global_search_results[selected]
        owner = repo_info["owner"]["login"]
        repo_name = repo_info["name"]
        branch = repo_info.get("default_branch") or "main"
        self._download_repo_as_zip(owner, repo_name, branch)

    # ==========================================================================
    # KLASÖR VE TÜM ALT KLASÖRLERİ TARAMA
    # ==========================================================================
    def _select_folder(self):
        folder = filedialog.askdirectory(title="GitHub'a Yüklenecek Ana Proje Klasörünü Seçin")
        if folder:
            self.selected_folder.set(folder)
            if self.create_new_repo.get() or not self.repo_name.get():
                self.repo_name.set(self._slugify_repo_name(os.path.basename(folder)))
            self._scan_folder()

    def _scan_folder(self):
        base_dir = self.selected_folder.get()
        if not base_dir or not os.path.isdir(base_dir):
            return

        self.file_items.clear()
        found_folders = set()

        for root, dirs, files in os.walk(base_dir):
            dirs[:] = [d for d in dirs if d not in DEFAULT_IGNORE_DIRS]
            for d in dirs:
                rel_dir = os.path.relpath(os.path.join(root, d), base_dir).replace("\\", "/")
                found_folders.add(rel_dir)

            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in DEFAULT_IGNORE_EXTS or file == CONFIG_FILENAME:
                    continue

                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, base_dir).replace("\\", "/")
                size_bytes = os.path.getsize(abs_path)

                self.file_items[rel_path] = {
                    "abs_path": abs_path,
                    "checked": True,
                    "size": size_bytes
                }

        self.subfolder_count = len(found_folders)
        self._refresh_tree()
        self._log(
            f"Klasör tarandı: {self.subfolder_count} alt klasör içinde toplam {len(self.file_items)} dosya bulundu."
        )

    def _refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        selected_count = 0
        total_size = 0
        for rel_path, info in sorted(self.file_items.items()):
            mark = "✔ Seçili" if info["checked"] else "— Hariç"
            if info["checked"]:
                selected_count += 1
                total_size += info["size"]

            folder_part = os.path.dirname(rel_path)
            display_folder = f"📁 {folder_part}" if folder_part else "(Ana Klasör)"
            file_part = os.path.basename(rel_path)
            size_str = self._format_size(info["size"])

            self.tree.insert("", "end", iid=rel_path, values=(mark, display_folder, file_part, size_str))

        self.lbl_file_count.config(
            text=f"{self.subfolder_count} alt klasör | {selected_count}/{len(self.file_items)} dosya ({self._format_size(total_size)})"
        )

    def _on_tree_double_click(self, event):
        selected = self.tree.focus()
        if selected and selected in self.file_items:
            self.file_items[selected]["checked"] = not self.file_items[selected]["checked"]
            self._refresh_tree()

    def _toggle_all_files(self, state: bool):
        for rel_path in self.file_items:
            self.file_items[rel_path]["checked"] = state
        self._refresh_tree()

    @staticmethod
    def _format_size(size):
        for unit in ["B", "KB", "MB"]:
            if size < 1024:
                return f"{size:.1f} {unit}" if unit != "B" else f"{size} B"
            size /= 1024
        return f"{size:.1f} GB"

    # ==========================================================================
    # GITHUB GIT TREES API İLE TÜM KLASÖR YAPISINI TEK SEFERDE YÜKLEME MOTORU
    # ==========================================================================
    def _start_publish_thread(self):
        token = self.github_token.get().strip()
        username = self.github_username.get().strip()
        repo = self._slugify_repo_name(self.repo_name.get().strip())
        self.repo_name.set(repo)
        selected_files = [k for k, v in self.file_items.items() if v["checked"]]

        if not token or not username:
            messagebox.showwarning("Eksik Adım", "Lütfen üst kısımdan geçerli bir GitHub Token girip bağlanın.")
            return
        if not repo:
            messagebox.showwarning("Eksik Adım", "Lütfen Adım 3'te bir Depo (Repository) adı seçin veya yazın.")
            return
        if not selected_files:
            messagebox.showwarning("Eksik Adım", "Lütfen Adım 2'de yüklenecek en az 1 dosya işaretleyin.")
            return

        self.btn_publish.config(state="disabled")
        self.progress["value"] = 0
        threading.Thread(target=self._publish_process, args=(username, repo, selected_files), daemon=True).start()

    def _create_blob(self, username, repo, content_bytes):
        url = f"https://api.github.com/repos/{username}/{repo}/git/blobs"
        payload = {
            "content": base64.b64encode(content_bytes).decode("utf-8"),
            "encoding": "base64"
        }
        resp = requests.post(url, headers=self._get_headers(), json=payload, timeout=30)
        if resp.status_code != 201:
            raise Exception(f"Dosya verisi (Blob) oluşturulamadı: {resp.json().get('message', resp.text)}")
        return resp.json()["sha"]

    def _ensure_repo_initialized(self, username, repo):
        headers = self._get_headers()
        repo_url = f"https://api.github.com/repos/{username}/{repo}"
        r_info = requests.get(repo_url, headers=headers, timeout=10)

        if r_info.status_code != 200:
            raise Exception(f"Depoya erişilemedi ({r_info.status_code}): {r_info.json().get('message', r_info.text)}")

        default_branch = r_info.json().get("default_branch") or "main"
        ref_url = f"https://api.github.com/repos/{username}/{repo}/git/ref/heads/{default_branch}"
        r_ref = requests.get(ref_url, headers=headers, timeout=10)

        if r_ref.status_code in (404, 409):
            self.after(0, lambda: self._log("Boş depo ilk yükleme için hazırlanıyor..."))
            init_url = f"https://api.github.com/repos/{username}/{repo}/contents/.gitkeep"
            init_payload = {
                "message": "Depo başlatıldı",
                "content": base64.b64encode(b"").decode("utf-8")
            }
            requests.put(init_url, headers=headers, json=init_payload, timeout=15)
            r_info = requests.get(repo_url, headers=headers, timeout=10)
            default_branch = r_info.json().get("default_branch") or "main"
            ref_url = f"https://api.github.com/repos/{username}/{repo}/git/ref/heads/{default_branch}"
            r_ref = requests.get(ref_url, headers=headers, timeout=10)

        if r_ref.status_code != 200:
            raise Exception(f"Depo dalı (branch) okunamadı: {r_ref.text}")

        latest_commit_sha = r_ref.json()["object"]["sha"]
        commit_resp = requests.get(
            f"https://api.github.com/repos/{username}/{repo}/git/commits/{latest_commit_sha}",
            headers=headers,
            timeout=10
        )
        base_tree_sha = commit_resp.json()["tree"]["sha"]
        return default_branch, latest_commit_sha, base_tree_sha

    def _upload_release_asset(self, upload_url_template, file_path):
        asset_name = os.path.basename(file_path)
        clean_upload_url = upload_url_template.split("{")[0]
        headers = {
            "Authorization": f"token {self.github_token.get().strip()}",
            "Content-Type": "application/octet-stream"
        }
        with open(file_path, "rb") as f:
            resp = requests.post(
                f"{clean_upload_url}?name={asset_name}",
                headers=headers,
                data=f.read(),
                timeout=60
            )
        if resp.status_code not in (200, 201):
            raise Exception(f"Sürüm dosyası ({asset_name}) yüklenemedi: {resp.text}")

    def _publish_process(self, username, repo, selected_files):
        headers = self._get_headers()
        temp_zip_path = None

        try:
            # 1. Yeni Depo Oluşturma (Seçildiyse)
            if self.create_new_repo.get():
                self.after(0, lambda: self._log(f"Yeni depo oluşturuluyor: {repo}..."))
                desc = self.repo_desc.get().strip() or f"{repo} - RMA Soft Projesi (www.rmasoft.com)"
                payload = {
                    "name": repo,
                    "description": desc,
                    "private": self.is_private.get(),
                    "auto_init": True
                }
                r_create = requests.post("https://api.github.com/user/repos", headers=headers, json=payload, timeout=15)
                if r_create.status_code not in (201, 422):
                    raise Exception(f"Depo oluşturulamadı: {r_create.json().get('message', r_create.text)}")

            # 2. Hedef Deponun Mevcut Commit ve Ağaç (Tree) Bilgisini Al
            default_branch, parent_commit_sha, base_tree_sha = self._ensure_repo_initialized(username, repo)

            # 3. Tüm Dosyaları (Alt Klasör Yollarıyla Birlikte) Blob Olarak Hazırla
            total = len(selected_files)
            tag = self.release_tag.get().strip() or "v1.0.0"
            tree_entries = []

            for idx, rel_path in enumerate(selected_files, start=1):
                abs_path = self.file_items[rel_path]["abs_path"]
                self.after(0, lambda p=rel_path, i=idx, t=total: self._log(f"Hazırlanıyor ({i}/{t}): {p}"))

                with open(abs_path, "rb") as f:
                    raw_bytes = f.read()

                blob_sha = self._create_blob(username, repo, raw_bytes)
                tree_entries.append({
                    "path": rel_path,
                    "mode": "100644",
                    "type": "blob",
                    "sha": blob_sha
                })

                prog = (idx / total) * 65
                self.after(0, lambda v=prog: self.progress.configure(value=v))

            # 4. Otomatik README.md Oluşturma
            if self.auto_readme_var.get() and "README.md" not in selected_files:
                self.after(0, lambda: self._log("Proje tanıtım sayfası (README.md) ağaç yapısına ekleniyor..."))
                desc_text = self.repo_desc.get().strip() or "Bu proje RMA GitHub Publisher ile yayınlanmıştır."
                notes_text = self.txt_release_notes.get("1.0", "end").strip()
                readme_md = (
                    f"# {repo}\n\n"
                    f"{desc_text}\n\n"
                    f"## Son Sürüm: `{tag}`\n"
                    f"{notes_text}\n\n"
                    f"---\n"
                    f"*Geliştirici: RMA Soft | [www.rmasoft.com](https://www.rmasoft.com)*\n"
                )
                readme_sha = self._create_blob(username, repo, readme_md.encode("utf-8"))
                tree_entries.append({
                    "path": "README.md",
                    "mode": "100644",
                    "type": "blob",
                    "sha": readme_sha
                })

            # 5. Tüm Klasör Hiyerarşisini Tek Commit ile GitHub'a Gönder
            self.after(0, lambda: self._log(f"Tüm dosya ve alt klasörler tek seferde GitHub'a işleniyor ({len(tree_entries)} öğe)..."))
            tree_resp = requests.post(
                f"https://api.github.com/repos/{username}/{repo}/git/trees",
                headers=headers,
                json={"base_tree": base_tree_sha, "tree": tree_entries},
                timeout=30
            )
            if tree_resp.status_code != 201:
                raise Exception(f"Klasör ağacı oluşturulamadı: {tree_resp.json().get('message', tree_resp.text)}")

            new_tree_sha = tree_resp.json()["sha"]
            commit_msg = f"{self.commit_message.get().strip()} ({tag})"

            commit_resp = requests.post(
                f"https://api.github.com/repos/{username}/{repo}/git/commits",
                headers=headers,
                json={
                    "message": commit_msg,
                    "tree": new_tree_sha,
                    "parents": [parent_commit_sha]
                },
                timeout=20
            )
            if commit_resp.status_code != 201:
                raise Exception(f"Commit oluşturulamadı: {commit_resp.json().get('message', commit_resp.text)}")

            new_commit_sha = commit_resp.json()["sha"]
            ref_update_resp = requests.patch(
                f"https://api.github.com/repos/{username}/{repo}/git/refs/heads/{default_branch}",
                headers=headers,
                json={"sha": new_commit_sha, "force": True},
                timeout=15
            )
            if ref_update_resp.status_code != 200:
                raise Exception(f"Dal (Branch) güncellenemedi: {ref_update_resp.json().get('message', ref_update_resp.text)}")

            self.after(0, lambda: self.progress.configure(value=80))

            # 6. Sürüm (Release) ve İndirilebilir Paket Oluşturma
            target_url = f"https://github.com/{username}/{repo}"
            if self.create_release_var.get():
                title = self.release_title.get().strip() or f"Sürüm {tag}"
                notes = self.txt_release_notes.get("1.0", "end").strip()
                notes += "\n\n---\n*RMA GitHub Publisher ile yayınlandı (www.rmasoft.com)*"

                self.after(0, lambda: self._log(f"GitHub Sürümü (Release) oluşturuluyor: {tag}..."))
                rel_api = f"https://api.github.com/repos/{username}/{repo}/releases"
                rel_payload = {
                    "tag_name": tag,
                    "name": title,
                    "body": notes,
                    "draft": False,
                    "prerelease": False
                }
                rel_resp = requests.post(rel_api, headers=headers, json=rel_payload, timeout=15)
                if rel_resp.status_code != 201:
                    raise Exception(f"Sürüm oluşturulamadı (Aynı sürüm etiketi daha önce kullanılmış olabilir): {rel_resp.json().get('message', rel_resp.text)}")

                rel_json = rel_resp.json()
                target_url = rel_json.get("html_url", target_url)
                upload_url = rel_json.get("upload_url", "")

                if self.auto_zip_asset_var.get() and upload_url:
                    zip_filename = f"{repo}-{tag}.zip"
                    temp_zip_path = os.path.join(tempfile.gettempdir(), zip_filename)
                    self.after(0, lambda: self._log(f"Alt klasörlerle birlikte ZIP paketi hazırlanıyor: {zip_filename}..."))

                    with zipfile.ZipFile(temp_zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                        for rel_path in selected_files:
                            zf.write(self.file_items[rel_path]["abs_path"], arcname=rel_path)

                    self.after(0, lambda: self._log(f"ZIP paketi sürüme ekleniyor: {zip_filename}..."))
                    self._upload_release_asset(upload_url, temp_zip_path)

                extra_file = self.extra_asset_path.get().strip()
                if extra_file and os.path.isfile(extra_file) and upload_url:
                    self.after(0, lambda: self._log(f"Ek dosya sürüme ekleniyor: {os.path.basename(extra_file)}..."))
                    self._upload_release_asset(upload_url, extra_file)

            self.last_published_url = target_url
            self.after(0, lambda: self.progress.configure(value=100))
            self.after(0, lambda: self.btn_open_web.config(state="normal"))
            self.after(0, lambda: self._log(f"İŞLEM BAŞARILI! {len(selected_files)} dosya ve tüm alt klasörler yüklendi."))
            self.after(0, lambda: self._verify_and_save_token(silent=True))
            self.after(0, lambda: messagebox.showinfo(
                "Yayınlama Tamamlandı!",
                f"Ana klasör ve tüm alt klasörlerdeki toplam {len(selected_files)} dosya başarıyla GitHub'a yüklendi!\n\nBağlantı:\n{target_url}"
            ))

        except Exception as e:
            self.after(0, lambda: self._log(f"HATA: {e}"))
            self.after(0, lambda: messagebox.showerror("Yükleme Hatası", str(e)))
        finally:
            if temp_zip_path and os.path.exists(temp_zip_path):
                try:
                    os.remove(temp_zip_path)
                except Exception:
                    pass
            self.after(0, lambda: self.btn_publish.config(state="normal"))


if __name__ == "__main__":
    app = RMAGitHubPublisher()
    app.mainloop()