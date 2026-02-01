# Server Restoration Guide (Manjaro)

Follow these steps to restore your environment after the OS update.

## 1. Prerequisites
Install Git and verify internet connection.
```bash
sudo pacman -S git
```

## 2. Restore Setup & Code (GitHub)

### A. Main Configs (Moment Migration)
Clone the migration repo which contains your configs and setup scripts.
```bash
cd ~
git clone https://github.com/shahpoll/moment_migration.git migration_restore
```

**Restore Configs:**
```bash
# Backup existing headers just in case
mkdir ~/old_configs
mv .bashrc .gitconfig .condarc .tmux.conf ~/old_configs/ || true

# Symlink or copy new configs
cp ~/migration_restore/configs/.* ~/
source ~/.bashrc
```

**Restore SSH Keys:**
> **Critical:** Do not skip permissions setup.
1. Download `sensitive_files.tar.gz` from the GitHub repo (or your secure local backup).
2. Extract:
```bash
tar -xzf sensitive_files.tar.gz
mkdir -p ~/.ssh
cp -r sensitive_files/dot_ssh/* ~/.ssh/
cp -r sensitive_files/ssh_keys ~/
cp -r sensitive_files/gitkeys ~/
chmod 700 ~/.ssh
chmod 600 ~/.ssh/* ~/ssh_keys/* ~/gitkeys/*
```

### B. Project Repositories (Important!)
You have two separate research repositories.

**1. Topological Insulator (ti_server)**
```bash
git clone git@github.com:shahpoll/ti_server.git ~/ti_server
```

**2. QE Server Jarvis (Quantum-ESPRESSO-WTe2-Topology)**
*Note: This repo was renamed.*
```bash
git clone git@github.com:shahpoll/Quantum-ESPRESSO-WTe2-Topology.git ~/qe_server_jarvis
cd ~/qe_server_jarvis
```
**CRITICAL:** Your latest work (generated just before migration) is in the branch **`migration-backup-jan2026`**. You should check it out to get your latest scripts:
```bash
git checkout migration-backup-jan2026
```

### C. Resetting "Main" (Discarding Laptop Conflicts)
Since you decided to ignore the old laptop changes and keep your current work as the truth:
```bash
# After checking out migration-backup-jan2026 (above)
# 1. Delete the old conflicting main locally
git branch -D main

# 2. Rename your current branch to main
git branch -m main

# 3. Force push to GitHub (This makes your current work the OFFICIAL main)
git push -f origin main
```
Now your repo is clean and ready for work!

## 3. Restore Conda Environments
1. Download & Install Miniforge:
```bash
wget https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
bash Miniforge3-Linux-x86_64.sh
```
2. Recreate environments from YAML:
```bash
conda env create -f ~/migration_restore/conda_envs/topo.yml
conda env create -f ~/migration_restore/conda_envs/qeplots.yml
```

## 4. Download Large Data (Google Drive)
Since the files are on Google Drive, use `rclone`.

1. **Install rclone:** `sudo pacman -S rclone`
2. **Configure:** Run `rclone config` and link your friend's account again.
3. **Download:**
   The backup is in the folder `server_backup_v2` inside the shared folder.
   
   ```bash
   # Create directories if not exists
   mkdir -p ~/qe_server_jarvis ~/ti_server
   
   # Download (Dry run first to check)
   rclone copy gdrive:server_backup_v2/qe_server_jarvis ~/qe_server_jarvis --dry-run
   
   # Real download
   rclone copy gdrive:server_backup_v2/qe_server_jarvis ~/qe_server_jarvis --progress
   rclone copy gdrive:server_backup_v2/ti_server ~/ti_server --progress
   ```

## 5. Verification
- Check `qe_server_jarvis` size (should be ~70GB).
- Try running a simple QE calculation or python script to verify envs.
