import os
import json
import hashlib
import base64
import zipfile
import tempfile
import webbrowser
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import requests

# ==============================================================================
# RMA Soft - GitHub Otomatik Proje, Sürüm, Diff, Profil & Global Yönetici (v5.5)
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

# ==============================================================================
# PROJE TÜRÜ FİLTRE ŞABLONLARI & .GITIGNORE İÇERİKLERİ
# ==============================================================================
PROJECT_TEMPLATES = {
    "Genel (Tümü)": {
        "ignore_dirs": {".git", ".rma_github_publisher"},
        "ignore_exts": {".tmp", ".bak"},
        "gitignore": "# Genel Gecici Dosyalar\n*.tmp\n*.bak\n*.log\n.DS_Store\nThumbs.db\n"
    },
    "PHP / Web": {
        "ignore_dirs": {".git", ".rma_github_publisher", "vendor", ".idea", ".vscode"},
        "ignore_exts": {".tmp", ".bak", ".log", ".sql.gz"},
        "gitignore": "# PHP & Web\n/vendor/\n.env\n*.log\n*.tmp\n*.bak\n.idea/\n.vscode/\n.DS_Store\nThumbs.db\n"
    },
    "Python": {
        "ignore_dirs": {".git", ".rma_github_publisher", "__pycache__", ".venv", "venv", "build", "dist", ".pytest_cache"},
        "ignore_exts": {".pyc", ".pyo", ".pyd", ".tmp", ".bak", ".log"},
        "gitignore": "# Python\n__pycache__/\n*.py[cod]\n*$py.class\n.venv/\nvenv/\nbuild/\ndist/\n*.egg-info/\n.env\n*.log\n"
    },
    "Node.js / React": {
        "ignore_dirs": {".git", ".rma_github_publisher", "node_modules", ".next", "dist", "coverage"},
        "ignore_exts": {".tmp", ".bak", ".log"},
        "gitignore": "# Node.js\nnode_modules/\ndist/\n.next/\ncoverage/\n.env\n.env.local\nnpm-debug.log*\nyarn-error.log*\n"
    }
}

# ==============================================================================
# LİSANS METİNLERİ
# ==============================================================================
LICENSE_TEXTS = {
    "MIT": (
        "MIT License\n\n"
        "Copyright (c) 2026 {author}\n\n"
        "Permission is hereby granted, free of charge, to any person obtaining a copy\n"
        "of this software and associated documentation files (the \"Software\"), to deal\n"
        "in the Software without restriction, including without limitation the rights\n"
        "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell\n"
        "copies of the Software, and to permit persons to whom the Software is\n"
        "furnished to do so, subject to the following conditions:\n\n"
        "The above copyright notice and this permission notice shall be included in all\n"
        "copies or substantial portions of the Software.\n\n"
        "THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\n"
        "IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\n"
        "FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\n"
        "AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\n"
        "LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\n"
        "OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\n"
        "SOFTWARE.\n"
    ),
    "Apache-2.0": (
        "Apache License\nVersion 2.0, January 2004\nhttp://www.apache.org/licenses/\n\n"
        "Copyright 2026 {author}\n\n"
        "Licensed under the Apache License, Version 2.0 (the \"License\");\n"
        "you may not use this file except in compliance with the License.\n"
        "You may obtain a copy of the License at\n\n"
        "    http://www.apache.org/licenses/LICENSE-2.0\n\n"
        "Unless required by applicable law or agreed to in writing, software\n"
        "distributed under the License is distributed on an \"AS IS\" BASIS,\n"
        "WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.\n"
        "See the License for the specific language governing permissions and\n"
        "limitations under the License.\n"
    ),
    "GPL-3.0": (
        "GNU GENERAL PUBLIC LICENSE\nVersion 3, 29 June 2007\n\n"
        "Copyright (C) 2026 {author}\n\n"
        "This program is free software: you can redistribute it and/or modify\n"
        "it under the terms of the GNU General Public License as published by\n"
        "the Free Software Foundation, either version 3 of the License, or\n"
        "(at your option) any later version.\n\n"
        "This program is distributed in the hope that it will be useful,\n"
        "but WITHOUT ANY WARRANTY; without even the implied warranty of\n"
        "MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the\n"
        "GNU General Public License for more details.\n"
    )
}

# ==============================================================================
# TAM ÇOKLU DİL SÖZLÜĞÜ (TR - EN - DE)
# ==============================================================================
TRANSLATIONS = {
    "tr": {
        "app_title": "RMA Soft - GitHub Proje, Sürüm, Diff & Global Yönetici | www.rmasoft.com",
        "header_title": "RMA GitHub Proje, Sürüm & Global Depo Yöneticisi",
        "header_sub": "Akıllı Diff ile sadece değişenleri yükleyin, profilleri yönetin, sürümlere çoklu dosya ekleyin ve istatistikleri izleyin.",
        "btn_open_last": "🌐 Son Yayını Aç",
        "lbl_lang": "Dil:",
        "lbl_token": "GitHub Token:",
        "btn_show_hide": "Göster/Gizle",
        "btn_connect": "Bağlan ve Kaydet",
        "btn_clear_token": "Token'ı Sil",
        "status_disconnected": "● Bağlı Değil",
        "status_connected": "● Bağlandı: @{user}",
        "status_error": "● Bağlantı Hatası",
        "tab_publish": "  🚀 Proje Yükle ve Yayınla  ",
        "tab_manage": "  🗂️ Paylaşımlarım, İstatistik & Silme  ",
        "tab_search": "  🔍 GitHub Global Arama & İndir  ",
        "lbl_profile": "Proje Profili:",
        "btn_save_profile": "💾 Profili Kaydet",
        "btn_del_profile": "🗑️ Sil",
        "step1_title": "ADIM 1: Proje Klasörü ve Şablon Seçimi",
        "step1_hint": "Klasör seçildiğinde tüm alt klasörler taranır ve GitHub'daki dosyalarla SHA karşılaştırması yapılır.",
        "btn_select_folder": "📁 Klasör Seç...",
        "lbl_template": "Proje Şablonu:",
        "chk_gitignore": "Otomatik .gitignore ekle",
        "step2_title": "ADIM 2: Yüklenecek Dosyalar ve Akıllı Diff Durumu",
        "btn_select_all": "✔ Tümünü Seç",
        "btn_select_changed": "⚡ Sadece Değişen/Yeni",
        "btn_clear_sel": "✖ Temizle",
        "btn_diff_check": "🔍 GitHub ile Karşılaştır",
        "col_sel": "Seçim",
        "col_diff": "GitHub Durumu",
        "col_folder": "Klasör",
        "col_file": "Dosya Adı",
        "col_size": "Boyut",
        "step3_title": "ADIM 3: Depo (Repository), Lisans ve Eşitleme",
        "chk_new_repo": "Yeni Depo Oluştur",
        "chk_private": "Gizli Depo (Private)",
        "lbl_repo_name": "Depo Adı:",
        "lbl_repo_desc": "Kısa Açıklama:",
        "lbl_license": "Lisans Dosyası:",
        "chk_readme": "Otomatik README.md oluştur ve ekle",
        "chk_mirror": "Tam Eşitleme (Bilgisayarda silinen dosyaları GitHub'dan da sil)",
        "step4_title": "ADIM 4: Sürüm (Release) ve Çoklu Paket Ekleme",
        "chk_release": "GitHub Sürümü (Release) Yayınla",
        "lbl_tag": "Sürüm No:",
        "btn_patch": "+Yama",
        "btn_minor": "+Özellik",
        "lbl_rel_title": "Sürüm Başlığı:",
        "chk_auto_zip": "Tüm alt klasörleri otomatik ZIP yapıp sürüme ekle",
        "btn_add_assets": "➕ Ek Dosya(lar) Ekle (EXE/ZIP/PDF)...",
        "btn_clear_assets": "Temizle",
        "lbl_rel_notes": "Bu Sürümde Neler Yeni? (Sürüm Notları):",
        "btn_publish": "🚀 Seçili Dosyaları GitHub'a Yükle ve Yayınla",
        "manage_repos_title": "GitHub Hesabınızdaki Projeler",
        "btn_refresh": "🔄 Yenile",
        "btn_zip_dl": "📥 ZIP İndir",
        "btn_open_web": "🌐 Tarayıcıda Aç",
        "btn_del_repo": "🗑️ Projeyi Sil",
        "col_r_name": "Proje Adı",
        "col_r_vis": "Durum",
        "col_r_upd": "Güncelleme",
        "col_r_desc": "Açıklama",
        "subtab_files": " 📁 Dosya & Klasörler ",
        "subtab_rels": " 🏷️ Sürüm & Asset Yönetimi ",
        "subtab_stats": " 📊 İstatistik & İndirmeler ",
        "btn_preview": "👁️ Önizle",
        "btn_del_item": "🗑️ Seçili Öğeyi Sil",
        "col_rf_type": "Tür",
        "col_rf_path": "Dosya veya Klasör Yolu",
        "col_rf_size": "Boyut",
        "btn_add_rel_asset": "➕ Sürüme Dosya Ekle",
        "btn_del_rel_asset": "🗑️ Dosyayı Sil",
        "btn_del_rel": "🗑️ Sürümü Sil",
        "stats_refresh": "🔄 İstatistikleri Güncelle",
        "stat_views": "14 Gün Görüntülenme (Views)",
        "stat_uniques": "Tekil Ziyaretçi (Visitors)",
        "stat_clones": "14 Gün Klonlama (Clones)",
        "stat_downloads": "Toplam Sürüm İndirme",
        "search_title": "GitHub Genelinde Proje / Kod Deposu Ara",
        "search_hint": "Açık kaynak projeleri arayın, tek tıkla kendi hesabınıza çatallayın (Fork) veya ZIP olarak indirin.",
        "lbl_search_q": "Arama:",
        "lbl_sort": "Sırala:",
        "btn_search": "🔍 GitHub'da Ara",
        "btn_fork_global": "🍴 Hesabıma Çatalla (Fork)",
        "btn_dl_global": "📥 Seçili Projeyi ZIP İndir",
        "col_g_name": "Geliştirici / Proje",
        "col_g_stars": "⭐ Yıldız",
        "col_g_lang": "Dil",
        "col_g_upd": "Güncelleme",
        "col_g_desc": "Açıklama",
        "diff_new": "🆕 Yeni",
        "diff_mod": "✏️ Değişti",
        "diff_same": "✔ Güncel",
        "diff_local": "• Yerel",
        "dlg_warn": "Uyarı",
        "dlg_error": "Hata",
        "dlg_info": "Bilgi",
        "dlg_success": "Başarılı",
        "dlg_confirm": "Onay Gerekli",
        "dlg_prof_title": "Proje Profilini Kaydet",
        "dlg_prof_prompt": "Bu ayarlar için bir profil adı girin:",
        "log_prof_saved": "Proje profili kaydedildi: '{name}'",
        "log_prof_loaded": "Proje profili yüklendi: '{name}'",
        "log_prof_deleted": "Proje profili silindi: '{name}'",
        "msg_clear_token": "Bilgisayarınızda kayıtlı GitHub Token bilgisini ({path}) silmek istediğinize emin misiniz?",
        "log_token_cleared": "Kayıtlı GitHub Token bilgisayarınızdan temizlendi.",
        "msg_enter_token": "Lütfen geçerli bir GitHub Personal Access Token girin.",
        "msg_enter_repo": "Lütfen bir Depo (Repository) adı seçin veya yazın.",
        "msg_select_files": "Lütfen yüklenecek en az 1 dosya seçin.",
        "log_connecting": "GitHub hesabına bağlanılıyor...",
        "log_connected": "GitHub (@{user}) bağlantısı başarılı. {count} depo listelendi.",
        "log_conn_err": "GitHub bağlantı hatası: {err}",
        "log_diff_done": "Akıllı Diff tamamlandı ({repo}): {new} yeni, {mod} değişen, {same} güncel dosya.",
        "log_diff_warn": "Diff kontrolü uyarısı: {err}",
        "log_smart_sel": "Akıllı seçim: {count} yeni/değişen dosya işaretlendi.",
        "log_scanning": "Klasör tarandı ({tpl}): {folders} alt klasör, {files} dosya bulundu.",
        "log_creating_repo": "Yeni depo oluşturuluyor: {repo}...",
        "log_uploading_file": "Yükleniyor ({idx}/{total}): {path}",
        "log_committing": "Değişiklikler GitHub'a işleniyor ({up} güncellendi, {del_cnt} silindi)...",
        "log_publishing_rel": "GitHub Sürümü (Release) yayınlanıyor: {tag}...",
        "log_uploading_zip": "Sürüm ZIP paketi yükleniyor: {name}",
        "log_uploading_asset": "Sürüm dosyası yükleniyor: {name}",
        "log_publish_ok": "İŞLEM BAŞARILI! Yayın adresi: {url}",
        "msg_publish_ok": "Projeniz ve sürüm paketiniz başarıyla GitHub'a yüklendi!\n\n{url}",
        "msg_select_rel_first": "Lütfen önce soldan bir proje ve listeden bir sürüm seçin.",
        "dlg_select_asset": "Sürüme Eklenecek Dosyayı Seçin",
        "log_asset_uploading": "Sürüme dosya yükleniyor: {name}...",
        "log_asset_ok": "Dosya sürüme başarıyla eklendi.",
        "msg_del_asset": "'{name}' dosyasını bu sürümden silmek istediğinize emin misiniz?",
        "log_asset_deleted": "Sürüm dosyası silindi: {name}",
        "msg_del_remote": "'{path}' öğesini '{repo}' deposundan kalıcı olarak silmek istediğinize emin misiniz?",
        "log_remote_deleted": "GitHub deposundan silindi: {path}",
        "msg_del_rel": "'{tag}' sürümünü silmek istediğinize emin misiniz?",
        "log_rel_deleted": "Sürüm silindi: {tag}",
        "dlg_del_repo_title": "Projeyi Kalıcı Olarak Sil",
        "dlg_del_repo_prompt": "Kalıcı silme işlemini onaylamak için '{repo}' adını aynen yazın:",
        "log_repo_deleted": "Proje GitHub'dan tamamen silindi: {repo}",
        "msg_del_repo_perm": "HTTP {code}: Token ayarlarında 'delete_repo' izninin işaretli olduğundan emin olun.",
        "msg_zip_saved": "Proje ZIP arşivi olarak kaydedildi:\n{path}",
        "log_zip_saved": "ZIP arşivi kaydedildi: {path}",
        "msg_select_global_repo": "Lütfen arama sonuçlarından bir proje seçin.",
        "msg_fork_confirm": "'{full_name}' projesini kendi GitHub hesabınıza çatallamak (Fork) istiyor musunuz?",
        "log_forking": "Proje hesabınıza çatallanıyor (Fork): {full_name}...",
        "log_fork_ok": "Çatallama (Fork) başarılı: {url}",
        "msg_fork_ok": "Proje kendi GitHub hesabınıza başarıyla kopyalandı (Fork)!\n\n{url}\n\nTarayıcıda açmak ister misiniz?",
        "btn_copy": "📋 Kopyala",
        "btn_save": "💾 Kaydet",
        "msg_copied": "Dosya içeriği panoya kopyalandı.",
        "msg_binary_file": "İkili (Binary / Medya) Dosya — Bilgisayara indirmek için Kaydet butonunu kullanın.",
        "stats_header": "=== {repo} — Sürüm İndirme Detayları ===",
        "stats_no_assets": "Henüz indirilebilir sürüm dosyası bulunmuyor.",
        "stats_dl_unit": "indirme"
    },
    "en": {
        "app_title": "RMA Soft - GitHub Project, Release, Diff & Global Manager | www.rmasoft.com",
        "header_title": "RMA GitHub Project, Release & Global Repository Manager",
        "header_sub": "Upload only changed files with Smart Diff, manage project profiles, attach multiple release assets & view traffic stats.",
        "btn_open_last": "🌐 Open Last Release",
        "lbl_lang": "Language:",
        "lbl_token": "GitHub Token:",
        "btn_show_hide": "Show/Hide",
        "btn_connect": "Connect & Save",
        "btn_clear_token": "Clear Token",
        "status_disconnected": "● Disconnected",
        "status_connected": "● Connected: @{user}",
        "status_error": "● Connection Error",
        "tab_publish": "  🚀 Upload & Publish Project  ",
        "tab_manage": "  🗂️ My Repositories, Stats & Delete  ",
        "tab_search": "  🔍 Global GitHub Search & Download  ",
        "lbl_profile": "Project Profile:",
        "btn_save_profile": "💾 Save Profile",
        "btn_del_profile": "🗑️ Delete",
        "step1_title": "STEP 1: Select Project Folder & Template",
        "step1_hint": "Scans all subfolders recursively and compares file SHA hashes against your GitHub repository.",
        "btn_select_folder": "📁 Select Folder...",
        "lbl_template": "Project Template:",
        "chk_gitignore": "Auto-generate .gitignore",
        "step2_title": "STEP 2: Files to Upload & Smart Diff Status",
        "btn_select_all": "✔ Select All",
        "btn_select_changed": "⚡ Changed/New Only",
        "btn_clear_sel": "✖ Clear",
        "btn_diff_check": "🔍 Compare with GitHub",
        "col_sel": "Include",
        "col_diff": "GitHub Status",
        "col_folder": "Folder",
        "col_file": "File Name",
        "col_size": "Size",
        "step3_title": "STEP 3: Repository, License & Sync Options",
        "chk_new_repo": "Create New Repository",
        "chk_private": "Private Repository",
        "lbl_repo_name": "Repository Name:",
        "lbl_repo_desc": "Short Description:",
        "lbl_license": "License File:",
        "chk_readme": "Auto-generate and include README.md",
        "chk_mirror": "Mirror Sync (Delete files on GitHub that were removed locally)",
        "step4_title": "STEP 4: Release & Multi-Asset Packaging",
        "chk_release": "Publish GitHub Release",
        "lbl_tag": "Version Tag:",
        "btn_patch": "+Patch",
        "btn_minor": "+Minor",
        "lbl_rel_title": "Release Title:",
        "chk_auto_zip": "Auto-ZIP all subfolders and attach to Release",
        "btn_add_assets": "➕ Add Extra Files (EXE/ZIP/PDF)...",
        "btn_clear_assets": "Clear",
        "lbl_rel_notes": "What's New in This Release? (Changelog):",
        "btn_publish": "🚀 Upload & Publish Selected Files to GitHub",
        "manage_repos_title": "Your GitHub Repositories",
        "btn_refresh": "🔄 Refresh",
        "btn_zip_dl": "📥 Download ZIP",
        "btn_open_web": "🌐 Open in Browser",
        "btn_del_repo": "🗑️ Delete Repo",
        "col_r_name": "Repository Name",
        "col_r_vis": "Visibility",
        "col_r_upd": "Updated",
        "col_r_desc": "Description",
        "subtab_files": " 📁 Files & Folders ",
        "subtab_rels": " 🏷️ Releases & Assets ",
        "subtab_stats": " 📊 Stats & Downloads ",
        "btn_preview": "👁️ Preview",
        "btn_del_item": "🗑️ Delete Selected",
        "col_rf_type": "Type",
        "col_rf_path": "File or Folder Path",
        "col_rf_size": "Size",
        "btn_add_rel_asset": "➕ Upload Asset",
        "btn_del_rel_asset": "🗑️ Remove Asset",
        "btn_del_rel": "🗑️ Delete Release",
        "stats_refresh": "🔄 Refresh Stats",
        "stat_views": "14-Day Views",
        "stat_uniques": "Unique Visitors",
        "stat_clones": "14-Day Clones",
        "stat_downloads": "Total Release Downloads",
        "search_title": "Search Repositories Across GitHub",
        "search_hint": "Search public repositories globally, fork to your account in one click, or download as ZIP.",
        "lbl_search_q": "Query:",
        "lbl_sort": "Sort:",
        "btn_search": "🔍 Search GitHub",
        "btn_fork_global": "🍴 Fork to My Account",
        "btn_dl_global": "📥 Download Selected ZIP",
        "col_g_name": "Owner / Repository",
        "col_g_stars": "⭐ Stars",
        "col_g_lang": "Language",
        "col_g_upd": "Updated",
        "col_g_desc": "Description",
        "diff_new": "🆕 New",
        "diff_mod": "✏️ Modified",
        "diff_same": "✔ Unchanged",
        "diff_local": "• Local",
        "dlg_warn": "Warning",
        "dlg_error": "Error",
        "dlg_info": "Information",
        "dlg_success": "Success",
        "dlg_confirm": "Confirmation",
        "dlg_prof_title": "Save Project Profile",
        "dlg_prof_prompt": "Enter a profile name for these settings:",
        "log_prof_saved": "Project profile saved: '{name}'",
        "log_prof_loaded": "Project profile loaded: '{name}'",
        "log_prof_deleted": "Project profile deleted: '{name}'",
        "msg_clear_token": "Are you sure you want to remove the saved GitHub Token ({path})?",
        "log_token_cleared": "Saved GitHub Token has been cleared.",
        "msg_enter_token": "Please enter a valid GitHub Personal Access Token.",
        "msg_enter_repo": "Please select or enter a Repository name.",
        "msg_select_files": "Please select at least 1 file to upload.",
        "log_connecting": "Connecting to GitHub account...",
        "log_connected": "Connected to GitHub (@{user}). {count} repositories loaded.",
        "log_conn_err": "GitHub connection error: {err}",
        "log_diff_done": "Smart Diff complete ({repo}): {new} new, {mod} modified, {same} unchanged.",
        "log_diff_warn": "Diff check notice: {err}",
        "log_smart_sel": "Smart select: {count} new/modified files selected.",
        "log_scanning": "Folder scanned ({tpl}): {folders} subfolders, {files} files found.",
        "log_creating_repo": "Creating new repository: {repo}...",
        "log_uploading_file": "Uploading ({idx}/{total}): {path}",
        "log_committing": "Committing changes to GitHub ({up} updated, {del_cnt} deleted)...",
        "log_publishing_rel": "Publishing GitHub Release: {tag}...",
        "log_uploading_zip": "Uploading Release ZIP archive: {name}",
        "log_uploading_asset": "Uploading Release Asset: {name}",
        "log_publish_ok": "SUCCESS! Published at: {url}",
        "msg_publish_ok": "Your project and release have been published to GitHub!\n\n{url}",
        "msg_select_rel_first": "Please select a repository and a release first.",
        "dlg_select_asset": "Select File to Attach to Release",
        "log_asset_uploading": "Uploading asset to release: {name}...",
        "log_asset_ok": "Asset uploaded to release successfully.",
        "msg_del_asset": "Are you sure you want to delete '{name}' from this release?",
        "log_asset_deleted": "Release asset deleted: {name}",
        "msg_del_remote": "Permanently delete '{path}' from '{repo}' on GitHub?",
        "log_remote_deleted": "Deleted from GitHub: {path}",
        "msg_del_rel": "Are you sure you want to delete release '{tag}'?",
        "log_rel_deleted": "Release deleted: {tag}",
        "dlg_del_repo_title": "Permanently Delete Repository",
        "dlg_del_repo_prompt": "Type '{repo}' exactly to confirm permanent deletion:",
        "log_repo_deleted": "Repository permanently deleted from GitHub: {repo}",
        "msg_del_repo_perm": "HTTP {code}: Ensure your token has the 'delete_repo' scope enabled.",
        "msg_zip_saved": "Repository saved as ZIP archive:\n{path}",
        "log_zip_saved": "ZIP archive saved: {path}",
        "msg_select_global_repo": "Please select a repository from the search results.",
        "msg_fork_confirm": "Fork '{full_name}' into your own GitHub account?",
        "log_forking": "Forking repository to your account: {full_name}...",
        "log_fork_ok": "Fork created successfully: {url}",
        "msg_fork_ok": "Repository has been forked to your GitHub account!\n\n{url}\n\nOpen in browser now?",
        "btn_copy": "📋 Copy",
        "btn_save": "💾 Save",
        "msg_copied": "File content copied to clipboard.",
        "msg_binary_file": "Binary / Media File — Use the Save button to download.",
        "stats_header": "=== {repo} — Release Download Breakdown ===",
        "stats_no_assets": "No downloadable release assets found yet.",
        "stats_dl_unit": "downloads"
    },
    "de": {
        "app_title": "RMA Soft - GitHub Projekt-, Release-, Diff- & Global-Manager | www.rmasoft.com",
        "header_title": "RMA GitHub Projekt-, Release- & Repository-Manager",
        "header_sub": "Nur geänderte Dateien mit Smart Diff hochladen, Profile verwalten, Release-Dateien anhängen & Statistiken ansehen.",
        "btn_open_last": "🌐 Letztes Release öffnen",
        "lbl_lang": "Sprache:",
        "lbl_token": "GitHub Token:",
        "btn_show_hide": "Zeigen/Verbergen",
        "btn_connect": "Verbinden & Speichern",
        "btn_clear_token": "Token löschen",
        "status_disconnected": "● Nicht verbunden",
        "status_connected": "● Verbunden: @{user}",
        "status_error": "● Verbindungsfehler",
        "tab_publish": "  🚀 Projekt hochladen & veröffentlichen  ",
        "tab_manage": "  🗂️ Meine Repos, Statistik & Löschen  ",
        "tab_search": "  🔍 Globale GitHub-Suche & Download  ",
        "lbl_profile": "Projektprofil:",
        "btn_save_profile": "💾 Profil speichern",
        "btn_del_profile": "🗑️ Löschen",
        "step1_title": "SCHRITT 1: Projektordner & Vorlage wählen",
        "step1_hint": "Durchsucht alle Unterordner und vergleicht SHA-Prüfsummen mit Ihrem GitHub-Repository.",
        "btn_select_folder": "📁 Ordner wählen...",
        "lbl_template": "Projektvorlage:",
        "chk_gitignore": ".gitignore automatisch erstellen",
        "step2_title": "SCHRITT 2: Dateien & Smart-Diff-Status",
        "btn_select_all": "✔ Alle wählen",
        "btn_select_changed": "⚡ Nur Geänderte/Neue",
        "btn_clear_sel": "✖ Leeren",
        "btn_diff_check": "🔍 Mit GitHub vergleichen",
        "col_sel": "Auswahl",
        "col_diff": "GitHub-Status",
        "col_folder": "Ordner",
        "col_file": "Dateiname",
        "col_size": "Größe",
        "step3_title": "SCHRITT 3: Repository, Lizenz & Synchronisierung",
        "chk_new_repo": "Neues Repository erstellen",
        "chk_private": "Privates Repository",
        "lbl_repo_name": "Repository-Name:",
        "lbl_repo_desc": "Kurzbeschreibung:",
        "lbl_license": "Lizenzdatei:",
        "chk_readme": "README.md automatisch erstellen",
        "chk_mirror": "Spiegel-Sync (Lokal gelöschte Dateien auch auf GitHub entfernen)",
        "step4_title": "SCHRITT 4: Release & Mehrfach-Pakete",
        "chk_release": "GitHub-Release veröffentlichen",
        "lbl_tag": "Versions-Tag:",
        "btn_patch": "+Patch",
        "btn_minor": "+Feature",
        "lbl_rel_title": "Release-Titel:",
        "chk_auto_zip": "Alle Unterordner als ZIP packen und anhängen",
        "btn_add_assets": "➕ Weitere Dateien hinzufügen (EXE/ZIP/PDF)...",
        "btn_clear_assets": "Leeren",
        "lbl_rel_notes": "Neuerungen in dieser Version (Changelog):",
        "btn_publish": "🚀 Ausgewählte Dateien auf GitHub veröffentlichen",
        "manage_repos_title": "Ihre GitHub-Repositories",
        "btn_refresh": "🔄 Aktualisieren",
        "btn_zip_dl": "📥 ZIP laden",
        "btn_open_web": "🌐 Im Browser öffnen",
        "btn_del_repo": "🗑️ Repo löschen",
        "col_r_name": "Repository-Name",
        "col_r_vis": "Sichtbarkeit",
        "col_r_upd": "Aktualisiert",
        "col_r_desc": "Beschreibung",
        "subtab_files": " 📁 Dateien & Ordner ",
        "subtab_rels": " 🏷️ Releases & Assets ",
        "subtab_stats": " 📊 Statistik & Downloads ",
        "btn_preview": "👁️ Vorschau",
        "btn_del_item": "🗑️ Auswahl löschen",
        "col_rf_type": "Typ",
        "col_rf_path": "Datei- oder Ordnerpfad",
        "col_rf_size": "Größe",
        "btn_add_rel_asset": "➕ Asset hochladen",
        "btn_del_rel_asset": "🗑️ Asset löschen",
        "btn_del_rel": "🗑️ Release löschen",
        "stats_refresh": "🔄 Statistik aktualisieren",
        "stat_views": "14-Tage-Aufrufe (Views)",
        "stat_uniques": "Eindeutige Besucher",
        "stat_clones": "14-Tage-Klone (Clones)",
        "stat_downloads": "Release-Downloads Gesamt",
        "search_title": "Repositories auf ganz GitHub durchsuchen",
        "search_hint": "Öffentliche Projekte durchsuchen, mit einem Klick forken oder direkt als ZIP herunterladen.",
        "lbl_search_q": "Suchbegriff:",
        "lbl_sort": "Sortieren:",
        "btn_search": "🔍 Auf GitHub suchen",
        "btn_fork_global": "🍴 In mein Konto forken",
        "btn_dl_global": "📥 Ausgewähltes ZIP laden",
        "col_g_name": "Entwickler / Projekt",
        "col_g_stars": "⭐ Sterne",
        "col_g_lang": "Sprache",
        "col_g_upd": "Aktualisiert",
        "col_g_desc": "Beschreibung",
        "diff_new": "🆕 Neu",
        "diff_mod": "✏️ Geändert",
        "diff_same": "✔ Aktuell",
        "diff_local": "• Lokal",
        "dlg_warn": "Warnung",
        "dlg_error": "Fehler",
        "dlg_info": "Information",
        "dlg_success": "Erfolgreich",
        "dlg_confirm": "Bestätigung",
        "dlg_prof_title": "Projektprofil speichern",
        "dlg_prof_prompt": "Geben Sie einen Profilnamen für diese Einstellungen ein:",
        "log_prof_saved": "Projektprofil gespeichert: '{name}'",
        "log_prof_loaded": "Projektprofil geladen: '{name}'",
        "log_prof_deleted": "Projektprofil gelöscht: '{name}'",
        "msg_clear_token": "Möchten Sie den gespeicherten GitHub-Token ({path}) wirklich löschen?",
        "log_token_cleared": "Gespeicherter GitHub-Token wurde entfernt.",
        "msg_enter_token": "Bitte geben Sie einen gültigen GitHub Personal Access Token ein.",
        "msg_enter_repo": "Bitte wählen oder geben Sie einen Repository-Namen ein.",
        "msg_select_files": "Bitte wählen Sie mindestens 1 Datei zum Hochladen aus.",
        "log_connecting": "Verbindung zum GitHub-Konto wird hergestellt...",
        "log_connected": "Mit GitHub (@{user}) verbunden. {count} Repositories geladen.",
        "log_conn_err": "GitHub-Verbindungsfehler: {err}",
        "log_diff_done": "Smart Diff abgeschlossen ({repo}): {new} neu, {mod} geändert, {same} aktuell.",
        "log_diff_warn": "Diff-Hinweis: {err}",
        "log_smart_sel": "Intelligente Auswahl: {count} neue/geänderte Dateien ausgewählt.",
        "log_scanning": "Ordner gescannt ({tpl}): {folders} Unterordner, {files} Dateien gefunden.",
        "log_creating_repo": "Neues Repository wird erstellt: {repo}...",
        "log_uploading_file": "Wird hochgeladen ({idx}/{total}): {path}",
        "log_committing": "Änderungen werden übertragen ({up} aktualisiert, {del_cnt} entfernt)...",
        "log_publishing_rel": "GitHub-Release wird veröffentlicht: {tag}...",
        "log_uploading_zip": "Release-ZIP-Paket wird hochgeladen: {name}",
        "log_uploading_asset": "Release-Datei wird hochgeladen: {name}",
        "log_publish_ok": "ERFOLG! Veröffentlicht unter: {url}",
        "msg_publish_ok": "Ihr Projekt und Release wurden erfolgreich veröffentlicht!\n\n{url}",
        "msg_select_rel_first": "Bitte wählen Sie zuerst ein Repository und ein Release aus.",
        "dlg_select_asset": "Datei für das Release auswählen",
        "log_asset_uploading": "Release-Datei wird hochgeladen: {name}...",
        "log_asset_ok": "Datei erfolgreich zum Release hinzugefügt.",
        "msg_del_asset": "Möchten Sie '{name}' wirklich aus diesem Release löschen?",
        "log_asset_deleted": "Release-Datei gelöscht: {name}",
        "msg_del_remote": "'{path}' dauerhaft aus '{repo}' auf GitHub löschen?",
        "log_remote_deleted": "Auf GitHub gelöscht: {path}",
        "msg_del_rel": "Möchten Sie das Release '{tag}' wirklich löschen?",
        "log_rel_deleted": "Release gelöscht: {tag}",
        "dlg_del_repo_title": "Repository dauerhaft löschen",
        "dlg_del_repo_prompt": "Geben Sie '{repo}' ein, um das Repository dauerhaft zu löschen:",
        "log_repo_deleted": "Repository dauerhaft von GitHub gelöscht: {repo}",
        "msg_del_repo_perm": "HTTP {code}: Stellen Sie sicher, dass die Berechtigung 'delete_repo' aktiviert ist.",
        "msg_zip_saved": "Repository als ZIP-Archiv gespeichert:\n{path}",
        "log_zip_saved": "ZIP-Archiv gespeichert: {path}",
        "msg_select_global_repo": "Bitte wählen Sie ein Repository aus der Liste aus.",
        "msg_fork_confirm": "'{full_name}' in Ihr eigenes GitHub-Konto forken?",
        "log_forking": "Repository wird in Ihr Konto geforkt: {full_name}...",
        "log_fork_ok": "Fork erfolgreich erstellt: {url}",
        "msg_fork_ok": "Repository wurde in Ihr GitHub-Konto geforkt!\n\n{url}\n\nJetzt im Browser öffnen?",
        "btn_copy": "📋 Kopieren",
        "btn_save": "💾 Speichern",
        "msg_copied": "Dateiinhalt in die Zwischenablage kopiert.",
        "msg_binary_file": "Binär- / Mediendatei — Verwenden Sie 'Speichern' zum Herunterladen.",
        "stats_header": "=== {repo} — Release-Download-Übersicht ===",
        "stats_no_assets": "Noch keine herunterladbaren Release-Dateien vorhanden.",
        "stats_dl_unit": "Downloads"
    }
}


class RMAGitHubPublisher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.current_lang = "tr"
        self.lang_display_var = tk.StringVar(value="🇹🇷 Türkçe")

        self.geometry("1280x880")
        self.minsize(1160, 810)
        self.configure(bg="#181825")

        # Durum değişkenleri
        self.selected_folder = tk.StringVar()
        self.github_token = tk.StringVar()
        self.github_username = tk.StringVar()
        self.repo_name = tk.StringVar()
        self.repo_desc = tk.StringVar()
        self.is_private = tk.BooleanVar(value=False)
        self.create_new_repo = tk.BooleanVar(value=False)

        # Şablon, Lisans, Diff & Eşitleme Değişkenleri
        self.selected_template = tk.StringVar(value="Genel (Tümü)")
        self.auto_gitignore_var = tk.BooleanVar(value=True)
        self.selected_license = tk.StringVar(value="Yok")
        self.auto_readme_var = tk.BooleanVar(value=True)
        self.mirror_sync_var = tk.BooleanVar(value=False)

        # Sürüm & Çoklu Asset Değişkenleri
        self.create_release_var = tk.BooleanVar(value=True)
        self.auto_zip_asset_var = tk.BooleanVar(value=True)
        self.extra_assets_list = []
        self.extra_assets_summary = tk.StringVar(value="0")

        self.release_tag = tk.StringVar(value="v1.0.0")
        self.release_title = tk.StringVar(value="v1.0.0")
        self.commit_message = tk.StringVar(value="Update project files")
        self.last_published_url = ""

        # Proje Profilleri
        self.profiles = {}
        self.selected_profile_name = tk.StringVar()

        # Global Arama Değişkenleri
        self.global_search_query = tk.StringVar()
        self.global_search_sort = tk.StringVar(value="stars")
        self.global_search_results = {}

        # Dosya, Diff ve Depo verileri
        self.file_items = {}
        self.remote_blob_shas = {}
        self.subfolder_count = 0
        self.repos_list = []
        self.repos_full_data = {}
        self.current_releases_data = {}
        self.current_release_assets_data = {}
        self.remote_repo_tree_items = {}
        self.selected_repo_branch = "main"

        self._setup_styles()
        self._load_config_raw()
        self._build_ui()
        if self.github_token.get():
            self._verify_and_save_token(silent=True)

    def tr(self, key, **kwargs):
        lang_dict = TRANSLATIONS.get(self.current_lang, TRANSLATIONS["tr"])
        text = lang_dict.get(key, TRANSLATIONS["tr"].get(key, key))
        return text.format(**kwargs) if kwargs else text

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
        style.configure("StatNum.TLabel", background=bg_card, foreground=accent_green, font=("Segoe UI", 16, "bold"))
        style.configure("StatLbl.TLabel", background=bg_card, foreground=fg_text, font=("Segoe UI", 9))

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
            rowheight=25,
            font=("Consolas", 9)
        )
        style.configure("Treeview.Heading", background="#313244", foreground=fg_text, font=("Segoe UI", 9, "bold"))

    def _on_language_changed(self, event=None):
        sel = self.lang_display_var.get()
        if "English" in sel:
            self.current_lang = "en"
        elif "Deutsch" in sel:
            self.current_lang = "de"
        else:
            self.current_lang = "tr"

        self._save_config()
        saved_log = ""
        if hasattr(self, "txt_log"):
            saved_log = self.txt_log.get("1.0", "end").strip()

        active_tab_idx = 0
        if hasattr(self, "notebook"):
            active_tab_idx = self.notebook.index(self.notebook.select())

        for widget in self.winfo_children():
            widget.destroy()

        self._build_ui()
        self.notebook.select(active_tab_idx)

        if saved_log:
            self.txt_log.config(state="normal")
            self.txt_log.delete("1.0", "end")
            self.txt_log.insert("1.0", saved_log + "\n")
            self.txt_log.see("end")
            self.txt_log.config(state="disabled")

        if self.github_username.get():
            self.lbl_user_status.config(
                text=self.tr("status_connected", user=self.github_username.get()),
                foreground="#a6e3a1"
            )
            self._populate_repos_ui(list(self.repos_full_data.values()))
        if self.file_items:
            self._refresh_tree()
        if self.global_search_results:
            self._populate_global_search_results(list(self.global_search_results.values()), len(self.global_search_results))

    def _build_ui(self):
        self.title(self.tr("app_title"))

        # ---------------- ÜST BAŞLIK ÇUBUĞU ----------------
        top_bar = ttk.Frame(self, padding=(16, 8, 16, 4))
        top_bar.pack(fill="x")

        title_box = ttk.Frame(top_bar)
        title_box.pack(side="left")
        ttk.Label(title_box, text=self.tr("header_title"), style="Header.TLabel").pack(anchor="w")
        ttk.Label(title_box, text=self.tr("header_sub"), foreground="#a6adc8", font=("Segoe UI", 9)).pack(anchor="w")

        right_top = ttk.Frame(top_bar)
        right_top.pack(side="right")

        lang_row = ttk.Frame(right_top)
        lang_row.pack(side="top", anchor="e", pady=(0, 3))
        ttk.Label(lang_row, text=self.tr("lbl_lang"), font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 4))
        combo_lang = ttk.Combobox(
            lang_row,
            textvariable=self.lang_display_var,
            values=["🇹🇷 Türkçe", "🇬🇧 English", "🇩🇪 Deutsch"],
            state="readonly",
            width=13
        )
        combo_lang.pack(side="left", padx=(0, 8))
        combo_lang.bind("<<ComboboxSelected>>", self._on_language_changed)

        self.btn_open_web = ttk.Button(
            lang_row,
            text=self.tr("btn_open_last"),
            state="normal" if self.last_published_url else "disabled",
            command=self._open_published_url
        )
        self.btn_open_web.pack(side="left")
        ttk.Label(right_top, text="www.rmasoft.com", foreground="#89b4fa", font=("Segoe UI", 9, "bold")).pack(anchor="e")

        # ---------------- ORTAK HESAP BAĞLANTI ÇUBUĞU ----------------
        auth_bar = ttk.Frame(self, style="Panel.TFrame", padding=(12, 7))
        auth_bar.pack(fill="x", padx=16, pady=(2, 6))

        ttk.Label(auth_bar, text=self.tr("lbl_token"), style="StepTitle.TLabel").pack(side="left", padx=(0, 6))
        self.entry_token = ttk.Entry(auth_bar, textvariable=self.github_token, show="*", width=38)
        self.entry_token.pack(side="left", padx=(0, 5))
        ttk.Button(auth_bar, text=self.tr("btn_show_hide"), command=self._toggle_token_visibility).pack(side="left", padx=(0, 5))
        ttk.Button(auth_bar, text=self.tr("btn_connect"), style="Accent.TButton", command=self._verify_and_save_token).pack(side="left", padx=(0, 5))
        ttk.Button(auth_bar, text=self.tr("btn_clear_token"), style="Danger.TButton", command=self._clear_saved_token).pack(side="left", padx=(0, 10))

        self.lbl_user_status = ttk.Label(auth_bar, text=self.tr("status_disconnected"), style="Panel.TLabel", foreground="#f38ba8")
        self.lbl_user_status.pack(side="right")

        # ---------------- SEKMELİ ANA ALAN ----------------
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 4))

        self.tab_publish = ttk.Frame(self.notebook)
        self.tab_manage = ttk.Frame(self.notebook)
        self.tab_search = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_publish, text=self.tr("tab_publish"))
        self.notebook.add(self.tab_manage, text=self.tr("tab_manage"))
        self.notebook.add(self.tab_search, text=self.tr("tab_search"))

        self._build_publish_tab()
        self._build_manage_tab()
        self._build_search_tab()

        # ---------------- ALT İLERLEME VE CANLI İŞLEM GÜNLÜĞÜ ----------------
        bottom_panel = ttk.Frame(self, padding=(16, 4, 16, 10))
        bottom_panel.pack(fill="x")

        self.progress = ttk.Progressbar(bottom_panel, mode="determinate")
        self.progress.pack(fill="x", pady=(0, 5))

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
        self._log(f"RMA GitHub Publisher v5.5 | Config: {CONFIG_FILE}")

    # ==========================================================================
    # SEKME 1: PROJE YÜKLEME, PROFİLLER, AKILLI DIFF VE ÇOKLU ASSET
    # ==========================================================================
    def _build_publish_tab(self):
        main_container = ttk.Frame(self.tab_publish, padding=(0, 6, 0, 0))
        main_container.pack(fill="both", expand=True)

        left_col = ttk.Frame(main_container)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 8))

        right_col = ttk.Frame(main_container, width=460)
        right_col.pack(side="right", fill="both", padx=(8, 0))
        right_col.pack_propagate(False)

        # ÜST ÇUBUK: Çoklu Proje Profilleri
        prof_panel = ttk.Frame(left_col, style="Panel.TFrame", padding=(10, 7))
        prof_panel.pack(fill="x", pady=(0, 8))

        ttk.Label(prof_panel, text=self.tr("lbl_profile"), style="StepTitle.TLabel").pack(side="left", padx=(0, 6))
        self.combo_profiles = ttk.Combobox(prof_panel, textvariable=self.selected_profile_name, values=list(self.profiles.keys()), width=28)
        self.combo_profiles.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.combo_profiles.bind("<<ComboboxSelected>>", self._apply_selected_profile)

        ttk.Button(prof_panel, text=self.tr("btn_save_profile"), style="Accent.TButton", command=self._save_current_profile).pack(side="left", padx=(0, 4))
        ttk.Button(prof_panel, text=self.tr("btn_del_profile"), style="Danger.TButton", command=self._delete_current_profile).pack(side="right")

        # ADIM 1: Klasör ve Proje Şablonu Seçimi
        step1_panel = ttk.Frame(left_col, style="Panel.TFrame", padding=10)
        step1_panel.pack(fill="x", pady=(0, 8))

        ttk.Label(step1_panel, text=self.tr("step1_title"), style="StepTitle.TLabel").pack(anchor="w")
        ttk.Label(step1_panel, text=self.tr("step1_hint"), style="Hint.TLabel").pack(anchor="w", pady=(1, 5))

        f_row = ttk.Frame(step1_panel, style="Panel.TFrame")
        f_row.pack(fill="x", pady=(0, 6))
        ttk.Entry(f_row, textvariable=self.selected_folder, state="readonly").pack(side="left", fill="x", expand=True, padx=(0, 6))
        ttk.Button(f_row, text=self.tr("btn_select_folder"), style="Accent.TButton", command=self._select_folder).pack(side="right")

        tpl_row = ttk.Frame(step1_panel, style="Panel.TFrame")
        tpl_row.pack(fill="x")
        ttk.Label(tpl_row, text=self.tr("lbl_template"), style="Panel.TLabel").pack(side="left", padx=(0, 6))
        combo_tpl = ttk.Combobox(
            tpl_row,
            textvariable=self.selected_template,
            values=list(PROJECT_TEMPLATES.keys()),
            state="readonly",
            width=18
        )
        combo_tpl.pack(side="left", padx=(0, 12))
        combo_tpl.bind("<<ComboboxSelected>>", lambda e: self._scan_folder())

        ttk.Checkbutton(tpl_row, text=self.tr("chk_gitignore"), variable=self.auto_gitignore_var).pack(side="left")

        # ADIM 2: Dosya Seçim ve Akıllı Diff Tablosu
        step2_panel = ttk.Frame(left_col, style="Panel.TFrame", padding=10)
        step2_panel.pack(fill="both", expand=True)

        header_f = ttk.Frame(step2_panel, style="Panel.TFrame")
        header_f.pack(fill="x", pady=(0, 4))
        ttk.Label(header_f, text=self.tr("step2_title"), style="StepTitle.TLabel").pack(side="left")
        self.lbl_file_count = ttk.Label(header_f, text="0 / 0", style="Panel.TLabel", foreground="#a6e3a1")
        self.lbl_file_count.pack(side="right")

        btn_bar = ttk.Frame(step2_panel, style="Panel.TFrame")
        btn_bar.pack(fill="x", pady=(2, 6))
        ttk.Button(btn_bar, text=self.tr("btn_select_all"), command=lambda: self._toggle_all_files(True)).pack(side="left", padx=(0, 4))
        ttk.Button(btn_bar, text=self.tr("btn_select_changed"), style="Download.TButton", command=self._select_only_changed_files).pack(side="left", padx=(0, 4))
        ttk.Button(btn_bar, text=self.tr("btn_clear_sel"), command=lambda: self._toggle_all_files(False)).pack(side="left", padx=(0, 4))
        ttk.Button(btn_bar, text=self.tr("btn_diff_check"), style="Accent.TButton", command=self._run_remote_diff_check).pack(side="right")

        tree_frame = ttk.Frame(step2_panel, style="Panel.TFrame")
        tree_frame.pack(fill="both", expand=True)

        columns = ("secim", "diff", "klasor", "dosya", "boyut")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("secim", text=self.tr("col_sel"))
        self.tree.heading("diff", text=self.tr("col_diff"))
        self.tree.heading("klasor", text=self.tr("col_folder"))
        self.tree.heading("dosya", text=self.tr("col_file"))
        self.tree.heading("boyut", text=self.tr("col_size"))

        self.tree.column("secim", width=75, anchor="center")
        self.tree.column("diff", width=95, anchor="center")
        self.tree.column("klasor", width=165, anchor="w")
        self.tree.column("dosya", width=195, anchor="w")
        self.tree.column("boyut", width=75, anchor="e")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", self._on_tree_double_click)
        self.tree.bind("<space>", self._on_tree_double_click)

        # SAĞ SÜTUN - ADIM 3: Depo, Lisans ve Tam Eşitleme
        step3_panel = ttk.Frame(right_col, style="Panel.TFrame", padding=10)
        step3_panel.pack(fill="x", pady=(0, 8))

        ttk.Label(step3_panel, text=self.tr("step3_title"), style="StepTitle.TLabel").pack(anchor="w", pady=(0, 4))

        repo_mode_row = ttk.Frame(step3_panel, style="Panel.TFrame")
        repo_mode_row.pack(fill="x", pady=(0, 4))
        ttk.Checkbutton(
            repo_mode_row,
            text=self.tr("chk_new_repo"),
            variable=self.create_new_repo,
            command=self._toggle_repo_mode
        ).pack(side="left")

        self.chk_private = ttk.Checkbutton(
            repo_mode_row,
            text=self.tr("chk_private"),
            variable=self.is_private,
            state="disabled"
        )
        self.chk_private.pack(side="right")

        r_name_row = ttk.Frame(step3_panel, style="Panel.TFrame")
        r_name_row.pack(fill="x", pady=(0, 4))
        ttk.Label(r_name_row, text=self.tr("lbl_repo_name"), style="Panel.TLabel", width=15).pack(side="left")
        self.combo_repo = ttk.Combobox(r_name_row, textvariable=self.repo_name)
        self.combo_repo.pack(side="left", fill="x", expand=True)
        self.combo_repo.bind("<<ComboboxSelected>>", lambda e: self._run_remote_diff_check())

        r_desc_row = ttk.Frame(step3_panel, style="Panel.TFrame")
        r_desc_row.pack(fill="x", pady=(0, 4))
        ttk.Label(r_desc_row, text=self.tr("lbl_repo_desc"), style="Panel.TLabel", width=15).pack(side="left")
        ttk.Entry(r_desc_row, textvariable=self.repo_desc).pack(side="left", fill="x", expand=True)

        lic_row = ttk.Frame(step3_panel, style="Panel.TFrame")
        lic_row.pack(fill="x", pady=(0, 4))
        ttk.Label(lic_row, text=self.tr("lbl_license"), style="Panel.TLabel", width=15).pack(side="left")
        ttk.Combobox(
            lic_row,
            textvariable=self.selected_license,
            values=["Yok", "MIT", "Apache-2.0", "GPL-3.0"],
            state="readonly",
            width=16
        ).pack(side="left")

        ttk.Checkbutton(step3_panel, text=self.tr("chk_readme"), variable=self.auto_readme_var).pack(anchor="w")
        ttk.Checkbutton(step3_panel, text=self.tr("chk_mirror"), variable=self.mirror_sync_var).pack(anchor="w")

        # ADIM 4: Sürüm (Release) ve Çoklu Paket Ekleme
        step4_panel = ttk.Frame(right_col, style="Panel.TFrame", padding=10)
        step4_panel.pack(fill="both", expand=True, pady=(0, 8))

        ttk.Label(step4_panel, text=self.tr("step4_title"), style="StepTitle.TLabel").pack(anchor="w")
        ttk.Checkbutton(step4_panel, text=self.tr("chk_release"), variable=self.create_release_var).pack(anchor="w", pady=(3, 4))

        tag_row = ttk.Frame(step4_panel, style="Panel.TFrame")
        tag_row.pack(fill="x", pady=(0, 5))
        ttk.Label(tag_row, text=self.tr("lbl_tag"), style="Panel.TLabel").pack(side="left", padx=(0, 5))
        ttk.Entry(tag_row, textvariable=self.release_tag, width=11).pack(side="left", padx=(0, 5))
        ttk.Button(tag_row, text=self.tr("btn_patch"), command=lambda: self._bump_version("patch")).pack(side="left", padx=(0, 3))
        ttk.Button(tag_row, text=self.tr("btn_minor"), command=lambda: self._bump_version("minor")).pack(side="left")

        t_title_row = ttk.Frame(step4_panel, style="Panel.TFrame")
        t_title_row.pack(fill="x", pady=(0, 5))
        ttk.Label(t_title_row, text=self.tr("lbl_rel_title"), style="Panel.TLabel", width=14).pack(side="left")
        ttk.Entry(t_title_row, textvariable=self.release_title).pack(side="left", fill="x", expand=True)

        ttk.Checkbutton(step4_panel, text=self.tr("chk_auto_zip"), variable=self.auto_zip_asset_var).pack(anchor="w", pady=(0, 4))

        asset_row = ttk.Frame(step4_panel, style="Panel.TFrame")
        asset_row.pack(fill="x", pady=(0, 4))
        ttk.Button(asset_row, text=self.tr("btn_add_assets"), command=self._select_multiple_extra_assets).pack(side="left", padx=(0, 4))
        ttk.Button(asset_row, text=self.tr("btn_clear_assets"), command=self._clear_extra_assets).pack(side="right")

        self._update_extra_assets_label()
        ttk.Label(step4_panel, textvariable=self.extra_assets_summary, style="Hint.TLabel").pack(anchor="w", pady=(0, 4))

        ttk.Label(step4_panel, text=self.tr("lbl_rel_notes"), style="Panel.TLabel").pack(anchor="w", pady=(2, 2))
        self.txt_release_notes = tk.Text(
            step4_panel,
            height=4,
            bg="#11111b",
            fg="#cdd6f4",
            insertbackground="white",
            font=("Segoe UI", 9),
            relief="flat",
            padx=8,
            pady=5
        )
        self.txt_release_notes.insert("1.0", "• v1.0.0")
        self.txt_release_notes.pack(fill="both", expand=True)

        self.btn_publish = ttk.Button(
            right_col,
            text=self.tr("btn_publish"),
            style="Success.TButton",
            command=self._start_publish_thread
        )
        self.btn_publish.pack(fill="x")

    # ==========================================================================
    # SEKME 2: PAYLAŞIMLARIM, DOSYA ÖNİZLEME, SÜRÜM ASSET YÖNETİMİ & İSTATİSTİKLER
    # ==========================================================================
    def _build_manage_tab(self):
        manage_container = ttk.Frame(self.tab_manage, padding=(0, 6, 0, 0))
        manage_container.pack(fill="both", expand=True)

        repo_list_panel = ttk.Frame(manage_container, style="Panel.TFrame", padding=10)
        repo_list_panel.pack(side="left", fill="both", expand=True, padx=(0, 8))

        top_m = ttk.Frame(repo_list_panel, style="Panel.TFrame")
        top_m.pack(fill="x", pady=(0, 5))
        ttk.Label(top_m, text=self.tr("manage_repos_title"), style="StepTitle.TLabel").pack(side="left")
        self.lbl_repo_total = ttk.Label(top_m, text="0", style="Panel.TLabel", foreground="#a6e3a1")
        self.lbl_repo_total.pack(side="right")

        bar_m = ttk.Frame(repo_list_panel, style="Panel.TFrame")
        bar_m.pack(fill="x", pady=(0, 6))
        ttk.Button(bar_m, text=self.tr("btn_refresh"), style="Accent.TButton", command=self._refresh_repositories_list).pack(side="left", padx=(0, 4))
        ttk.Button(bar_m, text=self.tr("btn_zip_dl"), style="Download.TButton", command=self._download_selected_own_repo_zip).pack(side="left", padx=(0, 4))
        ttk.Button(bar_m, text=self.tr("btn_open_web"), command=self._open_selected_repo_in_browser).pack(side="left", padx=(0, 4))
        ttk.Button(bar_m, text=self.tr("btn_del_repo"), style="Danger.TButton", command=self._delete_selected_repo).pack(side="right")

        tree_m_frame = ttk.Frame(repo_list_panel, style="Panel.TFrame")
        tree_m_frame.pack(fill="both", expand=True)

        cols_m = ("ad", "gorunurluk", "guncelleme", "aciklama")
        self.tree_repos = ttk.Treeview(tree_m_frame, columns=cols_m, show="headings", selectmode="browse")
        self.tree_repos.heading("ad", text=self.tr("col_r_name"))
        self.tree_repos.heading("gorunurluk", text=self.tr("col_r_vis"))
        self.tree_repos.heading("guncelleme", text=self.tr("col_r_upd"))
        self.tree_repos.heading("aciklama", text=self.tr("col_r_desc"))

        self.tree_repos.column("ad", width=175, anchor="w")
        self.tree_repos.column("gorunurluk", width=95, anchor="center")
        self.tree_repos.column("guncelleme", width=110, anchor="center")
        self.tree_repos.column("aciklama", width=210, anchor="w")

        sb_m = ttk.Scrollbar(tree_m_frame, orient="vertical", command=self.tree_repos.yview)
        self.tree_repos.configure(yscrollcommand=sb_m.set)
        self.tree_repos.pack(side="left", fill="both", expand=True)
        sb_m.pack(side="right", fill="y")

        self.tree_repos.bind("<<TreeviewSelect>>", self._on_repo_selected_in_manager)

        right_manage_panel = ttk.Frame(manage_container, style="Panel.TFrame", padding=10, width=520)
        right_manage_panel.pack(side="right", fill="both", padx=(8, 0))
        right_manage_panel.pack_propagate(False)

        self.lbl_selected_repo_header = ttk.Label(right_manage_panel, text="—", style="StepTitle.TLabel")
        self.lbl_selected_repo_header.pack(anchor="w", pady=(0, 5))

        sub_nb = ttk.Notebook(right_manage_panel)
        sub_nb.pack(fill="both", expand=True)

        tab_files = ttk.Frame(sub_nb, style="Panel.TFrame", padding=8)
        tab_rels = ttk.Frame(sub_nb, style="Panel.TFrame", padding=8)
        tab_stats = ttk.Frame(sub_nb, style="Panel.TFrame", padding=8)

        sub_nb.add(tab_files, text=self.tr("subtab_files"))
        sub_nb.add(tab_rels, text=self.tr("subtab_rels"))
        sub_nb.add(tab_stats, text=self.tr("subtab_stats"))

        # --- Alt Sekme A: Depo İçi Dosya Önizleme ve Silme ---
        f_top_row = ttk.Frame(tab_files, style="Panel.TFrame")
        f_top_row.pack(fill="x", pady=(0, 6))
        ttk.Button(f_top_row, text=self.tr("btn_preview"), style="Accent.TButton", command=self._preview_selected_remote_file).pack(side="left")
        ttk.Button(f_top_row, text=self.tr("btn_del_item"), style="Danger.TButton", command=self._delete_selected_remote_item).pack(side="right")

        tree_rf_frame = ttk.Frame(tab_files, style="Panel.TFrame")
        tree_rf_frame.pack(fill="both", expand=True)

        cols_rf = ("tur", "yol", "boyut")
        self.tree_remote_files = ttk.Treeview(tree_rf_frame, columns=cols_rf, show="headings", selectmode="browse")
        self.tree_remote_files.heading("tur", text=self.tr("col_rf_type"))
        self.tree_remote_files.heading("yol", text=self.tr("col_rf_path"))
        self.tree_remote_files.heading("boyut", text=self.tr("col_rf_size"))

        self.tree_remote_files.column("tur", width=75, anchor="center")
        self.tree_remote_files.column("yol", width=310, anchor="w")
        self.tree_remote_files.column("boyut", width=75, anchor="e")

        sb_rf = ttk.Scrollbar(tree_rf_frame, orient="vertical", command=self.tree_remote_files.yview)
        self.tree_remote_files.configure(yscrollcommand=sb_rf.set)
        self.tree_remote_files.pack(side="left", fill="both", expand=True)
        sb_rf.pack(side="right", fill="y")
        self.tree_remote_files.bind("<Double-1>", lambda e: self._preview_selected_remote_file())

        # --- Alt Sekme B: Sürüm ve Asset Yönetimi ---
        r_top_row = ttk.Frame(tab_rels, style="Panel.TFrame")
        r_top_row.pack(fill="x", pady=(0, 5))
        ttk.Button(r_top_row, text=self.tr("btn_del_rel"), style="Danger.TButton", command=self._delete_selected_release).pack(side="right")

        tree_r_frame = ttk.Frame(tab_rels, style="Panel.TFrame")
        tree_r_frame.pack(fill="both", expand=True, pady=(0, 8))

        cols_r = ("etiket", "baslik", "tarih")
        self.tree_releases = ttk.Treeview(tree_r_frame, columns=cols_r, show="headings", selectmode="browse", height=6)
        self.tree_releases.heading("etiket", text="Tag")
        self.tree_releases.heading("baslik", text=self.tr("lbl_rel_title"))
        self.tree_releases.heading("tarih", text=self.tr("col_r_upd"))

        self.tree_releases.column("etiket", width=85, anchor="center")
        self.tree_releases.column("baslik", width=265, anchor="w")
        self.tree_releases.column("tarih", width=95, anchor="center")

        sb_r = ttk.Scrollbar(tree_r_frame, orient="vertical", command=self.tree_releases.yview)
        self.tree_releases.configure(yscrollcommand=sb_r.set)
        self.tree_releases.pack(side="left", fill="both", expand=True)
        sb_r.pack(side="right", fill="y")
        self.tree_releases.bind("<<TreeviewSelect>>", self._on_release_selected_for_assets)

        asset_bar = ttk.Frame(tab_rels, style="Panel.TFrame")
        asset_bar.pack(fill="x", pady=(0, 4))
        ttk.Label(asset_bar, text="Release Assets (EXE / ZIP):", style="StepTitle.TLabel").pack(side="left")
        ttk.Button(asset_bar, text=self.tr("btn_del_rel_asset"), style="Danger.TButton", command=self._delete_selected_release_asset).pack(side="right")
        ttk.Button(asset_bar, text=self.tr("btn_add_rel_asset"), style="Accent.TButton", command=self._upload_asset_to_existing_release).pack(side="right", padx=(0, 5))

        tree_a_frame = ttk.Frame(tab_rels, style="Panel.TFrame")
        tree_a_frame.pack(fill="both", expand=True)

        cols_a = ("dosya", "boyut", "indirme")
        self.tree_rel_assets = ttk.Treeview(tree_a_frame, columns=cols_a, show="headings", selectmode="browse", height=5)
        self.tree_rel_assets.heading("dosya", text=self.tr("col_file"))
        self.tree_rel_assets.heading("boyut", text=self.tr("col_size"))
        self.tree_rel_assets.heading("indirme", text="Downloads")

        self.tree_rel_assets.column("dosya", width=265, anchor="w")
        self.tree_rel_assets.column("boyut", width=85, anchor="e")
        self.tree_rel_assets.column("indirme", width=95, anchor="center")

        sb_a = ttk.Scrollbar(tree_a_frame, orient="vertical", command=self.tree_rel_assets.yview)
        self.tree_rel_assets.configure(yscrollcommand=sb_a.set)
        self.tree_rel_assets.pack(side="left", fill="both", expand=True)
        sb_a.pack(side="right", fill="y")

        # --- Alt Sekme C: GitHub Trafik & İndirme İstatistikleri ---
        st_top = ttk.Frame(tab_stats, style="Panel.TFrame")
        st_top.pack(fill="x", pady=(0, 8))
        ttk.Button(st_top, text=self.tr("stats_refresh"), style="Accent.TButton", command=self._fetch_repo_statistics).pack(side="right")

        cards_grid = ttk.Frame(tab_stats, style="Panel.TFrame")
        cards_grid.pack(fill="x", pady=(0, 8))

        self.lbl_stat_views = self._create_stat_card(cards_grid, 0, 0, self.tr("stat_views"))
        self.lbl_stat_uniques = self._create_stat_card(cards_grid, 0, 1, self.tr("stat_uniques"))
        self.lbl_stat_clones = self._create_stat_card(cards_grid, 1, 0, self.tr("stat_clones"))
        self.lbl_stat_downloads = self._create_stat_card(cards_grid, 1, 1, self.tr("stat_downloads"))
        cards_grid.columnconfigure(0, weight=1)
        cards_grid.columnconfigure(1, weight=1)

        self.txt_stats_detail = tk.Text(
            tab_stats,
            height=9,
            bg="#11111b",
            fg="#cdd6f4",
            font=("Consolas", 9),
            relief="flat",
            state="disabled",
            padx=8,
            pady=8
        )
        self.txt_stats_detail.pack(fill="both", expand=True)

    def _create_stat_card(self, parent, row, col, label_text):
        card = ttk.Frame(parent, style="Card.TFrame", padding=10)
        card.grid(row=row, column=col, sticky="nsew", padx=4, pady=4)
        val_lbl = ttk.Label(card, text="—", style="StatNum.TLabel")
        val_lbl.pack(anchor="w")
        ttk.Label(card, text=label_text, style="StatLbl.TLabel").pack(anchor="w")
        return val_lbl

    # ==========================================================================
    # SEKME 3: GITHUB GLOBAL ARAMA, TEK TIKLA ÇATALLAMA (FORK) VE ZIP İNDİRME
    # ==========================================================================
    def _build_search_tab(self):
        search_container = ttk.Frame(self.tab_search, padding=(0, 6, 0, 0))
        search_container.pack(fill="both", expand=True)

        search_top = ttk.Frame(search_container, style="Panel.TFrame", padding=12)
        search_top.pack(fill="x", pady=(0, 8))

        ttk.Label(search_top, text=self.tr("search_title"), style="StepTitle.TLabel").pack(anchor="w")
        ttk.Label(search_top, text=self.tr("search_hint"), style="Hint.TLabel").pack(anchor="w", pady=(2, 8))

        s_row = ttk.Frame(search_top, style="Panel.TFrame")
        s_row.pack(fill="x")

        ttk.Label(s_row, text=self.tr("lbl_search_q"), style="Panel.TLabel").pack(side="left", padx=(0, 6))
        entry_search = ttk.Entry(s_row, textvariable=self.global_search_query, width=36)
        entry_search.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry_search.bind("<Return>", lambda e: self._start_global_search())

        ttk.Label(s_row, text=self.tr("lbl_sort"), style="Panel.TLabel").pack(side="left", padx=(0, 4))
        ttk.Combobox(
            s_row,
            textvariable=self.global_search_sort,
            values=["stars", "updated", "forks"],
            state="readonly",
            width=10
        ).pack(side="left", padx=(0, 8))

        self.btn_global_search = ttk.Button(s_row, text=self.tr("btn_search"), style="Accent.TButton", command=self._start_global_search)
        self.btn_global_search.pack(side="left", padx=(0, 5))

        self.btn_fork_global = ttk.Button(s_row, text=self.tr("btn_fork_global"), style="Success.TButton", command=self._fork_selected_global_repo)
        self.btn_fork_global.pack(side="left", padx=(0, 5))

        ttk.Button(s_row, text=self.tr("btn_dl_global"), style="Download.TButton", command=self._download_selected_global_repo_zip).pack(side="left", padx=(0, 5))
        ttk.Button(s_row, text=self.tr("btn_open_web"), command=self._open_selected_global_repo).pack(side="right")

        results_panel = ttk.Frame(search_container, style="Panel.TFrame", padding=12)
        results_panel.pack(fill="both", expand=True)

        r_head = ttk.Frame(results_panel, style="Panel.TFrame")
        r_head.pack(fill="x", pady=(0, 6))
        self.lbl_search_count = ttk.Label(r_head, text="", style="Panel.TLabel", foreground="#a6e3a1")
        self.lbl_search_count.pack(side="right")

        tree_s_frame = ttk.Frame(results_panel, style="Panel.TFrame")
        tree_s_frame.pack(fill="both", expand=True)

        cols_s = ("tam_ad", "yildiz", "dil", "guncelleme", "aciklama")
        self.tree_global = ttk.Treeview(tree_s_frame, columns=cols_s, show="headings", selectmode="browse")
        self.tree_global.heading("tam_ad", text=self.tr("col_g_name"))
        self.tree_global.heading("yildiz", text=self.tr("col_g_stars"))
        self.tree_global.heading("dil", text=self.tr("col_g_lang"))
        self.tree_global.heading("guncelleme", text=self.tr("col_g_upd"))
        self.tree_global.heading("aciklama", text=self.tr("col_g_desc"))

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
    # YARDIMCI FONKSİYONLAR & ÇOKLU ASSET SEÇİMİ
    # ==========================================================================
    def _log(self, text):
        if not hasattr(self, "txt_log"):
            return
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

    def _update_extra_assets_label(self):
        if not self.extra_assets_list:
            self.extra_assets_summary.set("0")
        else:
            names = ", ".join(os.path.basename(x) for x in self.extra_assets_list)
            self.extra_assets_summary.set(f"{len(self.extra_assets_list)}: {names}")

    def _select_multiple_extra_assets(self):
        files = filedialog.askopenfilenames(
            title=self.tr("dlg_select_asset"),
            filetypes=[("Files", "*.exe *.zip *.rar *.msi *.apk *.dmg *.pdf"), ("All", "*.*")]
        )
        if files:
            for f in files:
                if f not in self.extra_assets_list:
                    self.extra_assets_list.append(f)
            self._update_extra_assets_label()

    def _clear_extra_assets(self):
        self.extra_assets_list.clear()
        self._update_extra_assets_label()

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
            self.release_title.set(new_tag)
        except ValueError:
            self.release_tag.set("v1.0.1")
            self.release_title.set("v1.0.1")

    @staticmethod
    def _slugify_repo_name(name):
        tr_map = str.maketrans("çğıöşüÇĞİÖŞÜ ", "cgiosucgiosu-")
        cleaned = name.translate(tr_map).lower()
        return "".join(c for c in cleaned if c.isalnum() or c in ("-", "_", "."))

    @staticmethod
    def _compute_git_blob_sha(data_bytes):
        header = f"blob {len(data_bytes)}\0".encode("utf-8")
        return hashlib.sha1(header + data_bytes).hexdigest()

    # ==========================================================================
    # YAPILANDIRMA VE ÇOKLU PROJE PROFİLLERİ YÖNETİMİ
    # ==========================================================================
    def _ensure_user_config_dir(self):
        os.makedirs(USER_CONFIG_DIR, exist_ok=True)
        if os.path.exists(LEGACY_LOCAL_CONFIG) and LEGACY_LOCAL_CONFIG != os.path.abspath(CONFIG_FILE):
            try:
                if not os.path.exists(CONFIG_FILE):
                    with open(LEGACY_LOCAL_CONFIG, "r", encoding="utf-8") as src:
                        legacy_data = json.load(src)
                    with open(CONFIG_FILE, "w", encoding="utf-8") as dst:
                        json.dump(legacy_data, dst, indent=2)
                os.remove(LEGACY_LOCAL_CONFIG)
            except Exception:
                pass

    def _load_config_raw(self):
        self._ensure_user_config_dir()
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.github_token.set(data.get("token", ""))
                    self.current_lang = data.get("lang", "tr")
                    lang_map = {"tr": "🇹🇷 Türkçe", "en": "🇬🇧 English", "de": "🇩🇪 Deutsch"}
                    self.lang_display_var.set(lang_map.get(self.current_lang, "🇹🇷 Türkçe"))
                    self.profiles = data.get("profiles", {})
            except Exception:
                pass

    def _save_config(self):
        try:
            self._ensure_user_config_dir()
            payload = {
                "token": self.github_token.get().strip(),
                "lang": self.current_lang,
                "profiles": self.profiles
            }
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self._log(str(e))

    def _save_current_profile(self):
        default_name = self.selected_profile_name.get().strip() or self.repo_name.get().strip() or "Project"
        prof_name = simpledialog.askstring(self.tr("dlg_prof_title"), self.tr("dlg_prof_prompt"), initialvalue=default_name)
        if not prof_name:
            return
        prof_name = prof_name.strip()
        self.profiles[prof_name] = {
            "folder": self.selected_folder.get(),
            "repo_name": self.repo_name.get(),
            "repo_desc": self.repo_desc.get(),
            "template": self.selected_template.get(),
            "license": self.selected_license.get(),
            "auto_gitignore": self.auto_gitignore_var.get(),
            "auto_readme": self.auto_readme_var.get(),
            "mirror_sync": self.mirror_sync_var.get(),
            "release_tag": self.release_tag.get()
        }
        self._save_config()
        self.combo_profiles["values"] = list(self.profiles.keys())
        self.selected_profile_name.set(prof_name)
        self._log(self.tr("log_prof_saved", name=prof_name))

    def _apply_selected_profile(self, event=None):
        prof_name = self.selected_profile_name.get()
        if prof_name not in self.profiles:
            return
        p = self.profiles[prof_name]
        self.selected_folder.set(p.get("folder", ""))
        self.repo_name.set(p.get("repo_name", ""))
        self.repo_desc.set(p.get("repo_desc", ""))
        self.selected_template.set(p.get("template", "Genel (Tümü)"))
        self.selected_license.set(p.get("license", "Yok"))
        self.auto_gitignore_var.set(p.get("auto_gitignore", True))
        self.auto_readme_var.set(p.get("auto_readme", True))
        self.mirror_sync_var.set(p.get("mirror_sync", False))
        self.release_tag.set(p.get("release_tag", "v1.0.0"))
        self.create_new_repo.set(False)
        self._toggle_repo_mode()
        self.repo_name.set(p.get("repo_name", ""))
        if os.path.isdir(self.selected_folder.get()):
            self._scan_folder()
            self._run_remote_diff_check()
        self._log(self.tr("log_prof_loaded", name=prof_name))

    def _delete_current_profile(self):
        prof_name = self.selected_profile_name.get()
        if prof_name in self.profiles:
            del self.profiles[prof_name]
            self._save_config()
            self.combo_profiles["values"] = list(self.profiles.keys())
            self.selected_profile_name.set("")
            self._log(self.tr("log_prof_deleted", name=prof_name))

    def _clear_saved_token(self):
        if not messagebox.askyesno(self.tr("dlg_confirm"), self.tr("msg_clear_token", path=CONFIG_FILE)):
            return
        self.github_token.set("")
        self.github_username.set("")
        self.lbl_user_status.config(text=self.tr("status_disconnected"), foreground="#f38ba8")
        self._save_config()
        self._log(self.tr("log_token_cleared"))

    # ==========================================================================
    # GITHUB API BAĞLANTI & AKILLI DIFF KARŞILAŞTIRMA MOTORU
    # ==========================================================================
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
                messagebox.showwarning(self.tr("dlg_warn"), self.tr("msg_enter_token"))
            return

        def worker():
            try:
                self.after(0, lambda: self._log(self.tr("log_connecting")))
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
                    self.after(0, lambda: self._on_auth_fail(f"HTTP {resp.status_code}", silent))
            except Exception as e:
                self.after(0, lambda: self._on_auth_fail(str(e), silent))

        threading.Thread(target=worker, daemon=True).start()

    def _on_auth_success(self, username, repos_json):
        self.lbl_user_status.config(text=self.tr("status_connected", user=username), foreground="#a6e3a1")
        self._populate_repos_ui(repos_json)
        self._log(self.tr("log_connected", user=username, count=len(repos_json)))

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
            vis = "🔒 Private" if r.get("private") else "🌍 Public"
            updated = (r.get("updated_at") or "")[:10]
            desc = r.get("description") or "-"
            self.tree_repos.insert("", "end", iid=name, values=(name, vis, updated, desc))

        self.lbl_repo_total.config(text=f"{len(repos_json)}")

    def _on_auth_fail(self, err, silent):
        self.lbl_user_status.config(text=self.tr("status_error"), foreground="#f38ba8")
        self._log(self.tr("log_conn_err", err=err))
        if not silent:
            messagebox.showerror(self.tr("dlg_error"), str(err))

    def _toggle_repo_mode(self):
        if self.create_new_repo.get():
            self.chk_private.config(state="normal")
            if self.selected_folder.get():
                self.repo_name.set(self._slugify_repo_name(os.path.basename(self.selected_folder.get())))
        else:
            self.chk_private.config(state="disabled")
            if self.repos_list and not self.repo_name.get():
                self.combo_repo.set(self.repos_list[0])

    def _run_remote_diff_check(self):
        username = self.github_username.get().strip()
        repo = self._slugify_repo_name(self.repo_name.get().strip())
        if not username or not repo or self.create_new_repo.get() or not self.file_items:
            return

        def worker():
            try:
                repo_resp = requests.get(f"https://api.github.com/repos/{username}/{repo}", headers=self._get_headers(), timeout=10)
                if repo_resp.status_code != 200:
                    return
                branch = repo_resp.json().get("default_branch") or "main"
                tree_resp = requests.get(
                    f"https://api.github.com/repos/{username}/{repo}/git/trees/{branch}?recursive=1",
                    headers=self._get_headers(),
                    timeout=12
                )
                if tree_resp.status_code != 200:
                    return

                remote_map = {}
                for entry in tree_resp.json().get("tree", []):
                    if entry.get("type") == "blob":
                        remote_map[entry["path"]] = entry["sha"]

                self.remote_blob_shas = remote_map
                new_cnt, mod_cnt, same_cnt = 0, 0, 0
                for rel_path, info in self.file_items.items():
                    if rel_path not in remote_map:
                        info["diff_status"] = "new"
                        new_cnt += 1
                    elif remote_map[rel_path] != info["local_sha"]:
                        info["diff_status"] = "modified"
                        mod_cnt += 1
                    else:
                        info["diff_status"] = "unchanged"
                        same_cnt += 1

                self.after(0, self._refresh_tree)
                self.after(0, lambda: self._log(
                    self.tr("log_diff_done", repo=repo, new=new_cnt, mod=mod_cnt, same=same_cnt)
                ))
            except Exception as e:
                self.after(0, lambda: self._log(self.tr("log_diff_warn", err=e)))

        threading.Thread(target=worker, daemon=True).start()

    def _select_only_changed_files(self):
        if not self.file_items:
            return
        if not self.remote_blob_shas:
            self._run_remote_diff_check()
        count = 0
        for info in self.file_items.values():
            is_changed = info.get("diff_status") in ("new", "modified", "local")
            info["checked"] = is_changed
            if is_changed:
                count += 1
        self._refresh_tree()
        self._log(self.tr("log_smart_sel", count=count))

    # ==========================================================================
    # KLASÖR TARAMA (ŞABLON FİLTRELİ + SHA-1 HESAPLAMALI)
    # ==========================================================================
    def _select_folder(self):
        folder = filedialog.askdirectory(title=self.tr("step1_title"))
        if folder:
            self.selected_folder.set(folder)
            if self.create_new_repo.get() or not self.repo_name.get():
                self.repo_name.set(self._slugify_repo_name(os.path.basename(folder)))
            self._scan_folder()
            self._run_remote_diff_check()

    def _scan_folder(self):
        base_dir = self.selected_folder.get()
        if not base_dir or not os.path.isdir(base_dir):
            return

        tpl_name = self.selected_template.get()
        tpl = PROJECT_TEMPLATES.get(tpl_name, PROJECT_TEMPLATES["Genel (Tümü)"])
        ignore_dirs = tpl["ignore_dirs"]
        ignore_exts = tpl["ignore_exts"]

        self.file_items.clear()
        found_folders = set()

        for root, dirs, files in os.walk(base_dir):
            dirs[:] = [d for d in dirs if d not in ignore_dirs]
            for d in dirs:
                rel_dir = os.path.relpath(os.path.join(root, d), base_dir).replace("\\", "/")
                found_folders.add(rel_dir)

            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in ignore_exts or file == CONFIG_FILENAME:
                    continue

                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, base_dir).replace("\\", "/")
                with open(abs_path, "rb") as f:
                    raw_data = f.read()

                self.file_items[rel_path] = {
                    "abs_path": abs_path,
                    "checked": True,
                    "size": len(raw_data),
                    "local_sha": self._compute_git_blob_sha(raw_data),
                    "diff_status": "local"
                }

        self.subfolder_count = len(found_folders)
        self._refresh_tree()
        self._log(self.tr("log_scanning", tpl=tpl_name, folders=self.subfolder_count, files=len(self.file_items)))

    def _refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        selected_count = 0
        total_size = 0
        diff_labels = {
            "new": self.tr("diff_new"),
            "modified": self.tr("diff_mod"),
            "unchanged": self.tr("diff_same"),
            "local": self.tr("diff_local")
        }

        for rel_path, info in sorted(self.file_items.items()):
            mark = "✔" if info["checked"] else "—"
            if info["checked"]:
                selected_count += 1
                total_size += info["size"]

            folder_part = os.path.dirname(rel_path)
            display_folder = f"📁 {folder_part}" if folder_part else "(Root)"
            file_part = os.path.basename(rel_path)
            size_str = self._format_size(info["size"])
            diff_str = diff_labels.get(info.get("diff_status", "local"), "•")

            self.tree.insert("", "end", iid=rel_path, values=(mark, diff_str, display_folder, file_part, size_str))

        self.lbl_file_count.config(
            text=f"{self.subfolder_count} | {selected_count}/{len(self.file_items)} ({self._format_size(total_size)})"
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
    # YÜKLEME, LİSANS, .GITIGNORE, MIRROR SYNC VE ÇOKLU RELEASE ASSET MOTORU
    # ==========================================================================
    def _start_publish_thread(self):
        token = self.github_token.get().strip()
        username = self.github_username.get().strip()
        repo = self._slugify_repo_name(self.repo_name.get().strip())
        self.repo_name.set(repo)
        selected_files = [k for k, v in self.file_items.items() if v["checked"]]

        if not token or not username:
            messagebox.showwarning(self.tr("dlg_warn"), self.tr("msg_enter_token"))
            return
        if not repo:
            messagebox.showwarning(self.tr("dlg_warn"), self.tr("msg_enter_repo"))
            return
        if not selected_files and not self.mirror_sync_var.get():
            messagebox.showwarning(self.tr("dlg_warn"), self.tr("msg_select_files"))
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
            raise Exception(f"Blob error: {resp.json().get('message', resp.text)}")
        return resp.json()["sha"]

    def _ensure_repo_initialized(self, username, repo):
        headers = self._get_headers()
        repo_url = f"https://api.github.com/repos/{username}/{repo}"
        r_info = requests.get(repo_url, headers=headers, timeout=10)
        if r_info.status_code != 200:
            raise Exception(f"HTTP {r_info.status_code}: {r_info.json().get('message', r_info.text)}")

        default_branch = r_info.json().get("default_branch") or "main"
        ref_url = f"https://api.github.com/repos/{username}/{repo}/git/ref/heads/{default_branch}"
        r_ref = requests.get(ref_url, headers=headers, timeout=10)

        if r_ref.status_code in (404, 409):
            init_url = f"https://api.github.com/repos/{username}/{repo}/contents/.gitkeep"
            requests.put(
                init_url,
                headers=headers,
                json={"message": "Initialize repository", "content": ""},
                timeout=15
            )
            r_info = requests.get(repo_url, headers=headers, timeout=10)
            default_branch = r_info.json().get("default_branch") or "main"
            ref_url = f"https://api.github.com/repos/{username}/{repo}/git/ref/heads/{default_branch}"
            r_ref = requests.get(ref_url, headers=headers, timeout=10)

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
                timeout=90
            )
        if resp.status_code not in (200, 201):
            raise Exception(f"Asset ({asset_name}): {resp.text}")

    def _publish_process(self, username, repo, selected_files):
        headers = self._get_headers()
        temp_zip_path = None

        try:
            # 1. Yeni Depo Oluşturma
            if self.create_new_repo.get():
                self.after(0, lambda: self._log(self.tr("log_creating_repo", repo=repo)))
                desc = self.repo_desc.get().strip() or f"{repo} - RMA Soft (www.rmasoft.com)"
                r_create = requests.post(
                    "https://api.github.com/user/repos",
                    headers=headers,
                    json={"name": repo, "description": desc, "private": self.is_private.get(), "auto_init": True},
                    timeout=15
                )
                if r_create.status_code not in (201, 422):
                    raise Exception(r_create.json().get("message", r_create.text))

            default_branch, parent_commit_sha, base_tree_sha = self._ensure_repo_initialized(username, repo)

            remote_tree_resp = requests.get(
                f"https://api.github.com/repos/{username}/{repo}/git/trees/{default_branch}?recursive=1",
                headers=headers,
                timeout=12
            )
            remote_blobs = {}
            if remote_tree_resp.status_code == 200:
                for item in remote_tree_resp.json().get("tree", []):
                    if item.get("type") == "blob":
                        remote_blobs[item["path"]] = item["sha"]

            # 2. Seçili Dosyaları Hazırla
            total = max(1, len(selected_files))
            tag = self.release_tag.get().strip() or "v1.0.0"
            tree_entries = []
            uploaded_new_count = 0

            for idx, rel_path in enumerate(selected_files, start=1):
                info = self.file_items[rel_path]
                if remote_blobs.get(rel_path) == info["local_sha"]:
                    blob_sha = info["local_sha"]
                else:
                    self.after(0, lambda p=rel_path, i=idx, t=total: self._log(self.tr("log_uploading_file", idx=i, total=t, path=p)))
                    with open(info["abs_path"], "rb") as f:
                        blob_sha = self._create_blob(username, repo, f.read())
                    uploaded_new_count += 1

                tree_entries.append({
                    "path": rel_path,
                    "mode": "100644",
                    "type": "blob",
                    "sha": blob_sha
                })
                self.after(0, lambda v=(idx / total) * 65: self.progress.configure(value=v))

            # 3. Otomatik .gitignore Ekleme
            if self.auto_gitignore_var.get() and ".gitignore" not in selected_files and ".gitignore" not in remote_blobs:
                tpl = PROJECT_TEMPLATES.get(self.selected_template.get(), PROJECT_TEMPLATES["Genel (Tümü)"])
                gi_sha = self._create_blob(username, repo, tpl["gitignore"].encode("utf-8"))
                tree_entries.append({"path": ".gitignore", "mode": "100644", "type": "blob", "sha": gi_sha})

            # 4. Otomatik LICENSE Ekleme
            lic_choice = self.selected_license.get()
            if lic_choice in LICENSE_TEXTS and "LICENSE" not in selected_files:
                lic_body = LICENSE_TEXTS[lic_choice].format(author=f"{username} / RMA Soft (www.rmasoft.com)")
                lic_sha = self._create_blob(username, repo, lic_body.encode("utf-8"))
                tree_entries.append({"path": "LICENSE", "mode": "100644", "type": "blob", "sha": lic_sha})

            # 5. Otomatik README.md Ekleme
            if self.auto_readme_var.get() and "README.md" not in selected_files:
                desc_text = self.repo_desc.get().strip() or "Published with RMA GitHub Publisher."
                notes_text = self.txt_release_notes.get("1.0", "end").strip()
                readme_md = (
                    f"# {repo}\n\n{desc_text}\n\n"
                    f"## Latest Release: `{tag}`\n{notes_text}\n\n"
                    f"---\n*Published via RMA GitHub Publisher | [www.rmasoft.com](https://www.rmasoft.com)*\n"
                )
                readme_sha = self._create_blob(username, repo, readme_md.encode("utf-8"))
                tree_entries.append({"path": "README.md", "mode": "100644", "type": "blob", "sha": readme_sha})

            # 6. Tam Eşitleme (Mirror Sync)
            deleted_sync_count = 0
            if self.mirror_sync_var.get():
                protected_meta = {"README.md", "LICENSE", ".gitignore", ".gitkeep"}
                local_all_paths = set(self.file_items.keys())
                for r_path in remote_blobs:
                    if r_path not in local_all_paths and r_path not in protected_meta:
                        tree_entries.append({"path": r_path, "mode": "100644", "type": "blob", "sha": None})
                        deleted_sync_count += 1

            # 7. Git Tree & Commit İşlemi
            if tree_entries:
                self.after(0, lambda: self._log(self.tr("log_committing", up=uploaded_new_count, del_cnt=deleted_sync_count)))
                tree_resp = requests.post(
                    f"https://api.github.com/repos/{username}/{repo}/git/trees",
                    headers=headers,
                    json={"base_tree": base_tree_sha, "tree": tree_entries},
                    timeout=30
                )
                if tree_resp.status_code != 201:
                    raise Exception(tree_resp.json().get("message", tree_resp.text))

                commit_msg = f"{self.commit_message.get().strip()} ({tag})"
                commit_resp = requests.post(
                    f"https://api.github.com/repos/{username}/{repo}/git/commits",
                    headers=headers,
                    json={"message": commit_msg, "tree": tree_resp.json()["sha"], "parents": [parent_commit_sha]},
                    timeout=20
                )
                if commit_resp.status_code != 201:
                    raise Exception(commit_resp.json().get("message", commit_resp.text))

                patch_resp = requests.patch(
                    f"https://api.github.com/repos/{username}/{repo}/git/refs/heads/{default_branch}",
                    headers=headers,
                    json={"sha": commit_resp.json()["sha"], "force": True},
                    timeout=15
                )
                if patch_resp.status_code != 200:
                    raise Exception(patch_resp.json().get("message", patch_resp.text))

            self.after(0, lambda: self.progress.configure(value=80))

            # 8. Release ve Çoklu Asset Yükleme
            target_url = f"https://github.com/{username}/{repo}"
            if self.create_release_var.get():
                title = self.release_title.get().strip() or tag
                notes = self.txt_release_notes.get("1.0", "end").strip()
                notes += "\n\n---\n*Published via RMA GitHub Publisher (www.rmasoft.com)*"

                self.after(0, lambda: self._log(self.tr("log_publishing_rel", tag=tag)))
                rel_resp = requests.post(
                    f"https://api.github.com/repos/{username}/{repo}/releases",
                    headers=headers,
                    json={"tag_name": tag, "name": title, "body": notes, "draft": False, "prerelease": False},
                    timeout=15
                )
                if rel_resp.status_code != 201:
                    raise Exception(rel_resp.json().get("message", rel_resp.text))

                rel_json = rel_resp.json()
                target_url = rel_json.get("html_url", target_url)
                upload_url = rel_json.get("upload_url", "")

                if self.auto_zip_asset_var.get() and upload_url and selected_files:
                    zip_filename = f"{repo}-{tag}.zip"
                    temp_zip_path = os.path.join(tempfile.gettempdir(), zip_filename)
                    with zipfile.ZipFile(temp_zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                        for rel_path in selected_files:
                            zf.write(self.file_items[rel_path]["abs_path"], arcname=rel_path)
                    self.after(0, lambda: self._log(self.tr("log_uploading_zip", name=zip_filename)))
                    self._upload_release_asset(upload_url, temp_zip_path)

                for extra_file in self.extra_assets_list:
                    if os.path.isfile(extra_file) and upload_url:
                        self.after(0, lambda ef=extra_file: self._log(self.tr("log_uploading_asset", name=os.path.basename(ef))))
                        self._upload_release_asset(upload_url, extra_file)

            self.last_published_url = target_url
            self.after(0, lambda: self.progress.configure(value=100))
            self.after(0, lambda: self.btn_open_web.config(state="normal"))
            self.after(0, lambda: self._log(self.tr("log_publish_ok", url=target_url)))
            self.after(0, self._run_remote_diff_check)
            self.after(0, lambda: messagebox.showinfo(self.tr("dlg_success"), self.tr("msg_publish_ok", url=target_url)))

        except Exception as e:
            self.after(0, lambda: self._log(f"ERROR: {e}"))
            self.after(0, lambda: messagebox.showerror(self.tr("dlg_error"), str(e)))
        finally:
            if temp_zip_path and os.path.exists(temp_zip_path):
                try:
                    os.remove(temp_zip_path)
                except Exception:
                    pass
            self.after(0, lambda: self.btn_publish.config(state="normal"))

    # ==========================================================================
    # SEKME 2: YÖNETİM, RELEASE ASSET EKLE/SİL, ÖNİZLEME VE TRAFİK İSTATİSTİKLERİ
    # ==========================================================================
    def _refresh_repositories_list(self):
        if self.github_token.get().strip():
            self._verify_and_save_token(silent=False)

    def _open_selected_repo_in_browser(self):
        selected = self.tree_repos.focus()
        if selected and selected in self.repos_full_data:
            webbrowser.open(self.repos_full_data[selected]["html_url"])

    def _download_selected_own_repo_zip(self):
        selected = self.tree_repos.focus()
        username = self.github_username.get().strip()
        if selected and selected in self.repos_full_data:
            branch = self.repos_full_data[selected].get("default_branch") or "main"
            self._download_repo_as_zip(username, selected, branch)

    def _on_repo_selected_in_manager(self, event=None):
        selected = self.tree_repos.focus()
        username = self.github_username.get().strip()
        if not selected or not username:
            return

        repo_meta = self.repos_full_data.get(selected, {})
        branch = repo_meta.get("default_branch") or "main"
        self.selected_repo_branch = branch
        self.lbl_selected_repo_header.config(text=f"{selected} ({branch})")

        def worker():
            try:
                rel_resp = requests.get(f"https://api.github.com/repos/{username}/{selected}/releases", headers=self._get_headers(), timeout=10)
                releases = rel_resp.json() if rel_resp.status_code == 200 else []
                self.after(0, lambda: self._populate_releases_table(releases))

                tree_resp = requests.get(f"https://api.github.com/repos/{username}/{selected}/git/trees/{branch}?recursive=1", headers=self._get_headers(), timeout=12)
                tree_items = tree_resp.json().get("tree", []) if tree_resp.status_code == 200 else []
                self.after(0, lambda: self._populate_remote_files_table(tree_items))
            except Exception as e:
                self.after(0, lambda: self._log(str(e)))

        threading.Thread(target=worker, daemon=True).start()
        self._fetch_repo_statistics()

    def _populate_releases_table(self, releases):
        for item in self.tree_releases.get_children():
            self.tree_releases.delete(item)
        for item in self.tree_rel_assets.get_children():
            self.tree_rel_assets.delete(item)
        self.current_releases_data.clear()
        self.current_release_assets_data.clear()

        for rel in releases:
            rel_id = str(rel["id"])
            self.current_releases_data[rel_id] = rel
            tag = rel.get("tag_name", "-")
            name = rel.get("name") or tag
            pub_date = (rel.get("published_at") or rel.get("created_at") or "")[:10]
            self.tree_releases.insert("", "end", iid=rel_id, values=(tag, name, pub_date))

        if releases:
            first_id = str(releases[0]["id"])
            self.tree_releases.selection_set(first_id)
            self.tree_releases.focus(first_id)
            self._on_release_selected_for_assets()

    def _on_release_selected_for_assets(self, event=None):
        rel_id = self.tree_releases.focus()
        for item in self.tree_rel_assets.get_children():
            self.tree_rel_assets.delete(item)
        self.current_release_assets_data.clear()

        if not rel_id or rel_id not in self.current_releases_data:
            return
        assets = self.current_releases_data[rel_id].get("assets", [])
        for asset in assets:
            aid = str(asset["id"])
            self.current_release_assets_data[aid] = asset
            self.tree_rel_assets.insert(
                "",
                "end",
                iid=aid,
                values=(asset["name"], self._format_size(asset.get("size", 0)), f"{asset.get('download_count', 0)}x")
            )

    def _upload_asset_to_existing_release(self):
        selected_repo = self.tree_repos.focus()
        rel_id = self.tree_releases.focus()
        if not selected_repo or not rel_id or rel_id not in self.current_releases_data:
            messagebox.showinfo(self.tr("dlg_info"), self.tr("msg_select_rel_first"))
            return

        file_path = filedialog.askopenfilename(title=self.tr("dlg_select_asset"))
        if not file_path:
            return

        upload_url = self.current_releases_data[rel_id].get("upload_url", "")

        def worker():
            try:
                self.after(0, lambda: self._log(self.tr("log_asset_uploading", name=os.path.basename(file_path))))
                self._upload_release_asset(upload_url, file_path)
                self.after(0, lambda: self._log(self.tr("log_asset_ok")))
                self.after(0, self._on_repo_selected_in_manager)
            except Exception as e:
                self.after(0, lambda: messagebox.showerror(self.tr("dlg_error"), str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _delete_selected_release_asset(self):
        selected_repo = self.tree_repos.focus()
        asset_id = self.tree_rel_assets.focus()
        username = self.github_username.get().strip()
        if not selected_repo or not asset_id:
            return

        asset_name = self.current_release_assets_data.get(asset_id, {}).get("name", asset_id)
        if not messagebox.askyesno(self.tr("dlg_confirm"), self.tr("msg_del_asset", name=asset_name)):
            return

        def worker():
            try:
                resp = requests.delete(
                    f"https://api.github.com/repos/{username}/{selected_repo}/releases/assets/{asset_id}",
                    headers=self._get_headers(),
                    timeout=15
                )
                if resp.status_code == 204:
                    self.after(0, lambda: self._log(self.tr("log_asset_deleted", name=asset_name)))
                    self.after(0, self._on_repo_selected_in_manager)
                else:
                    raise Exception(resp.text)
            except Exception as e:
                self.after(0, lambda: messagebox.showerror(self.tr("dlg_error"), str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _fetch_repo_statistics(self):
        selected_repo = self.tree_repos.focus()
        username = self.github_username.get().strip()
        if not selected_repo or not username:
            return

        def worker():
            try:
                headers = self._get_headers()
                v_resp = requests.get(f"https://api.github.com/repos/{username}/{selected_repo}/traffic/views", headers=headers, timeout=10)
                c_resp = requests.get(f"https://api.github.com/repos/{username}/{selected_repo}/traffic/clones", headers=headers, timeout=10)
                r_resp = requests.get(f"https://api.github.com/repos/{username}/{selected_repo}/releases", headers=headers, timeout=10)

                views_data = v_resp.json() if v_resp.status_code == 200 else {}
                clones_data = c_resp.json() if c_resp.status_code == 200 else {}
                releases_data = r_resp.json() if r_resp.status_code == 200 else []

                v_count = views_data.get("count", 0)
                v_uniques = views_data.get("uniques", 0)
                c_count = clones_data.get("count", 0)

                total_dl = 0
                lines = [self.tr("stats_header", repo=selected_repo)]
                for rel in releases_data:
                    tag = rel.get("tag_name", "-")
                    for asset in rel.get("assets", []):
                        dl = asset.get("download_count", 0)
                        total_dl += dl
                        lines.append(f"[{tag}] {asset['name']} -> {dl} {self.tr('stats_dl_unit')}")

                if len(lines) == 1:
                    lines.append(self.tr("stats_no_assets"))

                def update_ui():
                    self.lbl_stat_views.config(text=str(v_count))
                    self.lbl_stat_uniques.config(text=str(v_uniques))
                    self.lbl_stat_clones.config(text=str(c_count))
                    self.lbl_stat_downloads.config(text=str(total_dl))
                    self.txt_stats_detail.config(state="normal")
                    self.txt_stats_detail.delete("1.0", "end")
                    self.txt_stats_detail.insert("1.0", "\n".join(lines))
                    self.txt_stats_detail.config(state="disabled")

                self.after(0, update_ui)
            except Exception as e:
                self.after(0, lambda: self._log(str(e)))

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
            self.remote_repo_tree_items[iid] = {"type": etype, "path": epath, "sha": entry.get("sha", ""), "size": esize}
            if etype == "tree":
                self.tree_remote_files.insert("", "end", iid=iid, values=("📁", f"{epath}/", "DIR"))
            else:
                self.tree_remote_files.insert("", "end", iid=iid, values=("📄", epath, self._format_size(esize)))

    def _preview_selected_remote_file(self):
        selected_repo = self.tree_repos.focus()
        selected_iid = self.tree_remote_files.focus()
        username = self.github_username.get().strip()

        if not selected_repo or not selected_iid or selected_iid not in self.remote_repo_tree_items:
            return
        item_info = self.remote_repo_tree_items[selected_iid]
        if item_info["type"] != "blob":
            return

        file_path = item_info["path"]
        blob_sha = item_info["sha"]
        ext = os.path.splitext(file_path)[1].lower()

        def worker():
            try:
                resp = requests.get(
                    f"https://api.github.com/repos/{username}/{selected_repo}/git/blobs/{blob_sha}",
                    headers=self._get_headers(),
                    timeout=15
                )
                raw_bytes = base64.b64decode(resp.json().get("content", ""))
                is_binary = ext in BINARY_EXTENSIONS or b"\x00" in raw_bytes[:2048]
                text_content = None if is_binary else raw_bytes.decode("utf-8", errors="replace")
                self.after(0, lambda: self._open_file_preview_window(selected_repo, file_path, raw_bytes, text_content))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror(self.tr("dlg_error"), str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _open_file_preview_window(self, repo_name, file_path, raw_bytes, text_content):
        win = tk.Toplevel(self)
        win.title(f"{file_path} — {repo_name} | www.rmasoft.com")
        win.geometry("920x660")
        win.configure(bg="#181825")

        header = ttk.Frame(win, style="Panel.TFrame", padding=(12, 8))
        header.pack(fill="x", padx=12, pady=(10, 6))
        ttk.Label(header, text=f"📄 {repo_name} / {file_path}", style="StepTitle.TLabel").pack(side="left")

        def save_single():
            save_to = filedialog.asksaveasfilename(parent=win, initialfile=os.path.basename(file_path))
            if save_to:
                with open(save_to, "wb") as f:
                    f.write(raw_bytes)

        if text_content is not None:
            def copy_clip():
                win.clipboard_clear()
                win.clipboard_append(text_content)
                win.update()
                messagebox.showinfo(self.tr("dlg_info"), self.tr("msg_copied"), parent=win)

            ttk.Button(header, text=self.tr("btn_copy"), style="Accent.TButton", command=copy_clip).pack(side="right", padx=(6, 0))
        ttk.Button(header, text=self.tr("btn_save"), style="Download.TButton", command=save_single).pack(side="right")

        body = ttk.Frame(win, style="Panel.TFrame", padding=8)
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        if text_content is None:
            ttk.Label(body, text=self.tr("msg_binary_file"), style="StepTitle.TLabel").pack(expand=True)
            return

        code_text = tk.Text(body, bg="#181825", fg="#cdd6f4", font=("Consolas", 10), relief="flat", wrap="none", padx=10, pady=8)
        y_sb = ttk.Scrollbar(body, orient="vertical", command=code_text.yview)
        x_sb = ttk.Scrollbar(win, orient="horizontal", command=code_text.xview)
        code_text.config(yscrollcommand=y_sb.set, xscrollcommand=x_sb.set)
        y_sb.pack(side="right", fill="y")
        code_text.pack(side="left", fill="both", expand=True)
        x_sb.pack(fill="x", padx=12, pady=(0, 8))
        code_text.insert("1.0", text_content)
        code_text.config(state="disabled")

    def _delete_selected_remote_item(self):
        selected_repo = self.tree_repos.focus()
        selected_iid = self.tree_remote_files.focus()
        username = self.github_username.get().strip()
        if not selected_repo or not selected_iid or selected_iid not in self.remote_repo_tree_items:
            return

        item_info = self.remote_repo_tree_items[selected_iid]
        target_type = item_info["type"]
        target_path = item_info["path"]
        branch = self.selected_repo_branch

        if not messagebox.askyesno(self.tr("dlg_confirm"), self.tr("msg_del_remote", path=target_path, repo=selected_repo), icon="warning"):
            return

        def worker():
            try:
                headers = self._get_headers()
                ref_url = f"https://api.github.com/repos/{username}/{selected_repo}/git/ref/heads/{branch}"
                parent_sha = requests.get(ref_url, headers=headers, timeout=10).json()["object"]["sha"]
                base_tree = requests.get(
                    f"https://api.github.com/repos/{username}/{selected_repo}/git/commits/{parent_sha}",
                    headers=headers,
                    timeout=10
                ).json()["tree"]["sha"]

                files_to_remove = [target_path] if target_type == "blob" else [
                    i["path"] for i in self.remote_repo_tree_items.values()
                    if i["type"] == "blob" and i["path"].startswith(f"{target_path}/")
                ]
                entries = [{"path": p, "mode": "100644", "type": "blob", "sha": None} for p in files_to_remove]
                new_tree = requests.post(
                    f"https://api.github.com/repos/{username}/{selected_repo}/git/trees",
                    headers=headers,
                    json={"base_tree": base_tree, "tree": entries},
                    timeout=25
                ).json()["sha"]
                new_commit = requests.post(
                    f"https://api.github.com/repos/{username}/{selected_repo}/git/commits",
                    headers=headers,
                    json={"message": f"Deleted {target_path}", "tree": new_tree, "parents": [parent_sha]},
                    timeout=20
                ).json()["sha"]
                requests.patch(ref_url, headers=headers, json={"sha": new_commit, "force": True}, timeout=15)
                self.after(0, lambda: self._log(self.tr("log_remote_deleted", path=target_path)))
                self.after(0, self._on_repo_selected_in_manager)
            except Exception as e:
                self.after(0, lambda: messagebox.showerror(self.tr("dlg_error"), str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _delete_selected_release(self):
        selected_repo = self.tree_repos.focus()
        rel_id = self.tree_releases.focus()
        username = self.github_username.get().strip()
        if not selected_repo or not rel_id:
            return
        tag_name = self.current_releases_data.get(rel_id, {}).get("tag_name", rel_id)
        if not messagebox.askyesno(self.tr("dlg_confirm"), self.tr("msg_del_rel", tag=tag_name)):
            return

        def worker():
            try:
                requests.delete(f"https://api.github.com/repos/{username}/{selected_repo}/releases/{rel_id}", headers=self._get_headers(), timeout=15)
                requests.delete(f"https://api.github.com/repos/{username}/{selected_repo}/git/refs/tags/{tag_name}", headers=self._get_headers(), timeout=10)
                self.after(0, lambda: self._log(self.tr("log_rel_deleted", tag=tag_name)))
                self.after(0, self._on_repo_selected_in_manager)
            except Exception as e:
                self.after(0, lambda: messagebox.showerror(self.tr("dlg_error"), str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _delete_selected_repo(self):
        selected_repo = self.tree_repos.focus()
        username = self.github_username.get().strip()
        if not selected_repo or not username:
            return
        typed = simpledialog.askstring(self.tr("dlg_del_repo_title"), self.tr("dlg_del_repo_prompt", repo=selected_repo))
        if typed != selected_repo:
            return

        def worker():
            try:
                resp = requests.delete(f"https://api.github.com/repos/{username}/{selected_repo}", headers=self._get_headers(), timeout=15)
                if resp.status_code == 204:
                    self.after(0, lambda: self._log(self.tr("log_repo_deleted", repo=selected_repo)))
                    self.after(0, lambda: self._verify_and_save_token(silent=True))
                else:
                    raise Exception(self.tr("msg_del_repo_perm", code=resp.status_code))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror(self.tr("dlg_error"), str(e)))

        threading.Thread(target=worker, daemon=True).start()

    # ==========================================================================
    # ORTAK ZIP İNDİRME & SEKME 3 GLOBAL ARAMA + TEK TIKLA ÇATALLAMA (FORK)
    # ==========================================================================
    def _download_repo_as_zip(self, owner, repo, branch="main"):
        save_path = filedialog.asksaveasfilename(
            initialfile=f"{repo}-{branch}.zip",
            defaultextension=".zip",
            filetypes=[("ZIP Archive", "*.zip")]
        )
        if not save_path:
            return

        def worker():
            try:
                self.after(0, lambda: self.progress.configure(value=30))
                resp = requests.get(f"https://api.github.com/repos/{owner}/{repo}/zipball/{branch}", headers=self._get_headers(), stream=True, timeout=60)
                if resp.status_code != 200:
                    raise Exception(f"HTTP {resp.status_code}")
                with open(save_path, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
                self.after(0, lambda: self.progress.configure(value=100))
                self.after(0, lambda: self._log(self.tr("log_zip_saved", path=save_path)))
                self.after(0, lambda: messagebox.showinfo(self.tr("dlg_success"), self.tr("msg_zip_saved", path=save_path)))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror(self.tr("dlg_error"), str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _start_global_search(self):
        query = self.global_search_query.get().strip()
        if not query:
            return
        self.btn_global_search.config(state="disabled")

        def worker():
            try:
                resp = requests.get(
                    "https://api.github.com/search/repositories",
                    headers=self._get_headers(),
                    params={"q": query, "sort": self.global_search_sort.get(), "order": "desc", "per_page": 50},
                    timeout=15
                )
                data = resp.json()
                self.after(0, lambda: self._populate_global_search_results(data.get("items", []), data.get("total_count", 0)))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror(self.tr("dlg_error"), str(e)))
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
            self.tree_global.insert(
                "",
                "end",
                iid=full_name,
                values=(full_name, f"{repo.get('stargazers_count', 0):,}", repo.get("language") or "-", (repo.get("updated_at") or "")[:10], repo.get("description") or "-")
            )
        self.lbl_search_count.config(text=f"{len(items)} / {total_found:,}")

    def _open_selected_global_repo(self):
        selected = self.tree_global.focus()
        if selected and selected in self.global_search_results:
            webbrowser.open(self.global_search_results[selected]["html_url"])

    def _download_selected_global_repo_zip(self):
        selected = self.tree_global.focus()
        if not selected or selected not in self.global_search_results:
            messagebox.showinfo(self.tr("dlg_info"), self.tr("msg_select_global_repo"))
            return
        info = self.global_search_results[selected]
        self._download_repo_as_zip(info["owner"]["login"], info["name"], info.get("default_branch") or "main")

    def _fork_selected_global_repo(self):
        selected = self.tree_global.focus()
        if not selected or selected not in self.global_search_results:
            messagebox.showinfo(self.tr("dlg_info"), self.tr("msg_select_global_repo"))
            return

        if not self.github_token.get().strip() or not self.github_username.get().strip():
            messagebox.showwarning(self.tr("dlg_warn"), self.tr("msg_enter_token"))
            return

        info = self.global_search_results[selected]
        owner = info["owner"]["login"]
        repo_name = info["name"]
        full_name = info["full_name"]

        if not messagebox.askyesno(self.tr("dlg_confirm"), self.tr("msg_fork_confirm", full_name=full_name)):
            return

        self.btn_fork_global.config(state="disabled")

        def worker():
            try:
                self.after(0, lambda: self._log(self.tr("log_forking", full_name=full_name)))
                fork_url = f"https://api.github.com/repos/{owner}/{repo_name}/forks"
                resp = requests.post(fork_url, headers=self._get_headers(), timeout=20)
                if resp.status_code not in (200, 202):
                    raise Exception(f"HTTP {resp.status_code}: {resp.json().get('message', resp.text)}")

                fork_data = resp.json()
                html_url = fork_data.get("html_url", f"https://github.com/{self.github_username.get()}/{repo_name}")
                self.after(0, lambda: self._log(self.tr("log_fork_ok", url=html_url)))
                self.after(0, lambda: self._verify_and_save_token(silent=True))

                def ask_open():
                    if messagebox.askyesno(self.tr("dlg_success"), self.tr("msg_fork_ok", url=html_url)):
                        webbrowser.open(html_url)

                self.after(0, ask_open)
            except Exception as e:
                self.after(0, lambda: self._log(f"Fork error: {e}"))
                self.after(0, lambda: messagebox.showerror(self.tr("dlg_error"), str(e)))
            finally:
                self.after(0, lambda: self.btn_fork_global.config(state="normal"))

        threading.Thread(target=worker, daemon=True).start()


if __name__ == "__main__":
    app = RMAGitHubPublisher()
    app.mainloop()