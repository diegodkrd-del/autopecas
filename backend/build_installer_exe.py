"""
Empacotador Comercial Single-File (.EXE) para Windows:
Compacta todo o ecossistema AUTOPEÇAS PRO SERVER (Backend + Frontend + WMS + Leitor NF-e + PDV +
Olist + Google Sheets + E-commerce + Banco Completo de 52.441 Veículos) em um ÚNICO arquivo instalador
executável nativo do Windows (`dist/Instalador_AutoPecas_Pro_Server.exe`) usando o compilador nativo Microsoft C# (`csc.exe`).
"""
import os
import subprocess
import time
import zipfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST_DIR = os.path.join(BASE_DIR, "dist")
CSC_EXE = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"

BOOTSTRAP_PS1 = r"""$ErrorActionPreference = "Continue"
$AppRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $AppRoot

# 1. Localizar Python 3.11+ existente ou instalar runtime portátil uv automaticamente no 1º uso
$PyExe = $null
$Candidates = @(
    "$env:APPDATA\uv\python\cpython-3.11.17-windows-x86_64-none\python.exe",
    "$env:LOCALAPPDATA\AutoPecasRuntime\python\python.exe"
)
foreach ($c in $Candidates) {
    if (Test-Path $c) { $PyExe = $c; break }
}

if (-not $PyExe) {
    $FoundUv = Get-Command uv -ErrorAction SilentlyContinue
    if (-not $FoundUv -and (Test-Path "$env:USERPROFILE\.local\bin\uv.exe")) {
        $env:PATH = "$env:USERPROFILE\.local\bin;" + $env:PATH
        $FoundUv = Get-Command uv -ErrorAction SilentlyContinue
    }
    if (-not $FoundUv) {
        Write-Host "[1º USO] Preparando motor Python portátil leve (uv)..." -ForegroundColor Cyan
        irm https://astral.sh/uv/install.ps1 | iex
        $env:PATH = "$env:USERPROFILE\.local\bin;" + $env:PATH
    }
    Write-Host "[1º USO] Garantindo Python 3.11 isolado para o Servidor Central..." -ForegroundColor Cyan
    uv python install 3.11
    $PyExe = (uv python find 3.11).Trim()
}

# 2. Aplicar configuração inicial do instalador se presente
if (Test-Path "$AppRoot\initial_client_config.json") {
    & $PyExe "$AppRoot\backend\apply_initial_setup.py"
    Remove-Item "$AppRoot\initial_client_config.json" -Force -ErrorAction SilentlyContinue
}

# 3. Iniciar Servidor Central na Rede Local (0.0.0.0:8765)
Start-Process "http://127.0.0.1:8765"
& $PyExe "$AppRoot\backend\server.py"
"""

LAUNCHER_BAT = """@echo off
chcp 65001 >nul
title AUTOPECAS PRO SERVER - Servidor Central Sempre Ligado
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_servidor_central.ps1"
"""


CSHARP_INSTALLER_SOURCE = r"""
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Text;
using System.Windows.Forms;

[assembly: AssemblyTitle("Instalador AutoPecas Pro Server")]
[assembly: AssemblyDescription("Servidor Central All-in-One para Lojas e Distribuidoras de Autopecas")]
[assembly: AssemblyProduct("AutoPecas Pro Server")]
[assembly: AssemblyVersion("2.0.0.0")]

namespace AutoPecasInstaller
{
    public class InstallerForm : Form
    {
        private TextBox txtInstallDir;
        private TextBox txtStoreName;
        private TextBox txtCnpj;
        private TextBox txtWhatsapp;
        private TextBox txtLicense;
        private TextBox txtOlistToken;
        private TextBox txtTailscaleKey;
        private CheckBox chkAutoStart;
        private CheckBox chkDesktopShortcut;
        private CheckBox chkFirewallLan;
        private Button btnInstall;
        private Label lblStatus;
        private ProgressBar progressBar;

        public InstallerForm()
        {
            this.Text = "Instalador Oficial — AUTOPEÇAS PRO SERVER (Servidor Central)";
            this.Size = new Size(640, 650);
            this.StartPosition = FormStartPosition.CenterScreen;
            this.FormBorderStyle = FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.BackColor = Color.White;
            this.Font = new Font("Segoe UI", 9.5F, FontStyle.Regular);

            Panel header = new Panel { Dock = DockStyle.Top, Height = 76, BackColor = Color.FromArgb(37, 99, 235) };
            Label title = new Label {
                Text = "AUTOPEÇAS PRO SERVER • Pacote Completo",
                ForeColor = Color.White,
                Font = new Font("Segoe UI", 14F, FontStyle.Bold),
                Location = new Point(22, 14),
                AutoSize = true
            };
            Label subtitle = new Label {
                Text = "52.441 Veículos • WMS Prateleiras • Leitor XML NF-e • PDV • Olist ERP • Google Sheets • E-commerce",
                ForeColor = Color.FromArgb(219, 234, 254),
                Font = new Font("Segoe UI", 8.5F, FontStyle.Regular),
                Location = new Point(24, 44),
                AutoSize = true
            };
            header.Controls.Add(title);
            header.Controls.Add(subtitle);
            this.Controls.Add(header);

            int y = 94;
            txtInstallDir = AddField("Pasta do Servidor Central neste Computador:", @"C:\AutoPecasServer", ref y);
            txtStoreName = AddField("Nome Fantasia da Loja / Revenda Cliente:", "AutoPeças Central", ref y);

            Label lCnpj = new Label { Text = "CNPJ da Loja:", Location = new Point(24, y), Size = new Size(270, 20), Font = new Font("Segoe UI", 8.5F, FontStyle.Bold) };
            Label lWpp = new Label { Text = "WhatsApp Comercial (c/ DDD):", Location = new Point(320, y), Size = new Size(280, 20), Font = new Font("Segoe UI", 8.5F, FontStyle.Bold) };
            this.Controls.Add(lCnpj);
            this.Controls.Add(lWpp);
            y += 21;
            txtCnpj = new TextBox { Text = "00.000.000/0001-00", Location = new Point(24, y), Size = new Size(276, 26) };
            txtWhatsapp = new TextBox { Text = "5511999999999", Location = new Point(320, y), Size = new Size(280, 26) };
            this.Controls.Add(txtCnpj);
            this.Controls.Add(txtWhatsapp);
            y += 36;

            Label lLic = new Label { Text = "Chave de Licença do Cliente:", Location = new Point(24, y), Size = new Size(270, 20), Font = new Font("Segoe UI", 8.5F, FontStyle.Bold) };
            Label lOlist = new Label { Text = "Token Olist ERP / Tiny (Opcional):", Location = new Point(320, y), Size = new Size(280, 20), Font = new Font("Segoe UI", 8.5F, FontStyle.Bold) };
            this.Controls.Add(lLic);
            this.Controls.Add(lOlist);
            y += 21;
            txtLicense = new TextBox { Text = "REV-PRO-001", Location = new Point(24, y), Size = new Size(276, 26) };
            txtOlistToken = new TextBox { Text = "", Location = new Point(320, y), Size = new Size(280, 26), UseSystemPasswordChar = true };
            this.Controls.Add(txtLicense);
            this.Controls.Add(txtOlistToken);
            y += 36;

            txtTailscaleKey = AddField("Chave de Manutenção Remota Autorizada (Tailscale Auth Key tskey-auth-... opcional):", "", ref y);

            chkAutoStart = new CheckBox {
                Text = "Iniciar Servidor Automaticamente ao Ligar o Windows (Servidor Sempre Ligado)",
                Checked = true,
                Location = new Point(24, y),
                Size = new Size(575, 24)
            };
            y += 26;
            chkDesktopShortcut = new CheckBox {
                Text = "Criar Atalho na Área de Trabalho ('Abrir AutoPeças Pro Server')",
                Checked = true,
                Location = new Point(24, y),
                Size = new Size(575, 24)
            };
            y += 26;
            chkFirewallLan = new CheckBox {
                Text = "Permitir Acesso na Rede Local Wi-Fi/Cabo da Loja (Porta TCP 8765 p/ outros balcões)",
                Checked = true,
                Location = new Point(24, y),
                Size = new Size(575, 24)
            };
            y += 34;

            this.Controls.Add(chkAutoStart);
            this.Controls.Add(chkDesktopShortcut);
            this.Controls.Add(chkFirewallLan);

            progressBar = new ProgressBar { Location = new Point(24, y), Size = new Size(576, 18), Style = ProgressBarStyle.Continuous };
            this.Controls.Add(progressBar);
            y += 24;

            lblStatus = new Label { Text = "Pronto para instalar pacote completo offline.", Location = new Point(24, y), Size = new Size(576, 22), ForeColor = Color.FromArgb(71, 85, 105) };
            this.Controls.Add(lblStatus);
            y += 30;

            btnInstall = new Button {
                Text = "INSTALAR E INICIAR SERVIDOR CENTRAL AGORA",
                Location = new Point(24, y),
                Size = new Size(576, 44),
                BackColor = Color.FromArgb(37, 99, 235),
                ForeColor = Color.White,
                FlatStyle = FlatStyle.Flat,
                Font = new Font("Segoe UI", 10.5F, FontStyle.Bold),
                Cursor = Cursors.Hand
            };
            btnInstall.FlatAppearance.BorderSize = 0;
            btnInstall.Click += OnInstallClick;
            this.Controls.Add(btnInstall);
        }

        private TextBox AddField(string labelText, string defaultVal, ref int y)
        {
            Label lbl = new Label { Text = labelText, Location = new Point(24, y), Size = new Size(576, 20), Font = new Font("Segoe UI", 8.5F, FontStyle.Bold) };
            this.Controls.Add(lbl);
            y += 21;
            TextBox txt = new TextBox { Text = defaultVal, Location = new Point(24, y), Size = new Size(576, 26) };
            this.Controls.Add(txt);
            y += 36;
            return txt;
        }

        private static string EscJson(string s)
        {
            if (s == null) return "";
            return s.Replace("\\", "\\\\").Replace("\"", "\\\"");
        }

        private void CreateShortcut(string shortcutPath, string targetPath, string workDir)
        {
            string vbs = Path.Combine(Path.GetTempPath(), "mk_autopecas_lnk.vbs");
            string script = "Set ws = CreateObject(\"WScript.Shell\")\r\n" +
                            "Set sc = ws.CreateShortcut(\"" + shortcutPath + "\")\r\n" +
                            "sc.TargetPath = \"" + targetPath + "\"\r\n" +
                            "sc.WorkingDirectory = \"" + workDir + "\"\r\n" +
                            "sc.Description = \"AUTOPECAS PRO SERVER\"\r\n" +
                            "sc.Save\r\n";
            File.WriteAllText(vbs, script, Encoding.Default);
            Process p = Process.Start(new ProcessStartInfo("wscript.exe", "\"" + vbs + "\"") { CreateNoWindow = true, UseShellExecute = false });
            if (p != null) p.WaitForExit(5000);
            try { File.Delete(vbs); } catch { }
        }

        private void OnInstallClick(object sender, EventArgs e)
        {
            btnInstall.Enabled = false;
            try
            {
                string destDir = txtInstallDir.Text.Trim();
                lblStatus.Text = "1/4 Extraindo sistema e banco de 52.441 veículos...";
                progressBar.Value = 25;
                Application.DoEvents();

                if (!Directory.Exists(destDir)) Directory.CreateDirectory(destDir);

                string tempZip = Path.Combine(Path.GetTempPath(), "autopecas_payload_" + Guid.NewGuid().ToString("N") + ".zip");
                using (Stream resStream = Assembly.GetExecutingAssembly().GetManifestResourceStream("payload.zip"))
                {
                    if (resStream == null) throw new Exception("Recurso embutido payload.zip não encontrado.");
                    using (FileStream fs = new FileStream(tempZip, FileMode.Create, FileAccess.Write))
                    {
                        resStream.CopyTo(fs);
                    }
                }

                using (ZipArchive archive = ZipFile.OpenRead(tempZip))
                {
                    foreach (ZipArchiveEntry entry in archive.Entries)
                    {
                        string fullPath = Path.Combine(destDir, entry.FullName.Replace('/', Path.DirectorySeparatorChar));
                        string dirName = Path.GetDirectoryName(fullPath);
                        if (!string.IsNullOrEmpty(dirName) && !Directory.Exists(dirName))
                            Directory.CreateDirectory(dirName);
                        if (!string.IsNullOrEmpty(entry.Name))
                            entry.ExtractToFile(fullPath, true);
                    }
                }
                try { File.Delete(tempZip); } catch { }

                lblStatus.Text = "2/4 Gravando licença e parâmetros da loja cliente...";
                progressBar.Value = 55;
                Application.DoEvents();

                string olistEnabled = string.IsNullOrWhiteSpace(txtOlistToken.Text) ? "0" : "1";
                string jsonCfg = "{\r\n" +
                    "  \"store_trade_name\": \"" + EscJson(txtStoreName.Text.Trim()) + "\",\r\n" +
                    "  \"store_cnpj\": \"" + EscJson(txtCnpj.Text.Trim()) + "\",\r\n" +
                    "  \"store_whatsapp\": \"" + EscJson(txtWhatsapp.Text.Trim()) + "\",\r\n" +
                    "  \"license_code\": \"" + EscJson(txtLicense.Text.Trim()) + "\",\r\n" +
                    "  \"olist_enabled\": \"" + olistEnabled + "\",\r\n" +
                    "  \"olist_api_token\": \"" + EscJson(txtOlistToken.Text.Trim()) + "\",\r\n" +
                    "  \"tailscale_auth_key\": \"" + EscJson(txtTailscaleKey.Text.Trim()) + "\"\r\n" +
                    "}";
                File.WriteAllText(Path.Combine(destDir, "initial_client_config.json"), jsonCfg, Encoding.UTF8);

                lblStatus.Text = "3/4 Configurando atalhos, inicialização automática e rede local...";
                progressBar.Value = 80;
                Application.DoEvents();

                string launcherBat = Path.Combine(destDir, "Abrir_AutoPecas_Pro.bat");
                if (chkDesktopShortcut.Checked)
                {
                    string desk = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
                    CreateShortcut(Path.Combine(desk, "Abrir AutoPecas Pro Server.lnk"), launcherBat, destDir);
                }
                if (chkAutoStart.Checked)
                {
                    string startup = Environment.GetFolderPath(Environment.SpecialFolder.Startup);
                    CreateShortcut(Path.Combine(startup, "AutoPecasProServer.lnk"), launcherBat, destDir);
                }
                if (chkFirewallLan.Checked)
                {
                    try {
                        Process.Start(new ProcessStartInfo("netsh", "advfirewall firewall add rule name=\"AutoPecas Pro Server LAN\" dir=in action=allow protocol=TCP localport=8765") { CreateNoWindow = true, UseShellExecute = false });
                    } catch { }
                }
                if (!string.IsNullOrWhiteSpace(txtTailscaleKey.Text))
                {
                    try {
                        string tsExe = @"C:\Program Files\Tailscale\tailscale.exe";
                        if (File.Exists(tsExe)) {
                            Process.Start(new ProcessStartInfo(tsExe, "up --authkey=" + txtTailscaleKey.Text.Trim() + " --unattended") { CreateNoWindow = true, UseShellExecute = false });
                        }
                    } catch { }
                }

                progressBar.Value = 100;
                lblStatus.Text = "4/4 Instalação concluída! Iniciando Servidor Central...";
                Application.DoEvents();

                Process.Start(new ProcessStartInfo(launcherBat) { WorkingDirectory = destDir, UseShellExecute = true });
                MessageBox.Show(
                    "Servidor Central AUTOPEÇAS PRO instalado com sucesso em:\n" + destDir + "\n\nO navegador abrirá automaticamente em http://127.0.0.1:8765.",
                    "Instalação Concluída",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Information
                );
                this.Close();
            }
            catch (Exception ex)
            {
                MessageBox.Show("Erro durante a instalação: " + ex.Message, "Erro", MessageBoxButtons.OK, MessageBoxIcon.Error);
                btnInstall.Enabled = true;
            }
        }

        [STAThread]
        public static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new InstallerForm());
        }
    }
}
"""


def build_single_exe() -> str:
    t0 = time.time()
    os.makedirs(DIST_DIR, exist_ok=True)
    payload_zip = os.path.join(DIST_DIR, "payload.zip")
    cs_path = os.path.join(DIST_DIR, "InstallerWizard.cs")
    exe_out = os.path.join(DIST_DIR, "Instalador_AutoPecas_Pro_Server.exe")

    print("[1/3] Compactando código-fonte, interface e banco de 52.441 veículos em payload.zip...")
    with zipfile.ZipFile(payload_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        # Scripts Backend
        for fn in (
            "schema.sql",
            "seed_taxonomy.py",
            "build_database.py",
            "services.py",
            "wms_nfe.py",
            "store_hub.py",
            "voice_olist_agent.py",
            "email_mobile_ops.py",
            "server.py",
            "apply_initial_setup.py",
        ):
            zf.write(os.path.join(BASE_DIR, "backend", fn), f"backend/{fn}")

        # Interface Frontend
        for fn in ("index.html", "styles.css", "app.js"):
            zf.write(os.path.join(BASE_DIR, "frontend", fn), f"frontend/{fn}")

        # Banco SQLite completo pré-construído (funciona 100% offline na hora!)
        zf.write(os.path.join(BASE_DIR, "data", "autoencyclo.sqlite"), "data/autoencyclo.sqlite")

        # Scripts de inicialização automática
        zf.writestr("iniciar_servidor_central.ps1", BOOTSTRAP_PS1)
        zf.writestr("Abrir_AutoPecas_Pro.bat", LAUNCHER_BAT)
        zf.write(os.path.join(BASE_DIR, "README.md"), "README.md")

    zip_mb = os.path.getsize(payload_zip) / 1e6
    print(f"  -> payload.zip gerado: {zip_mb:.2f} MB")

    print("[2/3] Compilando instalador gráfico único Windows (.EXE) via Microsoft C# Compiler...")
    with open(cs_path, "w", encoding="utf-8-sig") as f:
        f.write(CSHARP_INSTALLER_SOURCE)

    cmd = [
        CSC_EXE,
        "/nologo",
        "/target:winexe",
        "/optimize+",
        f"/out:{exe_out}",
        f"/resource:{payload_zip},payload.zip",
        "/r:System.Windows.Forms.dll",
        "/r:System.Drawing.dll",
        "/r:System.IO.Compression.dll",
        "/r:System.IO.Compression.FileSystem.dll",
        cs_path,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Falha ao compilar .EXE:\n{proc.stdout}\n{proc.stderr}")

    # Limpar temporários do build mantendo apenas o arquivo único final .EXE!
    os.remove(payload_zip)
    os.remove(cs_path)

    exe_mb = os.path.getsize(exe_out) / 1e6
    print(f"[3/3] SUCESSO! Instalador Comercial Único gerado em {time.time() - t0:.1f}s:")
    print(f"      -> {exe_out} ({exe_mb:.2f} MB)")
    return exe_out


if __name__ == "__main__":
    build_single_exe()
